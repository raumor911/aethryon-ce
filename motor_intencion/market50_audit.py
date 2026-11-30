"""Small, dependency-free parsers used by the RAUVIA market-50 audit."""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def parse_sitemap_xml(xml_bytes: bytes) -> dict:
    """Parse a sitemap urlset or sitemapindex into normalized entries."""
    try:
        if isinstance(xml_bytes, bytes) and xml_bytes.startswith(bytes.fromhex("1f8b")):
            with gzip.GzipFile(fileobj=BytesIO(xml_bytes), mode="rb") as stream:
                xml_bytes = stream.read(50_000_001)
            if len(xml_bytes) > 50_000_000:
                raise ValueError("Decompressed sitemap exceeds 50 MB safety limit")
        root = ElementTree.fromstring(xml_bytes)
    except ValueError:
        raise
    except (ElementTree.ParseError, TypeError, OSError) as exc:
        raise ValueError("Malformed sitemap XML") from exc

    kind = _local_name(root.tag)
    if kind not in {"urlset", "sitemapindex"}:
        raise ValueError(f"Unsupported sitemap root: {kind}")

    entries = []
    for node in list(root):
        fields = {_local_name(child.tag): (child.text or "").strip() for child in list(node)}
        loc = fields.get("loc", "")
        if loc:
            entries.append({"loc": loc, "lastmod": fields.get("lastmod") or None})

    if kind == "urlset":
        return {
            "kind": kind,
            "urls": [entry["loc"] for entry in entries],
            "url_count": len(entries),
            "lastmods": [entry["lastmod"] for entry in entries if entry["lastmod"]],
            "lastmod_count": sum(bool(entry["lastmod"]) for entry in entries),
        }

    return {
        "kind": kind,
        "sitemaps": [entry["loc"] for entry in entries],
        "sitemap_count": len(entries),
        "lastmods": [entry["lastmod"] for entry in entries if entry["lastmod"]],
    }


def parse_robots_txt(text: str) -> dict:
    """Extract declared sitemaps and allow/disallow rules from robots.txt."""
    result = {"sitemaps": [], "allow": [], "disallow": [], "user_agents": []}
    for raw_line in (text or "").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "sitemap" and value:
            result["sitemaps"].append(value)
        elif key == "allow" and value:
            result["allow"].append(value)
        elif key == "disallow" and value:
            result["disallow"].append(value)
        elif key == "user-agent" and value:
            result["user_agents"].append(value)
    result["sitemaps"] = list(dict.fromkeys(result["sitemaps"]))
    return result


class _HomeSEOParser(HTMLParser):
    def __init__(self, base_url: str):
        super().__init__(convert_charrefs=True)
        from urllib.parse import urlparse
        self.base_url = base_url
        self.base_host = (urlparse(base_url).hostname or "").lower()
        self.data = {
            "lang": None, "title": "", "meta_description": None, "meta_robots": None,
            "canonical": None, "viewport": None, "h1_count": 0, "h1_texts": [],
            "h2_count": 0, "image_count": 0, "images_with_alt": 0,
            "internal_links": 0, "external_links": 0, "jsonld_types": [],
        }
        self._capture_title = False
        self._heading = None
        self._jsonld = False
        self._script_chunks = []

    def handle_starttag(self, tag, attrs):
        from urllib.parse import urljoin, urlparse
        attrs = dict(attrs)
        tag = tag.lower()
        if tag == "html":
            self.data["lang"] = attrs.get("lang")
        elif tag == "title":
            self._capture_title = True
        elif tag == "meta":
            name = (attrs.get("name") or "").strip().lower()
            if name == "description" and self.data["meta_description"] is None:
                self.data["meta_description"] = attrs.get("content")
            elif name == "robots" and self.data["meta_robots"] is None:
                self.data["meta_robots"] = attrs.get("content")
            elif name == "viewport" and self.data["viewport"] is None:
                self.data["viewport"] = attrs.get("content")
        elif tag == "link":
            rels = {part.lower() for part in (attrs.get("rel") or "").split()}
            if "canonical" in rels and attrs.get("href") and self.data["canonical"] is None:
                self.data["canonical"] = urljoin(self.base_url, attrs["href"].strip())
        elif tag in {"h1", "h2"}:
            self._heading = tag
            if tag == "h1":
                self.data["h1_count"] += 1
                self.data["h1_texts"].append("")
            else:
                self.data["h2_count"] += 1
        elif tag == "img":
            self.data["image_count"] += 1
            if attrs.get("alt", "").strip():
                self.data["images_with_alt"] += 1
        elif tag == "a" and attrs.get("href"):
            href = attrs["href"].strip()
            if href.startswith(("#", "mailto:", "tel:", "javascript:")):
                return
            parsed = urlparse(urljoin(self.base_url, href))
            host = (parsed.hostname or "").lower()
            if host.removeprefix("www.") == self.base_host.removeprefix("www."):
                self.data["internal_links"] += 1
            elif parsed.scheme in {"http", "https"}:
                self.data["external_links"] += 1
        elif tag == "script" and (attrs.get("type") or "").lower() == "application/ld+json":
            self._jsonld = True
            self._script_chunks = []

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag == "title":
            self._capture_title = False
        elif tag in {"h1", "h2"}:
            self._heading = None
        elif tag == "script" and self._jsonld:
            import json
            try:
                payload = json.loads("".join(self._script_chunks))
                self.data["jsonld_types"].extend(_jsonld_types(payload))
            except (json.JSONDecodeError, TypeError):
                pass
            self._jsonld = False
            self._script_chunks = []

    def handle_data(self, data):
        if self._capture_title:
            self.data["title"] += data
        if self._heading == "h1" and self.data["h1_texts"]:
            self.data["h1_texts"][-1] += data
        if self._jsonld:
            self._script_chunks.append(data)


def _jsonld_types(value) -> list:
    found = []
    if isinstance(value, dict):
        kind = value.get("@type")
        if isinstance(kind, str):
            found.append(kind)
        elif isinstance(kind, list):
            found.extend(item for item in kind if isinstance(item, str))
        for child in value.values():
            found.extend(_jsonld_types(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(_jsonld_types(child))
    return found


def extract_homepage_seo(html_bytes: bytes, base_url: str) -> dict:
    """Extract repeatable technical/on-page signals from raw homepage HTML."""
    try:
        text = html_bytes.decode("utf-8", errors="replace") if isinstance(html_bytes, bytes) else str(html_bytes)
        parser = _HomeSEOParser(base_url)
        parser.feed(text)
        parser.close()
    except Exception as exc:
        raise ValueError("Could not parse homepage HTML") from exc
    result = parser.data
    result["title"] = " ".join(result["title"].split()) or None
    result["title_length"] = len(result["title"] or "")
    result["meta_description"] = " ".join((result["meta_description"] or "").split()) or None
    result["meta_description_length"] = len(result["meta_description"] or "")
    result["h1_texts"] = [" ".join(value.split()) for value in result["h1_texts"]]
    result["images_alt_ratio"] = (result["images_with_alt"] / result["image_count"]) if result["image_count"] else None
    result["jsonld_types"] = sorted(set(result["jsonld_types"]))
    return result


def fetch_url(url: str, timeout: int = 25, max_bytes: int = 20_000_000) -> dict:
    """Fetch one public URL with bounded size and return status plus evidence."""
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; RAUVIA-Market-Audit/1.0)"})
    try:
        with urlopen(request, timeout=timeout) as response:
            body = response.read(max_bytes + 1)
            truncated = len(body) > max_bytes
            if truncated:
                body = body[:max_bytes]
            return {
                "status": response.getcode(), "body": body, "headers": dict(response.headers.items()),
                "final_url": response.geturl(), "truncated": truncated, "error": None,
            }
    except HTTPError as exc:
        body = exc.read(max_bytes + 1)
        truncated = len(body) > max_bytes
        return {
            "status": exc.code, "body": body[:max_bytes], "headers": dict(exc.headers.items()) if exc.headers else {},
            "final_url": exc.geturl(), "truncated": truncated, "error": str(exc),
        }
    except (URLError, TimeoutError, OSError) as exc:
        return {"status": None, "body": b"", "headers": {}, "final_url": url, "truncated": False, "error": str(exc)}


def _safe_slug(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-").lower()
    return slug or "site"


def _write_gzip(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wb", compresslevel=6) as stream:
        stream.write(payload)


def _header_subset(headers: dict) -> dict:
    wanted = {"content-type", "content-length", "last-modified", "cache-control", "x-robots-tag", "server"}
    return {key.lower(): value for key, value in headers.items() if key.lower() in wanted}


def _candidate_sitemaps(base_url: str, declared: list) -> list:
    candidates = list(declared or [])
    root = base_url.rstrip("/") + "/"
    candidates.extend(urljoin(root, path) for path in ("sitemap.xml", "sitemap_index.xml", "sitemap-index.xml", "wp-sitemap.xml"))
    return list(dict.fromkeys(candidates))


def audit_site(site: dict, outdir: str) -> dict:
    """Fetch homepage, robots and public sitemap(s); archive raw and normalized data."""
    site_id = str(site.get("id") or _safe_slug(site.get("name", "site")))
    slug = _safe_slug(site_id)
    base_url = str(site["url"]).rstrip("/")
    site_root = Path(outdir)
    robots_url = urljoin(base_url + "/", "robots.txt")
    home = fetch_url(base_url + "/")
    robots_response = fetch_url(robots_url, max_bytes=2_000_000)
    robots_text = robots_response["body"].decode("utf-8", errors="replace") if robots_response["body"] else ""
    robots = parse_robots_txt(robots_text)
    if robots_response["body"]:
        _write_gzip(site_root / "robots" / f"{slug}.robots.txt.gz", robots_response["body"])

    homepage_seo = None
    if home["body"]:
        try:
            homepage_seo = extract_homepage_seo(home["body"], home["final_url"])
        except ValueError:
            homepage_seo = {"parse_error": True}

    fetched_sitemaps = []
    page_urls = []
    visited = set()
    queue = _candidate_sitemaps(base_url, robots["sitemaps"])
    max_documents = 30
    while queue and len(fetched_sitemaps) < max_documents:
        sitemap_url = queue.pop(0)
        if sitemap_url in visited:
            continue
        visited.add(sitemap_url)
        response = fetch_url(sitemap_url, max_bytes=20_000_000)
        record = {
            "url": sitemap_url, "status": response["status"], "content_type": _header_subset(response["headers"]).get("content-type"),
            "error": response["error"], "truncated": response["truncated"], "kind": None,
            "url_count": 0, "sitemap_count": 0, "lastmod_count": 0, "sha256": None, "archive": None,
        }
        if response["body"] and response["status"] is not None and 200 <= response["status"] < 300:
            record["sha256"] = hashlib.sha256(response["body"]).hexdigest()
            try:
                parsed = parse_sitemap_xml(response["body"])
                record["kind"] = parsed["kind"]
                record["url_count"] = parsed.get("url_count", 0)
                record["sitemap_count"] = parsed.get("sitemap_count", 0)
                record["lastmod_count"] = parsed.get("lastmod_count", len(parsed.get("lastmods", [])))
                if parsed["kind"] == "urlset":
                    page_urls.extend(parsed["urls"])
                else:
                    queue.extend(parsed["sitemaps"])
                archive_name = f"{slug}_{len(fetched_sitemaps)+1:02d}.xml.gz"
                archive_path = site_root / "sitemaps" / archive_name
                _write_gzip(archive_path, response["body"])
                record["archive"] = str(archive_path)
            except ValueError as exc:
                record["parse_error"] = str(exc)
        fetched_sitemaps.append(record)

    unique_page_urls = list(dict.fromkeys(page_urls))
    if unique_page_urls:
        url_payload = (chr(10).join(unique_page_urls) + chr(10)).encode("utf-8")
        _write_gzip(site_root / "url_lists" / f"{slug}.urls.txt.gz", url_payload)

    has_valid_sitemap = any(record["kind"] in {"urlset", "sitemapindex"} for record in fetched_sitemaps)
    if unique_page_urls:
        sitemap_status = "found"
    elif has_valid_sitemap:
        sitemap_status = "found_empty"
    elif any(record["status"] == 200 for record in fetched_sitemaps):
        sitemap_status = "unreadable"
    else:
        sitemap_status = "not_found"
    return {
        "id": site_id, "name": site.get("name"), "url": site["url"],
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "homepage_http_status": home["status"], "homepage_final_url": home["final_url"],
        "homepage_error": home["error"], "homepage_truncated": home["truncated"],
        "homepage_bytes": len(home["body"]), "homepage_headers": _header_subset(home["headers"]),
        "homepage_seo": homepage_seo,
        "robots_url": robots_url, "robots_http_status": robots_response["status"],
        "robots_error": robots_response["error"], "robots_rules": robots,
        "sitemap": {
            "status": sitemap_status, "discovered_candidates": _candidate_sitemaps(base_url, robots["sitemaps"]),
            "document_count": len(fetched_sitemaps), "document_limit_reached": bool(queue),
            "urlset_count": sum(r["kind"] == "urlset" for r in fetched_sitemaps),
            "index_count": sum(r["kind"] == "sitemapindex" for r in fetched_sitemaps),
            "url_count_with_duplicates": len(page_urls), "unique_url_count": len(unique_page_urls),
            "lastmod_count": sum(r["lastmod_count"] for r in fetched_sitemaps),
            "page_urls": unique_page_urls, "documents": fetched_sitemaps,
        },
    }


def audit_inventory(sites: list, outdir: str, workers: int = 5) -> list:
    """Audit a site inventory concurrently while preserving its input order."""
    Path(outdir).mkdir(parents=True, exist_ok=True)
    results = [None] * len(sites)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {pool.submit(audit_site, site, outdir): (index, site) for index, site in enumerate(sites)}
        for future in as_completed(futures):
            index, site = futures[future]
            try:
                results[index] = future.result()
            except Exception as exc:
                results[index] = {
                    "id": site.get("id"), "name": site.get("name"), "url": site.get("url"),
                    "error": f"{type(exc).__name__}: {exc}",
                }
    return results

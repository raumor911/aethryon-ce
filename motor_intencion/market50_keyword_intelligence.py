"""Public-site keyword footprint analysis for the RAUVIA market-50 sample.

This is a lexical reverse-engineering proxy. It does not query keyword volume,
rankings, impressions, Google index coverage, or paid-search data.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlparse

from market50_audit import extract_homepage_seo, fetch_url

TAXONOMY = {
    "tecnologia_ia": {
        "tecnologia", "tecnologico", "tecnologia", "digital", "transformacion", "automatizacion",
        "software", "erp", "crm", "sap", "inteligencia artificial", "ia", "ai", "datos",
        "data", "sistemas", "ciberseguridad", "cloud", "nube", "desarrollo", "app",
    },
    "finanzas_fiscal": {
        "finanzas", "financiero", "financiera", "cfo", "flujo", "efectivo", "rentabilidad",
        "margen", "presupuesto", "contabilidad", "contable", "fiscal", "impuestos", "tributario",
        "valuacion", "costos", "tesoreria", "nomina",
    },
    "talento_rh": {
        "recursos humanos", "rh", "talento", "capital humano", "liderazgo", "coaching",
        "cultura", "capacitacion", "reclutamiento", "seleccion", "desarrollo humano", "personas",
    },
    "procesos_operacion": {
        "procesos", "proceso", "operacion", "operaciones", "eficiencia", "reingenieria",
        "calidad", "logistica", "cadena de valor", "manufactura", "productividad", "mejora continua",
        "institucionalizacion", "supply chain", "inventario",
    },
    "comercial_marketing": {
        "ventas", "venta", "comercial", "marketing", "posicionamiento", "seo", "leads",
        "captacion", "cliente", "clientes", "b2b", "prospectos", "marca", "publicidad",
        "embudo", "ecommerce", "redes sociales",
    },
    "estrategia_gestion": {
        "estrategia", "estrategico", "planeacion", "negocio", "negocios", "crecimiento",
        "direccion", "administracion", "gestion", "empresa", "empresarial", "pymes", "pyme",
        "diagnostico", "consultoria", "gobierno corporativo", "expansion",
    },
    "legal_riesgo": {
        "legal", "compliance", "riesgo", "auditoria", "contratos", "laboral", "mercantil",
        "proteccion de datos", "normatividad", "regulatorio",
    },
}

STOPWORDS = {
    "a", "al", "ante", "con", "como", "de", "del", "desde", "el", "en", "es", "esta", "este",
    "la", "las", "lo", "los", "mi", "o", "para", "por", "que", "se", "sin", "sobre", "su", "sus",
    "tu", "tus", "un", "una", "uno", "y", "www", "mx", "com", "html", "php", "pagina", "page",
    "home", "inicio", "contacto", "contact", "servicios", "service", "nosotros", "about", "politica",
    "privacidad", "aviso", "cookies", "categoria", "category", "tag", "author", "feed", "blog", "noticias",
    "articulos", "recursos", "search", "index", "post", "wp", "uploads", "sitemap", "the", "and", "for",
}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", (text or "").lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", text).strip()


def classify_terms(text: str, min_hits: int = 1) -> dict:
    """Count taxonomy expressions once each per normalized text field."""
    clean = normalize(text)
    result = {}
    for category, terms in TAXONOMY.items():
        hits = 0
        for term in terms:
            pattern = r"(?<![a-z0-9])" + re.escape(normalize(term)) + r"(?![a-z0-9])"
            hits += len(re.findall(pattern, clean))
        if hits >= min_hits:
            result[category] = hits
    return result


def classify_competitive_relation(scores: dict, declared_segment: str = "") -> str:
    """Classify substitution from public positioning; unknown is kept unknown."""
    if not scores:
        return "no_determinable_por_evidencia_publica"
    segment = normalize(declared_segment)
    # Specialist labels take priority: they may be referral/implementation
    # alternatives, but are not treated as substitutes for broad RAUVIA work.
    specialist_markers = (
        "cfo", "finanzas", "fiscal", "contable", "valuacion", "recursos humanos",
        "talento", "marketing", "seo", "sap", "erp", "software",
    )
    if any(marker in segment for marker in specialist_markers):
        return "adyacente_especialista"
    direct = sum(scores.get(key, 0) for key in ("procesos_operacion", "estrategia_gestion", "tecnologia_ia", "comercial_marketing"))
    specialist = sum(scores.get(key, 0) for key in ("finanzas_fiscal", "talento_rh", "legal_riesgo"))
    if direct >= 3 and direct >= specialist:
        return "competidor_potencial_directo"
    if specialist > direct:
        return "adyacente_especialista"
    return "adyacente_o_no_determinado"


def _url_text(url: str) -> str:
    parsed = urlparse(url)
    path = unquote(parsed.path)
    return re.sub(r"[-_/.,]+", " ", path)


def _tokens(text: str) -> list:
    clean = normalize(text)
    return [token for token in re.findall(r"[a-z0-9]{3,}", clean) if token not in STOPWORDS and not token.isdigit()]


def choose_sample_urls(home_url: str, page_urls: list, limit: int) -> list:
    """Choose transparent, bounded page samples without favoring one taxonomy."""
    unique = list(dict.fromkeys([home_url, *page_urls]))
    if len(unique) <= limit:
        return unique
    buckets = {key: [] for key in TAXONOMY}
    neutral = []
    for url in unique[1:]:
        categories = classify_terms(_url_text(url))
        if categories:
            for key in sorted(categories):
                buckets[key].append(url)
        else:
            neutral.append(url)
    selected = [home_url]
    for key in sorted(buckets):
        for url in buckets[key]:
            if url not in selected:
                selected.append(url)
                break
    for group in (neutral, [u for urls in buckets.values() for u in urls]):
        for url in group:
            if url not in selected:
                selected.append(url)
            if len(selected) >= limit:
                return selected
    return selected[:limit]


def fetch_page_signal(url: str) -> dict:
    try:
        response = fetch_url(url, timeout=15, max_bytes=2_000_000)
    except Exception as exc:
        return {"url": url, "status": None, "final_url": url, "error": f"{type(exc).__name__}: {exc}"}
    record = {"url": url, "status": response["status"], "final_url": response["final_url"], "error": response["error"]}
    if response["body"] and response["status"] and 200 <= response["status"] < 300:
        try:
            seo = extract_homepage_seo(response["body"], response["final_url"])
            record.update({
                "title": seo.get("title"), "meta_description": seo.get("meta_description"),
                "h1": seo.get("h1_texts", [])[:2],
            })
        except ValueError:
            record["parse_error"] = True
    return record


def analyse_site(site: dict, audit_by_id: dict, sample_limit: int) -> dict:
    audit = audit_by_id.get(site["id"], {})
    sitemap = audit.get("sitemap") or {}
    page_urls = sitemap.get("page_urls") or []
    home = audit.get("homepage_final_url") or site["url"]
    url_corpus = "\n".join(_url_text(url) for url in page_urls)
    url_scores = Counter(classify_terms(url_corpus))
    sample_urls = choose_sample_urls(home, page_urls, sample_limit)
    signals = [fetch_page_signal(url) for url in sample_urls]
    field_texts = []
    for item in signals:
        field_texts.extend([item.get("title") or "", item.get("meta_description") or "", " ".join(item.get("h1") or [])])
    onpage_corpus = "\n".join(field_texts)
    onpage_scores = Counter(classify_terms(onpage_corpus))
    # Sitemap lexical footprint has breadth; sampled titles/meta/H1 are stronger semantic evidence.
    combined = Counter(url_scores)
    for key, value in onpage_scores.items():
        combined[key] += value * 3
    token_counts = Counter(_tokens(url_corpus + "\n" + onpage_corpus))
    active = {key: int(value) for key, value in combined.items() if value > 0}
    return {
        "id": site["id"], "name": site["name"], "url": site["url"], "declared_segment": site.get("segment"),
        "sitemap_status": sitemap.get("status"), "sitemap_url_count": sitemap.get("unique_url_count"),
        "sampled_page_count": len(sample_urls),
        "sampled_pages_ok": sum(bool(item.get("status") and 200 <= item["status"] < 300) for item in signals),
        "taxonomy_scores": dict(sorted(active.items(), key=lambda x: (-x[1], x[0]))),
        "subniches": [key for key, _ in sorted(active.items(), key=lambda x: (-x[1], x[0]))],
        "competitive_relation_to_rauvia": classify_competitive_relation(active, site.get("segment", "")),
        "top_lexical_terms": [{"term": key, "count": value} for key, value in token_counts.most_common(15)],
        "sampled_page_evidence": signals,
    }


def build_report(inventory: dict, audit: dict, sample_limit: int, workers: int) -> dict:
    sites = inventory["sites"]
    audit_by_id = {item["id"]: item for item in audit["sites"]}
    results = [None] * len(sites)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {pool.submit(analyse_site, site, audit_by_id, sample_limit): idx for idx, site in enumerate(sites)}
        for future in concurrent.futures.as_completed(futures):
            results[futures[future]] = future.result()
    totals = Counter()
    for item in results:
        totals.update(item["subniches"])
    relation_counts = Counter(item["competitive_relation_to_rauvia"] for item in results)
    return {
        "run_id": "MKT50-20261115-002-keyword-footprint",
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "method": {
            "name": "Public lexical footprint reverse engineering",
            "inputs": "Archived sitemap URLs plus fresh bounded samples of public page title, meta description and H1.",
            "sample_limit_per_site": sample_limit,
            "limitations": [
                "Not Google Search Console, Google Ads Keyword Planner, SERP ranking, search-volume or index-coverage data.",
                "Sitemap URL slugs and page metadata are proxies for thematic coverage, not evidence of traffic or lead generation.",
                "Competitive relationship is inferred from public offer overlap, not from market share, pricing, geography, delivery quality or client overlap.",
            ],
        },
        "taxonomy": {key: sorted(values) for key, values in TAXONOMY.items()},
        "summary": {
            "sites": len(results), "subniche_site_counts": dict(sorted(totals.items(), key=lambda x: (-x[1], x[0]))),
            "competitive_relation_counts": dict(sorted(relation_counts.items())),
        },
        "sites": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--audit", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--sample-limit", type=int, default=10)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    inventory = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
    audit = json.loads(Path(args.audit).read_text(encoding="utf-8"))
    report = build_report(inventory, audit, args.sample_limit, args.workers)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()

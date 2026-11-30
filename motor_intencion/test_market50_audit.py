import gzip
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from market50_audit import audit_inventory, audit_site, extract_homepage_seo, parse_robots_txt, parse_sitemap_xml


class ParseSitemapXmlTests(unittest.TestCase):
    def test_parses_namespaced_urlset_entries_and_lastmod(self):
        xml = b'''<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.mx/a</loc><lastmod>2026-11-01</lastmod></url><url><loc>https://example.mx/b</loc></url></urlset>'''
        result = parse_sitemap_xml(xml)
        self.assertEqual(result["kind"], "urlset")
        self.assertEqual(result["urls"], ["https://example.mx/a", "https://example.mx/b"])
        self.assertEqual(result["url_count"], 2)
        self.assertEqual(result["lastmod_count"], 1)

    def test_parses_sitemapindex_children(self):
        xml = b'''<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap><loc>https://example.mx/map-1.xml</loc></sitemap><sitemap><loc>https://example.mx/map-2.xml</loc></sitemap></sitemapindex>'''
        result = parse_sitemap_xml(xml)
        self.assertEqual(result["kind"], "sitemapindex")
        self.assertEqual(result["sitemaps"], ["https://example.mx/map-1.xml", "https://example.mx/map-2.xml"])
        self.assertEqual(result["sitemap_count"], 2)

    def test_parses_gzipped_urlset(self):
        xml = b'''<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.mx/a</loc></url></urlset>'''
        result = parse_sitemap_xml(gzip.compress(xml))
        self.assertEqual(result["url_count"], 1)
        self.assertEqual(result["urls"], ["https://example.mx/a"])

    def test_rejects_malformed_xml(self):
        with self.assertRaises(ValueError):
            parse_sitemap_xml(b"<urlset><url>")


class RobotsAndHomepageTests(unittest.TestCase):
    def test_robots_extracts_sitemap_and_blocked_paths(self):
        text = "User-agent: *\nDisallow: /private/\nAllow: /private/public/\nSitemap: https://example.mx/sitemap.xml\n"
        result = parse_robots_txt(text)
        self.assertEqual(result["sitemaps"], ["https://example.mx/sitemap.xml"])
        self.assertEqual(result["disallow"], ["/private/"])
        self.assertEqual(result["allow"], ["/private/public/"])

    def test_homepage_parser_extracts_core_onpage_fields(self):
        html = b'''<html lang="es-MX"><head><title>Consultoria PyME</title><meta name="description" content="Ayudamos a crecer"><meta name="robots" content="index,follow"><link rel="canonical" href="/"><script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization"}</script></head><body><h1>Ordena tu empresa</h1><h2>Servicios</h2><img src="a.jpg" alt="Equipo"><img src="b.jpg"><a href="/contacto">Contacto</a><a href="https://outside.mx">External</a></body></html>'''
        result = extract_homepage_seo(html, "https://example.mx/")
        self.assertEqual(result["lang"], "es-MX")
        self.assertEqual(result["title"], "Consultoria PyME")
        self.assertEqual(result["meta_description"], "Ayudamos a crecer")
        self.assertEqual(result["canonical"], "https://example.mx/")
        self.assertEqual(result["h1_count"], 1)
        self.assertEqual(result["h2_count"], 1)
        self.assertEqual(result["image_count"], 2)
        self.assertEqual(result["images_with_alt"], 1)
        self.assertIn("Organization", result["jsonld_types"])


class AuditSiteIntegrationTests(unittest.TestCase):
    def setUp(self):
        class Handler(BaseHTTPRequestHandler):
            base_url = ""

            def do_GET(self):
                from urllib.parse import urlsplit
                path = urlsplit(self.path).path
                if path == "/robots.txt":
                    body = f"User-agent: *\nAllow: /\nSitemap: {self.base_url}/sitemap.xml\n".encode()
                    content_type = "text/plain"
                    status = 200
                elif path == "/sitemap.xml":
                    body = f"<urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'><url><loc>{self.base_url}/</loc></url><url><loc>{self.base_url}/contact</loc></url></urlset>".encode()
                    content_type = "application/xml"
                    status = 200
                elif path in {"/sitemap_index.xml", "/sitemap-index.xml", "/wp-sitemap.xml"}:
                    body = b"Not found"
                    content_type = "text/plain"
                    status = 404
                else:
                    body = b"<html lang='es'><head><title>Audit Test</title></head><body><h1>Test</h1></body></html>"
                    content_type = "text/html"
                    status = 200
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                return

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"
        Handler.base_url = self.base_url
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.thread.join(timeout=3)
        self.server.server_close()

    def test_audit_site_fetches_home_robots_sitemap_and_archives(self):
        with tempfile.TemporaryDirectory() as outdir:
            results = audit_inventory([{"id": "TST", "name": "Test site", "url": self.base_url}], outdir, workers=1)
            self.assertEqual(len(results), 1)
            result = results[0]
            self.assertEqual(result["homepage_http_status"], 200)
            self.assertEqual(result["homepage_seo"]["title"], "Audit Test")
            self.assertEqual(result["sitemap"]["unique_url_count"], 2)
            self.assertTrue(all("parse_error" not in doc for doc in result["sitemap"]["documents"] if doc["status"] != 200))
            self.assertTrue(os.listdir(os.path.join(outdir, "sitemaps")))
            self.assertTrue(os.listdir(os.path.join(outdir, "robots")))


if __name__ == "__main__":
    unittest.main()

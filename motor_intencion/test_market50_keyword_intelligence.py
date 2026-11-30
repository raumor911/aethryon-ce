import unittest
from unittest.mock import patch

from market50_keyword_intelligence import (
    analyse_site,
    classify_terms,
    classify_competitive_relation,
    fetch_page_signal,
)


class KeywordIntelligenceTests(unittest.TestCase):
    def test_classify_terms_assigns_multiple_subniches_from_spanish_text(self):
        result = classify_terms(
            "Automatización de procesos, ERP, CRM e inteligencia artificial para ventas",
            min_hits=1,
        )
        self.assertEqual(
            result,
            {"tecnologia_ia": 4, "procesos_operacion": 1, "comercial_marketing": 1},
        )

    def test_classify_competitive_relation_flags_fiscal_specialist_as_adjacent(self):
        result = classify_competitive_relation({"finanzas_fiscal": 5})
        self.assertEqual(result, "adyacente_especialista")

    def test_classify_competitive_relation_flags_operations_and_tech_as_direct(self):
        result = classify_competitive_relation({"procesos_operacion": 3, "tecnologia_ia": 2})
        self.assertEqual(result, "competidor_potencial_directo")
    def test_classify_competitive_relation_flags_marketing_specialist_as_adjacent(self):
        result = classify_competitive_relation(
            {"comercial_marketing": 20, "estrategia_gestion": 4},
            declared_segment="marketing digital y SEO",
        )
        self.assertEqual(result, "adyacente_especialista")

    def test_fetch_page_signal_returns_error_record_when_fetch_raises(self):
        with patch("market50_keyword_intelligence.fetch_url", side_effect=UnicodeEncodeError("ascii", "ó", 0, 1, "bad")):
            result = fetch_page_signal("https://example.test/operación")
        self.assertIsNone(result["status"])
        self.assertIn("UnicodeEncodeError", result["error"])
    def test_analyse_site_handles_unsuccessful_sample_pages(self):
        site = {"id": "X", "name": "X", "url": "https://example.test", "segment": "procesos"}
        audit = {"X": {"homepage_final_url": "https://example.test", "sitemap": {"status": "found", "unique_url_count": 1, "page_urls": ["https://example.test/procesos"]}}}
        with patch("market50_keyword_intelligence.fetch_page_signal", return_value={"status": None, "error": "network"}):
            result = analyse_site(site, audit, sample_limit=2)
        self.assertEqual(result["sampled_pages_ok"], 0)


if __name__ == "__main__":
    unittest.main()

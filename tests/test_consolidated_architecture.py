"""Regression checks for central source configuration and the split intelligence build."""
import datetime as dt
import importlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))


class ConsolidationTests(unittest.TestCase):
    def test_source_configuration_exports_in_both_import_modes(self):
        bindings = (
            ("research_collector", "wide", "SOURCE_CATALOG", "SOURCE_CATALOG"),
            ("adjacent_discovery", "adjacent", "STATIC_FEEDS", "STATIC_FEEDS"),
            ("adjacent_discovery", "adjacent", "GITHUB_RELEASE_REPOS", "GITHUB_RELEASE_REPOS"),
            ("expanded_discovery", "expanded", "PROJECT_PRIMARY_FEEDS", "PROJECT_PRIMARY_FEEDS"),
            ("expanded_discovery", "expanded", "COIN_LENSES", "COIN_LENSES"),
            ("crypto_evidence_engine", "structured", "SOURCES", "SOURCES"),
            ("evidence_extensions", "structured", "EXTRA_SOURCES", "EXTRA_SOURCES"),
            ("targeted_primary_context", "identity", "REGISTRY", "REGISTRY"),
            ("coin_context_sources", "identity", "VERIFIED_PROVIDER_ALIASES", "VERIFIED_PROVIDER_ALIASES"),
            ("snapshot_governance_sources", "identity", "SPACES", "SNAPSHOT_PROJECT_SPACES"),
            ("structured_evidence", "identity", "SPACES", "STRUCTURED_QUERY_SPACES"),
            ("coin_repository_releases", "identity", "REPOSITORY_QUARANTINE", "REPOSITORY_QUARANTINE"),
            ("coin_primary_feed_research", "identity", "PROJECT_WEBSITE_QUARANTINE", "PROJECT_WEBSITE_QUARANTINE"),
            ("coin_project_sitemap_news", "identity", "EXCLUDED_WEBSITES", "EXCLUDED_WEBSITES"),
            ("intelligence.config", "identity", "DENY_EXCHANGE", "DENY_EXCHANGE"),
            ("collector", "endpoints", "CMC_BASE", "MARKET_CMC_BASE"),
        )
        for prefix in ("", "src."):
            for module, config, alias, original in bindings:
                with self.subTest(prefix=prefix, module=module, alias=alias):
                    consumer = importlib.import_module(prefix + module)
                    central = importlib.import_module(prefix + "source_config." + config)
                    self.assertIs(getattr(consumer, alias), getattr(central, original))

    def test_source_semantics_are_not_merged(self):
        from src.source_config import identity, structured
        self.assertIn((3155, "QNT-USDT-SWAP"), identity.DENY_EXCHANGE)
        self.assertIn((28298, "beam.mw"), identity.PROJECT_WEBSITE_QUARANTINE)
        self.assertIn((28298, "beammw/beam"), identity.REPOSITORY_QUARANTINE)
        self.assertIsInstance(identity.SNAPSHOT_PROJECT_SPACES, dict)
        self.assertIsInstance(identity.STRUCTURED_QUERY_SPACES, tuple)
        self.assertEqual(structured.SOURCES[-len(structured.EXTRA_SOURCES):], structured.EXTRA_SOURCES)

    def test_build_uses_original_public_helpers(self):
        for prefix in ("", "src."):
            foi = importlib.import_module(prefix + "free_open_intelligence")
            for name, module in (("load_inputs", "inputs"), ("build_cards", "cards"),
                                 ("enrich_direct", "publisher"), ("build_news_coverage", "audit"),
                                 ("audit_source_context", "audit")):
                helper = importlib.import_module(prefix + "intelligence." + module)
                self.assertIs(getattr(foi, name), getattr(helper, name))

    def test_audit_denominator_and_time_semantics(self):
        from src.intelligence.audit import audit_source_context, build_news_coverage
        cutoff = dt.datetime(2026, 11, 12, 5, tzinfo=dt.timezone.utc)
        common = {"source_plane": "research", "source_id": "test", "title": "Lead",
                  "url": "https://example.org/a", "scope": "ASSET_CANDIDATE",
                  "candidate_cmc_ids": [1], "claim_status": "NOT_VERIFIED"}
        rows = [{**common, "excerpt": "rich", "published_utc": "2026-11-12T04:00:00Z"},
                {**common, "excerpt": "", "published_utc": None}]
        audit = audit_source_context(rows, cutoff, lambda title, excerpt: bool(excerpt))
        self.assertEqual(audit["direct_research_total"], 2)
        self.assertEqual(audit["direct_research_substantive_ratio"], 0.5)
        coverage = build_news_coverage([{"cmc_id": 1, "symbol": "A", "name": "Asset"}], rows[:1], cutoff)
        self.assertEqual(coverage["coins_with_substantive_published_item_24h"], 1)
        self.assertIn("NOT_FACT_CHECKED", coverage["measurement_semantics"])


if __name__ == "__main__":
    unittest.main()

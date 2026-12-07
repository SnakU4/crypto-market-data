"""Offline regression fixtures for the extracted intelligence modules."""
import datetime as dt
import gzip
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from src import intelligence_config as config
from src import intelligence_pit as pit
from src import intelligence_events as events
from src import intelligence_discovery as discovery

CUTOFF = dt.datetime(2026, 11, 12, 5, tzinfo=dt.timezone.utc)
OBS = "2026-11-12T04:30:00Z"
FUTURE = "2026-11-13T00:00:00Z"


class IntelligenceModulesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_timezone_and_cutoff(self):
        self.assertEqual(pit.iso(pit.parse_time("2026-11-12T05:30:00+01:00")), OBS)
        self.assertIsNone(pit.parse_time("2026-11-12"))
        self.assertIsNone(pit.parse_time("not a timestamp"))
        self.assertTrue(pit.is_before({"observed_utc": OBS}, CUTOFF))
        self.assertFalse(pit.is_before({"observed_utc": FUTURE}, CUTOFF))
        self.assertFalse(pit.is_before({"observed_utc": OBS, "published_utc": FUTURE}, CUTOFF))
        self.assertFalse(pit.is_before({"published_utc": OBS}, CUTOFF))

    def test_json_input_contract(self):
        p = self.root / "docs/input.json"
        data = {"z": "ä", "a": 1}
        pit.write(p, data)
        self.assertEqual(pit.read(p), data)
        self.assertEqual(pit.usable_json(self.root, "docs/input.json", OBS, CUTOFF), data)
        self.assertIsNone(pit.usable_json(self.root, "docs/input.json", FUTURE, CUTOFF, required=False))
        with self.assertRaisesRegex(ValueError, "post-cutoff"):
            pit.usable_json(self.root, "docs/input.json", FUTURE, CUTOFF)
        with self.assertRaisesRegex(ValueError, "missing input"):
            pit.usable_json(self.root, "docs/missing.json", OBS, CUTOFF)

    def test_archive_sha_count_and_path(self):
        for domain, folder, count_key in (
            ("engine", "evidence_engine", "records"),
            ("expanded", "expanded_discovery", "full_archive_count"),
        ):
            with self.subTest(domain=domain):
                rel = f"docs/{folder}/archive/test.gz"
                p = self.root / rel
                p.parent.mkdir(parents=True)
                with gzip.open(p, "wt", encoding="utf-8") as f:
                    f.write('{"id": 1}\n')
                status = {"archive_path": rel, "archive_sha256": pit.digest(p), count_key: 1}
                rows, audit = pit.archive(self.root, status, domain)
                self.assertEqual(rows, [{"id": 1}])
                self.assertTrue(audit["verified"])
                with self.assertRaisesRegex(ValueError, "count mismatch"):
                    pit.archive(self.root, {**status, count_key: 2}, domain)
                with self.assertRaisesRegex(ValueError, "SHA mismatch"):
                    pit.archive(self.root, {**status, "archive_sha256": "0" * 64}, domain)
                with self.assertRaisesRegex(ValueError, "bad or missing raw archive"):
                    pit.archive(self.root, {**status, "archive_path": "docs/outside.gz"}, domain)

    def test_full_source_batches(self):
        rel = "docs/research/source_event_batches/batch_01.json"
        rows = [{"id": "one"}, {"id": "two"}]
        pit.write(self.root / rel, {"capture_utc": OBS, "events": rows})
        manifest_path = self.root / "docs/research/source_events_manifest.json"
        manifest = {"capture_utc": OBS, "total_events": 2, "batches": [
            {"path": rel, "sha256": pit.digest(self.root / rel), "count": 2}]}
        status = {"capture_utc": OBS, "rss_events_stored": 2}
        legacy = {"events": rows[:1]}
        self.assertEqual(pit.load_full_research_events(self.root, legacy, status, CUTOFF)[1]["mode"], "LEGACY_READ_INDEX")
        pit.write(manifest_path, manifest)
        loaded, audit = pit.load_full_research_events(self.root, legacy, status, CUTOFF)
        self.assertEqual(loaded, rows)
        self.assertEqual(audit["mode"], "FULL_SHA_VERIFIED_BATCHES")
        with self.assertRaisesRegex(ValueError, "after PIT cutoff"):
            pit.load_full_research_events(self.root, legacy, status, CUTOFF - dt.timedelta(hours=1))
        with self.assertRaisesRegex(ValueError, "status and full source events disagree"):
            pit.load_full_research_events(self.root, legacy, {**status, "rss_events_stored": 1}, CUTOFF)
        with (self.root / rel).open("a", encoding="utf-8") as f:
            f.write("tampered")
        with self.assertRaisesRegex(ValueError, "SHA mismatch"):
            pit.load_full_research_events(self.root, legacy, status, CUTOFF)

    def test_manual_findings_stay_unverified(self):
        p = self.root / "docs/intelligence/manual_inputs/findings.jsonl"
        p.parent.mkdir(parents=True)
        row = {"id": "manual", "title": "Token disclosure", "scope": "ASSET",
               "cmc_ids": [3155], "source_url": "https://example.org/doc",
               "first_observed_utc": OBS}
        p.write_text("\n".join(json.dumps(x) for x in [row, {**row, "id": "future", "first_observed_utc": FUTURE}]) + "\n")
        result, audit = events.load_manual_findings(self.root, CUTOFF, {3155})
        self.assertEqual(audit, {"rows": 2, "eligible": 1, "post_cutoff": 1})
        self.assertEqual(result[0]["candidate_cmc_ids"], [3155])
        self.assertEqual(result[0]["claim_status"], "MANUAL_RESEARCH_SOURCE_ANNOTATION_RECHECK_REQUIRED")
        with self.assertRaisesRegex(ValueError, "unknown CMC ID"):
            events.load_manual_findings(self.root, CUTOFF, {1})

    def test_normalization_and_snapshot_identity(self):
        row = {"event_id": "x", "title": "Proposal", "url": "https://snapshot.box/#/s:one/proposal/0x1",
               "observed_utc": OBS, "query_scoped_ids": [1]}
        a = events.event_doc("expanded", row, CUTOFF)
        b = events.event_doc("expanded", {**row, "event_id": "y", "url": "https://snapshot.box/#/s:two/proposal/0x2", "query_scoped_ids": [2]}, CUTOFF)
        self.assertEqual(a["claim_status"], "NOT_INDEPENDENTLY_VERIFIED")
        self.assertIsNone(events.event_doc("expanded", {**row, "observed_utc": FUTURE}, CUTOFF))
        deduped = events.deduplicate([a, b, a])
        self.assertEqual(len(deduped), 2)
        self.assertEqual(deduped[0]["candidate_cmc_ids"], [1])
        self.assertEqual(deduped[1]["candidate_cmc_ids"], [2])
        self.assertEqual(len(deduped[0]["provenance_ids"]), 2)

    def test_source_configuration_and_direct_imports(self):
        import intelligence_config as direct_config
        import intelligence_pit as direct_pit
        import intelligence_events as direct_events
        import intelligence_discovery as direct_discovery
        self.assertEqual(config.SOURCE_PROJECT_CONTEXT, direct_config.SOURCE_PROJECT_CONTEXT)
        self.assertEqual(config.DENY_EXCHANGE, direct_config.DENY_EXCHANGE)
        self.assertIn((3155, "QNT-USDT-SWAP"), config.DENY_EXCHANGE)
        self.assertEqual(config.SOURCE_PROJECT_CONTEXT["polygon_core_releases"], "POL")
        self.assertEqual(direct_pit.iso(CUTOFF), pit.iso(CUTOFF))
        self.assertEqual(direct_events.clip(" a   b "), events.clip(" a   b "))
        self.assertEqual(direct_discovery.keyword_pairs([]), [])

    def test_adaptive_tasks_and_mocked_rss(self):
        leads = [{"id": name, "source_plane": "adjacent", "source_id": name,
                  "title": f"Emerging settlement architecture {name}", "themes": [],
                  "priority": 0, "candidate_cmc_ids": [], "excerpt": ""}
                 for name in ("alpha", "beta")]
        tasks = discovery.research_tasks([], leads, {"assets": []}, limit=1)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["status"], "PLANNED")
        payload = b'<rss><channel><item><title>Test</title><link>https://example.org/a</link><pubDate>Thu, 12 Nov 2026 04:00:00 GMT</pubDate></item><item><title>Future</title><link>https://example.org/b</link><pubDate>Fri, 13 Nov 2026 04:00:00 GMT</pubDate></item></channel></rss>'
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def read(self, n): return payload
        with patch("urllib.request.urlopen", side_effect=AssertionError("real network forbidden")):
            found, audit = discovery.adaptive_fetch(tasks, CUTOFF, max_requests=1, opener=lambda req, timeout: Response())
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["claim_status"], "SEARCH_RESULT_ONLY")
        self.assertEqual(audit[0]["status"], "OK")
        self.assertEqual(tasks[0]["status"], "QUERIED")


if __name__ == "__main__":
    unittest.main()

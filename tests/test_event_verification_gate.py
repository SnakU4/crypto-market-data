import datetime as dt
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from event_verification_gate import assess, build, UTC

ASSET = {"cmc_id": 1, "name": "Bitcoin", "symbol": "BTC", "events": []}
CUT = dt.datetime(2026, 11, 15, 12, tzinfo=UTC)
BASE = {
    "cmc_id": 1, "category": "TOKENOMICS", "title": "Bitcoin supply update",
    "source_url": "https://example.org/bitcoin-update",
    "first_observed_utc": "2026-11-15T10:00:00Z",
    "publication_utc": "2026-11-15T09:00:00Z",
    "coin_mapping_status": "FULL_PROJECT_NAME_TITLE",
    "source_excerpt": "A" * 200, "source_plane": "research"
}

class VerificationGateTests(unittest.TestCase):
    def test_article_never_self_certifies(self):
        x = assess(BASE, ASSET, CUT)
        self.assertEqual(x["verification_status"], "NOT_INDEPENDENTLY_VERIFIED")
        self.assertFalse(x["event_execution_verified"])
        self.assertFalse(x["token_price_effect_verified"])
        self.assertIn("INDEPENDENT_CLAIM_CORROBORATION_NOT_ESTABLISHED", x["blockers"])
    def test_future_observation_fails_closed(self):
        x = assess({**BASE, "first_observed_utc": "2026-11-15T13:00:00Z"}, ASSET, CUT)
        self.assertFalse(x["point_in_time_eligible"])
        self.assertIn("FIRST_OBSERVED_AFTER_CUTOFF", x["blockers"])
    def test_bad_identity_fails_closed(self):
        x = assess({**BASE, "coin_mapping_status": "AMBIGUOUS_SYMBOL"}, ASSET, CUT)
        self.assertFalse(x["point_in_time_eligible"])
    def test_unknown_publication_time_is_not_fabricated(self):
        x = assess({**BASE, "publication_utc": None}, ASSET, CUT)
        self.assertTrue(x["point_in_time_eligible"])
        self.assertIsNone(x["publication_utc"])
    def test_original_document_not_execution(self):
        x = assess({**BASE, "source_plane": "snapshot_governance"}, ASSET, CUT)
        self.assertIn("ORIGINAL_RECORD_NOT_PROOF_OF_EXECUTION", x["blockers"])
    def test_100_coin_invariant(self):
        ledger = {"by_coin": {str(i): {**ASSET, "cmc_id": i, "events": []} for i in range(1, 101)}}
        out = build(ledger, CUT)
        self.assertEqual(out["counts"]["coins_screened"], 100)
        self.assertEqual(out["counts"]["independently_verified_event_occurrences"], 0)
        ledger["by_coin"].pop("100")
        with self.assertRaises(ValueError): build(ledger, CUT)

if __name__ == "__main__":
    unittest.main()

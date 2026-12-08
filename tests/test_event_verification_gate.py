import datetime as dt
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from event_verification_gate import assess, build, UTC, VERIFIED, load_chain_observations, transfer_matches, TRON_PINS
from semantic_research import candidate_fingerprint
from unittest.mock import patch
from copy import deepcopy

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

class EvidenceIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.event={**BASE,"event_id":"test-proposal","category":"GOVERNANCE",
            "title":"Draft governance proposal","source_url":"https://example.org/proposal"}
        self.ledger={"by_coin":{str(i):{**ASSET,"cmc_id":i,"events":[]}
                                  for i in range(1,101)}}
        self.ledger["by_coin"]["1"]["events"]=[self.event]
        fields=("event_id","cmc_id","category","title","source_url","source_excerpt",
                "publication_utc","first_observed_utc")
        primary={"role":"PRIMARY","url":"https://example.org/proposal","publisher":"Issuer",
                 "access_status":"BODY_READ","observed_utc":"2026-11-15T11:00:00Z",
                 "document_sha256":"a"*64,"exact_claim_evidence":"Draft submitted."}
        secondary={**primary,"role":"INDEPENDENT","url":"https://other.example.net/ballot",
                   "publisher":"Independent index","document_sha256":"b"*64}
        self.review={"event_id":self.event["event_id"],"cmc_id":1,
            "candidate_snapshot":{k:self.event.get(k) for k in fields},
            "reviewed_utc":"2026-11-15T11:30:00Z","reviewer":"fixture",
            "level":"INDEPENDENT_REVIEW","disposition":"CORROBORATED_OCCURRENCE",
            "reason":"Draft exists and was submitted.","sources":[primary,secondary],
            "asserts_execution":False,"exact_confirmed_claim":"Draft submitted",
            "independence_rationale":"Separate chain index","economic_mechanism":"Conditional change",
            "uncertainty":"No execution or approval","unresolved_contradiction":False,
            "gate_scope":"PROPOSAL_OCCURRENCE","gate_matches_material_claim":True,
            "gate_scope_rationale":"Exact draft occurrence only"}

    def report(self, reviews=(), cutoff=CUT):
        return build(self.ledger,CUT,reviews,cutoff)

    def test_explicit_independent_occurrence_counted_not_execution(self):
        out=self.report([("batch",self.review)])
        self.assertEqual(out["counts"]["candidate_claims"],1)
        self.assertEqual(out["counts"]["independently_verified_event_occurrences"],1)
        self.assertEqual(out["counts"]["coins_with_independently_verified_events"],1)
        self.assertFalse(out["priority_queue"][0]["event_execution_verified"])
        self.assertFalse(out["priority_queue"][0]["token_price_effect_verified"])
        self.assertFalse(out["acceptance"]["research_9_out_of_10_certified"])
        self.assertEqual(out["acceptance"]["target_verified_material_claims_fraction"],0.9)
        self.assertEqual(out["acceptance"]["target_substantive_source_fraction"],0.7)

    def test_narrow_scope_is_not_full_candidate_confirmation(self):
        r={**self.review,"gate_matches_material_claim":False}
        out=self.report([("batch",r)])
        self.assertEqual(out["counts"]["independently_verified_event_occurrences"],0)
        self.assertEqual(out["priority_queue"][0]["verification_status"],
                         "REVIEWER_CORROBORATED_SCOPE_NOT_GATE_CERTIFIED")

    def test_later_review_cannot_enter_source_cutoff(self):
        r={**self.review,"reviewed_utc":"2026-11-15T13:00:00Z"}
        self.assertEqual(self.report([("batch",r)])["counts"]["independently_verified_event_occurrences"],0)
        out=self.report([("batch",r)],CUT+dt.timedelta(hours=2))
        self.assertEqual(out["counts"]["independently_verified_event_occurrences"],1)
        self.assertNotEqual(out["asof_utc"],out["verification_cutoff_utc"])

    def test_changed_candidate_or_source_rejected(self):
        r=deepcopy(self.review)
        r["candidate_snapshot"]["source_excerpt"]="Changed"
        self.assertEqual(self.report([("batch",r)])["counts"]["independently_verified_event_occurrences"],0)
        r=deepcopy(self.review)
        r["sources"][1]["publisher"]=r["sources"][0]["publisher"]
        self.assertEqual(self.report([("batch",r)])["counts"]["independently_verified_event_occurrences"],0)

    def test_latest_decision_or_conflict_prevents_promotion(self):
        r={**self.review,"disposition":"SOURCE_ASSERTION_UNRESOLVED",
           "reviewed_utc":"2026-11-15T11:45:00Z"}
        self.assertEqual(self.report([("b1",self.review),("b2",r)])["counts"]["independently_verified_event_occurrences"],0)
        r["reviewed_utc"]=self.review["reviewed_utc"]
        out=self.report([("b1",self.review),("b2",r)])
        self.assertEqual(out["counts"]["independently_verified_event_occurrences"],0)
        self.assertEqual(out["review_import_rejections"]["CONFLICTING_SAME_TIME_REVIEWS"],1)

    def test_execution_assertion_never_promoted_by_proposal_review(self):
        self.event["title"]="[Executed] governance proposal"
        self.review["candidate_snapshot"]["title"]=self.event["title"]
        self.assertEqual(self.report([("batch",self.review)])["counts"]["independently_verified_event_occurrences"],0)

    def test_real_archived_rpc_extract_and_negative_controls(self):
        root=pathlib.Path(__file__).resolve().parents[1]
        rows=load_chain_observations(root/"docs/intelligence")
        self.assertEqual({r["symbol"] for r in rows},{"BTT","JST"})
        for cid,pin in TRON_PINS.items():
            r=next(r for r in rows if r["symbol"]==pin["symbol"])
            event={**BASE,"event_id":pin["event_id"],"cmc_id":cid,"symbol":pin["symbol"],
                   "source_url":pin["url"],"source_excerpt":"A specific transfer "+pin["hash"]}
            replacement={**pin,"candidate_sha256":candidate_fingerprint(event)}
            with patch.dict(TRON_PINS,{cid:replacement}):
                t=dt.datetime(2026,12,8,17,tzinfo=UTC)
                self.assertTrue(transfer_matches(event,r,t))
                self.assertFalse(transfer_matches(event,r,CUT))
                self.assertFalse(transfer_matches({**event,"source_excerpt":"Changed "+pin["hash"]},r,t))
                for key,val in (("data","0"*64),("receipt_result","FAILED"),
                                ("contract","0"*40),("amount","1"),
                                ("raw_artifact_member_sha256","0"*64)):
                    self.assertFalse(transfer_matches(event,{**r,key:val},t))

if __name__ == "__main__":
    unittest.main()

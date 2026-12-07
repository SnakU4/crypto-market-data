import datetime as dt
import pathlib
import sys
import unittest

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
import semantic_research as s

T=dt.datetime(2026,12,7,21,30,tzinfo=dt.timezone.utc)
C={"event_id":"x","cmc_id":1,"category":"GOVERNANCE","title":"Proposal",
   "source_url":"https://example.org/proposal","source_excerpt":"A proposed governance action.",
   "publication_utc":"2026-12-07T20:00:00Z","first_observed_utc":"2026-12-07T20:10:00Z"}

def review(**changes):
    return {"event_id":"x","cmc_id":1,"candidate_snapshot":dict(C),
        "reviewed_utc":"2026-12-07T21:00:00Z","reviewer":"chatgpt_manual",
        "level":"EXCERPT_SCREEN","disposition":"PROPOSAL_ONLY","reason":"No execution evidence.",
        **changes}

class SemanticResearchTests(unittest.TestCase):
    def test_exact_snapshot_binding(self):
        self.assertIsNone(s.validate_decision(review(),C,T))
        self.assertEqual(s.validate_decision(review(),{**C,"source_excerpt":"Different"},T),"CANDIDATE_CHANGED")
        self.assertEqual(s.validate_decision(review(cmc_id=2),C,T),"CANDIDATE_CHANGED")

    def test_time_boundaries(self):
        for t in ("2026-12-07T20:00:00Z","2026-12-07T22:00:00Z","2026-12-07"):
            self.assertEqual(s.validate_decision(review(reviewed_utc=t),C,T),"PIT_REVIEW_NOT_ELIGIBLE")

    def test_excerpt_cannot_verify_occurrence(self):
        self.assertEqual(s.validate_decision(review(disposition="CORROBORATED_OCCURRENCE"),C,T),"EXCERPT_IS_NOT_CORROBORATION")

    def test_body_access_required(self):
        self.assertEqual(s.validate_decision(review(level="ORIGINAL_BODY_REVIEW"),C,T),"PRIMARY_BODY_NOT_READ")

    def test_two_urls_not_automatically_two_independent_publishers(self):
        p={"role":"PRIMARY","url":"https://example.org/proposal","publisher":"Issuer","access_status":"BODY_READ",
            "observed_utc":"2026-12-07T20:30:00Z","document_sha256":"a"*64,"exact_claim_evidence":"Proposal approved."}
        q={**p,"role":"INDEPENDENT","url":"https://other.example.org/report","document_sha256":"b"*64}
        r=review(level="INDEPENDENT_REVIEW",disposition="CORROBORATED_OCCURRENCE",sources=[p,q])
        self.assertEqual(s.validate_decision(r,C,T),"NO_DISTINCT_PRIMARY_AND_INDEPENDENT_BODY")
        q["publisher"]="Separate analyst"
        self.assertEqual(s.validate_decision(r,C,T),"MISSING_EXACT_CLAIM_OR_LIMITS")
        r.update(exact_confirmed_claim="Approval only",independence_rationale="Independent records",
                 economic_mechanism="Governance authorization",uncertainty="Execution unknown",
                 unresolved_contradiction=False,asserts_execution=True)
        self.assertEqual(s.validate_decision(r,C,T),"EXECUTION_EVIDENCE_MISSING")
        r["asserts_execution"]=False
        self.assertIsNone(s.validate_decision(r,C,T))

if __name__=="__main__":
    unittest.main()

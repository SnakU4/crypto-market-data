"""Source-only evidence dossier tests: numbers, unconfirmed facts and full coverage."""
import pathlib
import sys
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
import event_evidence_dossiers as m

class Tests(unittest.TestCase):
    def test_full_coin_population_and_no_claim_verification(self):
        e={"category":"GOVERNANCE","title":"Uniswap proposes a fee change of 12%",
           "source_excerpt":("Uniswap DAO members proposed a fee change of "
              "12% on 14 November, documenting the allocation mechanisms "
              "and governance voting rules. The proposal remains pending "
              "offchain and has no documented onchain execution record."),
           "source_url":"https://snapshot.box/#/s:uniswapgovernance.eth/proposal/0xabc",
           "source_domain":"snapshot.box","source_event_id":"SN:1",
           "publication_utc":"2026-11-14T12:00:00Z",
           "first_observed_utc":"2026-11-14T12:10:00Z",
           "publication_window":"0_24H",
           "source_origin":"SNAPSHOT_DIRECT_OFFCHAIN_GOVERNANCE_RECORD_NOT_ONCHAIN_EXECUTION",
           "coin_mapping_status":"PROJECT_SOURCE_ASSOCIATED",
           "event_id":"MC:123"}
        rows={str(i):{"cmc_id":i,"symbol":"T"+str(i),"name":"Test "+str(i),
             "candidate_count":0,"categories":{},"events":[]} for i in range(1,101)}
        rows["3"]={"cmc_id":3,"symbol":"UNI","name":"Uniswap",
            "candidate_count":1,"categories":{"GOVERNANCE":1},"events":[e]}
        ledger={"cutoff_utc":"2026-11-14T18:00:00Z","by_coin":rows}
        report=m.build(ledger)
        self.assertTrue(report["full_100_coin_dossiers"])
        self.assertEqual(report["metrics"]["coins_with_evidence_dossiers"],1)
        self.assertEqual(report["metrics"]["independently_verified_event_claims"],0)
        doc=report["coins"]["3"]["dossiers"][0]
        self.assertTrue(doc["numbers_in_source_text_unverified"])
        self.assertTrue(doc["offchain_proposal_existence_verifiable_from_publisher"])
        self.assertFalse(doc["factual_claim_verified_by_independent_source"])
        self.assertTrue(report["coins"]["10"]["missing_source_research_by_category"]["SECURITY_INCIDENT"])
    def test_independent_domain_same_title_is_only_lead_not_fact_check(self):
        a={"category":"GOVERNANCE","title":"Uniswap fee proposal expansion approved",
           "source_excerpt":"Governance text mentions the revised fee proposal and status.",
           "source_url":"https://example.com/news/uniswap-fees",
           "source_domain":"example.com","publication_utc":"2026-11-14T15:00:00Z",
           "first_observed_utc":"2026-11-14T15:01:00Z","publication_window":"0_24H",
           "source_origin":"THIRD_PARTY_OR_UNVERIFIED_NEWS"}
        b={**a,"source_url":"https://different.example.net/post/uniswap-fees",
           "source_domain":"different.example.net"}
        payload={"cutoff_utc":"2026-11-14T18:00:00Z","by_coin":{"1":{
            "cmc_id":1,"symbol":"UNI","name":"Uniswap","candidate_count":2,
            "categories":{"GOVERNANCE":2},"events":[a,b]}}}
        report=m.build(payload)
        z=report["coins"]["1"]["dossiers"][0]
        self.assertEqual(len(z["possible_cross_source_followups"]),1)
        self.assertFalse(z["factual_claim_verified_by_independent_source"])
        self.assertEqual(report["metrics"]["cross_domain_topic_candidates_count"],2)

if __name__=="__main__":unittest.main()

import datetime as dt
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
from intelligence.primary_documents import acquire
import free_crypto_original_articles as index

NOW=dt.datetime.now(dt.timezone.utc)
ASSET={"cmc_id":2394,"name":"Telcoin","symbol":"TEL"}
URL="https://example.org/telcoin-announcement"
DOC=(2394,"Telcoin","TEL",URL,"Telcoin network announcement",None,
     ("Telcoin Association","restricted"),"ISSUER_PRESS_RELEASE")
BODY=("The Telcoin Association announced a restricted launch for telecom validators. "
      "Founding mobile operators must complete governance onboarding before public access. "
      "The planned cross-chain bridge is separate from network genesis. "
      "The issuer specifies eligibility requirements for validator participation, "
      "and the announcement does not establish any change in token circulation. ")


class PrimaryDocumentTests(unittest.TestCase):
    def test_require_actual_text_and_exact_cmc_identity(self):
        for body in ("Telcoin Association restricted", "Different token news "*30):
            rows,_,audit=acquire([ASSET],set(),{},NOW,True,
                fetcher=lambda _:body,documents=[DOC],clock=lambda:NOW)
            self.assertEqual(rows,[])
            self.assertNotEqual(audit[0]["status"],"SUBSTANTIVE_ORIGINAL_BODY")
        rows,_,audit=acquire([{**ASSET,"symbol":"OTHER"}],set(),{},NOW,True,
            fetcher=lambda _:self.fail("wrong identity"),documents=[DOC],clock=lambda:NOW)
        self.assertEqual((rows,audit),([],[]))

    def test_first_observed_and_no_inferred_date(self):
        rows,checks,audit=acquire([ASSET],set(),{},NOW,True,
            fetcher=lambda _:BODY,documents=[DOC],clock=lambda:NOW)
        self.assertEqual(len(rows),1)
        self.assertIsNone(rows[0]["published_utc"])
        self.assertEqual(rows[0]["candidate_cmc_ids"],[2394])
        self.assertTrue(rows[0]["not_independent_claim_verification"])
        self.assertEqual(audit[0]["status"],"SUBSTANTIVE_ORIGINAL_BODY")
        self.assertEqual(acquire([ASSET],set(),checks,NOW,True,
            fetcher=lambda _:self.fail("cooldown"),documents=[DOC],clock=lambda:NOW)[0],[])
        self.assertEqual(acquire([ASSET],set(),{},NOW,False,
            fetcher=lambda _:self.fail("offline"),documents=[DOC],clock=lambda:NOW)[0],[])

    def test_endpoint_failure_circuit(self):
        assets=[{"cmc_id":i,"name":"Sample "+str(i),"symbol":"S"+str(i)} for i in range(1,6)]
        calls=[]
        def missing(url):
            calls.append(url)
            return [],"HTTP_404"
        with tempfile.TemporaryDirectory() as tmp:
            _,history,audit=index.collect(tmp,assets,[],NOW,network=True,
                index_fetcher=missing,sleep=lambda _:None)
            self.assertEqual(len(calls),2)
            self.assertTrue(audit["source_index_endpoint_unavailable"])
            self.assertFalse(audit["source_index_rate_limited"])
            p=pathlib.Path(tmp)/index.CACHE
            p.parent.mkdir(parents=True,exist_ok=True)
            import json
            p.write_text(json.dumps(history))
            _,_,audit=index.collect(tmp,assets,[],NOW,network=True,
                index_fetcher=lambda _:self.fail("circuit open"),sleep=lambda _:None)
            self.assertEqual(audit["coins_index_queried"],0)

if __name__=="__main__":
    unittest.main()

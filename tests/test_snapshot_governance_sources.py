"""Offline tests for source-pinned keyless public Snapshot DAO proposals."""
import datetime as dt
import json
import pathlib
import sys
import tempfile
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
import snapshot_governance_sources as src

NOW=dt.datetime.now(dt.timezone.utc)
TEXT=("The Uniswap community is voting on a concrete protocol fee allocation "
      "proposal. This vote would change the fee switch configuration across "
      "specified automated market pools and establish a governance review "
      "process with a quorum requirement, risk constraints, operating "
      "procedures, reporting conditions, financial reconciliation and "
      "future onchain execution subject to a separate approved transaction.")
UNI={"cmc_id":7083,"name":"Uniswap","symbol":"UNI"}
PID="0x"+"a"*64

def sample(space="uniswapgovernance.eth",name="Uniswap Governance",when=None):
    return {"id":PID,"title":"Protocol Fee Expansion governance vote",
        "body":TEXT,
        "created":int((when or (NOW-dt.timedelta(hours=6))).timestamp()),
        "start":int((NOW-dt.timedelta(hours=5)).timestamp()),
        "end":int((NOW+dt.timedelta(days=4)).timestamp()),
        "state":"active",
        "space":{"id":space,"name":name,"symbol":"UNI"}}

class SnapshotQuality(unittest.TestCase):
    def test_pinned_identity_valid_proposal_and_pit_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            docs,cache,audit=src.collect(tmp,[UNI],NOW,network=True,
                query_fn=lambda space,since:([sample()],"OK"))
            self.assertEqual(audit["checked_spaced_coins"],1)
            self.assertEqual(audit["proposals_substantive_new"],1)
            self.assertEqual(len(docs),1)
            self.assertEqual(docs[0]["candidate_cmc_ids"],[7083])
            self.assertEqual(docs[0]["snapshot_state"],"active")
            self.assertTrue(docs[0]["offchain_passage_is_not_onchain_execution"])
            self.assertEqual(docs[0]["source_plane"],"snapshot_governance")
            p=pathlib.Path(tmp)/src.CACHE;p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(json.dumps(cache),encoding="utf-8")
            restored,_,_ =src.collect(tmp,[UNI],NOW+dt.timedelta(minutes=2),network=False,
                query_fn=lambda *a: (_ for _ in ()).throw(AssertionError("No HTTP allowed")))
            self.assertEqual(len(restored),1)
            earlier,_,_=src.collect(tmp,[UNI],NOW-dt.timedelta(days=3),network=False)
            self.assertEqual(earlier,[])
    def test_wrong_space_project_or_future_proposal_rejected(self):
        record=src.SPACES[7083]
        for proposal in (sample("evil.eth"),sample(name="Other DAO"),
            sample(when=NOW+dt.timedelta(hours=2))):
            event,why=src.transform(proposal,UNI,record,NOW,src.utc(NOW))
            self.assertIsNone(event,why)
    def test_api_keyless_shape_with_no_credential_or_unknown_endpoint(self):
        class Response:
            def __init__(self,payload):self.payload=payload
            def __enter__(self):return self
            def __exit__(self,*args):return False
            def read(self,n):return self.payload[:n]
            def geturl(self):return src.API
        def opener(req,timeout):
            self.assertEqual(req.full_url,src.API)
            self.assertNotIn("Authorization",dict(req.header_items()))
            body=json.loads(req.data)
            self.assertIn("proposals",body["query"])
            self.assertEqual(body["variables"]["space"],"uniswapgovernance.eth")
            return Response(json.dumps({"data":{"proposals":[sample()]}}).encode())
        rows,why=src.query("uniswapgovernance.eth",int(NOW.timestamp()),opener=opener)
        self.assertEqual(why,"OK")
        self.assertEqual(len(rows),1)

if __name__=="__main__":unittest.main()

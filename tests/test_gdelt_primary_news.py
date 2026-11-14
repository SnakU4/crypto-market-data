"""No-network regression tests: direct publisher GDELT research and strict timestamps."""
import datetime as dt
import json
import pathlib
import sys
import tempfile
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
import gdelt_primary_news as m
NOW=dt.datetime.now(dt.timezone.utc)
ASSET={"cmc_id":7083,"symbol":"UNI","name":"Uniswap"}
SOURCE="https://example.org/crypto/uniswap-governance-vote"
BODY=("Uniswap governance members opened a public vote on a possible "
      "protocol fee allocation parameter change. The report describes "
      "the governing organization, the DAO proposal status, the affected "
      "pool fee mechanism, the network participants, objections raised "
      "by several delegates and a suggested implementation schedule. "
      "This is a source report only, not proof of an executed onchain vote.")

def rec(seen=None):
    seen=seen or (NOW-dt.timedelta(hours=1)).strftime("%Y%m%dT%H%M%SZ")
    return {"title":"Uniswap governance vote on protocol fee policy",
      "url":SOURCE,"seendate":seen,"domain":"example.org"}

class Tests(unittest.TestCase):
    def test_substantive_direct_publisher_no_fabricated_publication(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows,cache,audit=m.collect(tmp,[ASSET],NOW,network=True,
                fetch_index=lambda q:([rec()],"OK"),
                fetch_article=lambda u:BODY,pause=lambda n:None)
            self.assertEqual(audit["queries_attempted"],1)
            self.assertEqual(audit["direct_publisher_articles_new"],1)
            self.assertEqual(len(rows),1)
            self.assertIsNone(rows[0]["published_utc"])
            self.assertEqual(rows[0]["index_seen_utc"],
                (NOW-dt.timedelta(hours=1)).replace(microsecond=0).isoformat().replace("+00:00","Z"))
            self.assertTrue(rows[0]["index_seen_is_not_publication_time"])
            self.assertEqual(rows[0]["candidate_cmc_ids"],[7083])
            p=pathlib.Path(tmp)/m.PATH;p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(json.dumps(cache),encoding="utf8")
            replay,_,report=m.collect(tmp,[ASSET],NOW+dt.timedelta(minutes=2),network=False,
                fetch_index=lambda _:(_ for _ in ()).throw(AssertionError("network")))
            self.assertEqual(len(replay),1)
            self.assertEqual(report["queries_attempted"],0)
    def test_google_opaque_link_not_promoted(self):
        bad=rec()
        bad["url"]="https://news.google.com/rss/articles/opaque"
        row,reason=m.candidate(ASSET,bad,NOW,lambda _:BODY,lambda *args:True)
        self.assertEqual(row,None)
        self.assertEqual(reason,"NO_PUBLIC_MATERIAL_PUBLISHER_URL")
    def test_future_index_date_and_wrong_publisher_title_rejected(self):
        row,reason=m.candidate(ASSET,rec((NOW+dt.timedelta(days=1)).strftime("%Y%m%dT%H%M%SZ")),NOW,
             lambda _:BODY,lambda *a:True)
        self.assertEqual(row,None)
        self.assertEqual(reason,"POST_CUTOFF_INDEX_ROW")
        wrong=rec();wrong["title"]="Dogecoin new governance activity"
        row,reason=m.candidate(ASSET,wrong,NOW,lambda _:BODY,lambda *a:True)
        self.assertEqual(reason,"ASSET_NOT_IN_TITLE")
    def test_http429_circuit_stops_after_one_query(self):
        other={"cmc_id":7278,"symbol":"AAVE","name":"Aave"}
        calls=[]
        def rate(q):
            calls.append(q);return [],"HTTP_429"
        with tempfile.TemporaryDirectory() as tmp:
            rows,_,audit=m.collect(tmp,[ASSET,other],NOW,network=True,
                 fetch_index=rate,pause=lambda n:None)
            self.assertEqual(len(calls),1)
            self.assertTrue(audit["rate_limit_circuit_open"])
            self.assertEqual(rows,[])
    def test_cmc_id_and_name_not_ticker_only(self):
        ambig={"cmc_id":35509,"symbol":"VVV","name":"Venice Token"}
        wrong=rec();wrong["title"]="VVV ticker new airdrop"
        r,_=m.candidate(ambig,wrong,NOW,lambda _:BODY,lambda *args:True)
        self.assertIsNone(r)

if __name__=="__main__":unittest.main()

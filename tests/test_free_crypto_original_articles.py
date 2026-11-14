"""Deterministic tests for free coin-index discovery -> original publisher depth."""
import datetime as dt
import json
import pathlib
import sys
import tempfile
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
import free_crypto_original_articles as mod

NOW=dt.datetime.now(dt.timezone.utc)
A={"cmc_id":7083,"name":"Uniswap","symbol":"UNI"}
B={"cmc_id":7278,"name":"Aave","symbol":"AAVE"}
TEXT=("Uniswap governance members published the specific details of a "
      "protocol-fee allocation proposal. The vote concerns the Uniswap "
      "onchain contract configuration, treasury policy, quorum and "
      "several pools on the Uniswap decentralized trading network. "
      "The publication also describes the alternative allocation options "
      "and the implementation dependencies. No executed token "
      "buyback or price direction has been independently established.")
URL="https://example.com/articles/uniswap-governance"

def item(**kw):
    return {"title":"Uniswap governance vote about fee allocation",
            "description":"Uniswap protocol governance decision and changes",
            "link":URL,"pubDate":(NOW-dt.timedelta(minutes=20)).isoformat(),
            "dateEstimated":False,"source":"TestPublisher",**kw}

class Cases(unittest.TestCase):
    def test_real_original_publisher_body_from_index_and_pit_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            results,history,audit=mod.collect(tmp,[A],[],NOW,
                network=True,max_coins=1,index_fetcher=lambda _:([item()],"OK"),
                article_fetcher=lambda _:TEXT,
                depth_checker=lambda t,b:len(b)>180,
                sleep=lambda _:None)
            self.assertEqual(audit["coins_with_new_original_article"],1)
            self.assertIn("7083",history["checks"])
            self.assertEqual(len(results),1)
            self.assertEqual(results[0]["candidate_cmc_ids"],[7083])
            self.assertTrue(results[0]["not_independent_claim_verification"])
            p=pathlib.Path(tmp)/mod.CACHE
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(json.dumps(history),encoding="utf8")
            replay,_,a=mod.collect(tmp,[A],[],NOW+dt.timedelta(minutes=3),
                network=False,index_fetcher=lambda _: (_ for _ in ()).throw(AssertionError("network")))
            self.assertEqual(len(replay),1)
            self.assertEqual(a["coins_index_queried"],0)
            cooldown,_,nextaudit=mod.collect(tmp,[A],[],NOW+dt.timedelta(minutes=4),
                network=True,index_fetcher=lambda _: (_ for _ in ()).throw(
                    AssertionError("Cooldown should skip duplicate provider requests")),
                sleep=lambda _:None)
            self.assertEqual(nextaudit["coins_index_queried"],0)
    def test_date_estimated_is_never_publication_time(self):
        r=dict(item());r["dateEstimated"]=True
        found,reason=mod.original_article(A,r,NOW,lambda _:TEXT,
            lambda t,b:len(b)>200,NOW)
        self.assertEqual(reason,None)
        self.assertIsNone(found["published_utc"])
        self.assertEqual(found["published_timestamp_origin"],"UNKNOWN")
    def test_wrong_asset_body_and_google_news_not_promoted(self):
        bad="Cardano governance voted to change Cardano staking rewards. "*7
        r,reason=mod.original_article(A,item(),NOW,lambda _:bad,
            lambda *a:True,NOW)
        self.assertIsNone(r)
        self.assertEqual(reason,"PUBLISHER_BODY_ASSET_IDENTITY_MISMATCH")
        x=dict(item());x["link"]="https://news.google.com/rss/articles/opaque"
        r,reason=mod.original_article(A,x,NOW,lambda _:TEXT,lambda *a:True,NOW)
        self.assertIsNone(r)
        self.assertEqual(reason,"INDEX_LINK_NOT_SUITABLE_ORIGINAL_ARTICLE")
    def test_no_future_index_date_and_no_price_predictions(self):
        r=dict(item());r["pubDate"]=(NOW+dt.timedelta(days=1)).isoformat()
        found,reason=mod.original_article(A,r,NOW,lambda _:TEXT,lambda *a:True,NOW)
        self.assertIsNone(found)
        self.assertEqual(reason,"INDEX_DATE_AFTER_CUTOFF")
        r=dict(item());r["title"]="Uniswap price prediction RSI technical analysis"
        found,reason=mod.original_article(A,r,NOW,lambda _:TEXT,lambda *a:True,NOW)
        self.assertIsNone(found)
    def test_ratelimit_stop_and_safe_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls=[]
            def blocked(u):
                calls.append(u)
                return [],"HTTP_429"
            rows,history,a=mod.collect(tmp,[A,B],[],NOW,network=True,
                index_fetcher=blocked,sleep=lambda _:None)
            self.assertEqual(len(calls),1)
            self.assertTrue(a["source_index_rate_limited"])
            self.assertEqual(rows,[])
    def test_ambiguous_tickers_require_full_project_name(self):
        a={"cmc_id":35509,"name":"Venice Token","symbol":"VVV"}
        b=dict(item());b["title"]="VVV trading volume surged"
        self.assertFalse(mod.verified_identity(b["title"],
             "Uniswap published a governance proposal.",a))
        a={"cmc_id":35697,"name":"Pi Network","symbol":"PI"}
        self.assertFalse(mod.verified_identity("PI coin announcement",
              "The mathematical constant pi was calculated in a new study.",a))

if __name__=="__main__":unittest.main()

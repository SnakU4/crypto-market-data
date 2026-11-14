"""Manual original-publication bridge: strict CMC identity, source and PIT."""
import datetime as dt
import json
import pathlib
import sys
import tempfile
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
import manual_primary_research as m
A={"cmc_id":1659,"symbol":"GNO","name":"Gnosis"}
NOW=dt.datetime.now(dt.timezone.utc)
BODY=("The governance source published a detailed proposal for using a capped "
      "treasury grant to compensate affected ecosystem users. The document "
      "sets out the requested GNO token amount, proposed eligibility rules, "
      "the claimant verification timetable, alternative funding concerns, "
      "the first-stage discussion process and explicitly unapproved status. "
      "No independent asset-price effect is established.")

def record(**kwargs):
    d={"cmc_id":1659,"symbol":"GNO","name":"Gnosis",
       "source_url":"https://forum.gnosis.io/t/gnosis-governance/123",
       "publisher_date_only":(NOW-dt.timedelta(days=2)).date().isoformat(),
       "title":"Gnosis GNO compensation proposal",
       "original_source_summary":BODY,
       "kind":"ORIGINAL_DAO_GOVERNANCE_FORUM",
       "facts_as_source_assertions":["Proposed 25000 GNO maximum budget",
                                     "Not passed or executed"],
       "claim_status":"DRAFT_NOT_APPROVED"}
    d.update(kwargs)
    return d

class Tests(unittest.TestCase):
    def seed(self,tmp,findings):
        p=pathlib.Path(tmp)/m.INPUT;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps({"findings":findings}),encoding="utf8")
    def test_publisher_correction_is_versioned_and_never_backdated(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.seed(tmp,[record()])
            _,state,_=m.collect(tmp,[A],NOW+dt.timedelta(minutes=2),live=True)
            old=state["events"][0]
            old["first_observed_utc"]=m.stamp(NOW-dt.timedelta(hours=2))
            p=pathlib.Path(tmp)/m.HISTORY
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(json.dumps(state),encoding="utf8")
            modified=record(publisher_date_only=(NOW-dt.timedelta(days=1)).date().isoformat(),
                original_source_summary=BODY+" The revised source verification corrects a previously misquoted publication date and clarifies which contracts were affected.")
            self.seed(tmp,[modified])
            current,versioned,audit=m.collect(tmp,[A],NOW+dt.timedelta(minutes=2),live=True)
            self.assertEqual(audit["source_review_corrections_new"],1)
            self.assertEqual(len(versioned["superseded_events"]),1)
            self.assertEqual(current[0]["publisher_calendar_date"],modified["publisher_date_only"])
            p.write_text(json.dumps(versioned),encoding="utf8")
            historical,_,_=m.collect(tmp,[A],NOW-dt.timedelta(hours=1),live=False)
            self.assertEqual(len(historical),1)
            self.assertEqual(historical[0]["publisher_calendar_date"],record()["publisher_date_only"])
            self.assertNotEqual(historical[0]["excerpt"],current[0]["excerpt"])

    def test_source_date_not_converted_to_fake_utc_midnight(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.seed(tmp,[record()])
            events,cache,audit=m.collect(tmp,[A],NOW+dt.timedelta(minutes=1),live=True)
            self.assertEqual(len(events),1)
            self.assertEqual(audit["coin_count_with_reviewed_original_publication"],1)
            e=events[0]
            self.assertIsNone(e["published_utc"])
            self.assertEqual(e["publisher_calendar_date"],record()["publisher_date_only"])
            self.assertEqual(e["claim_status"],
                "ORIGINAL_PUBLISHER_PUBLICATION_NOT_INDEPENDENT_FACT_CONFIRMATION")
            self.assertEqual(e["source_assertions_not_independently_verified"][0],
                "Proposed 25000 GNO maximum budget")
            path=pathlib.Path(tmp)/m.HISTORY;path.write_text(json.dumps(cache))
            earlier,_,_=m.collect(tmp,[A],NOW-dt.timedelta(days=1),live=False)
            self.assertEqual(earlier,[])
            replay,_,audit2=m.collect(tmp,[A],NOW+dt.timedelta(days=1),live=False)
            self.assertEqual(len(replay),1)
            self.assertEqual(audit2["original_publications_new"],0)
    def test_publisher_domain_and_asset_collision_quarantined(self):
        wrong=record(source_url="https://example.com/gnosis",
                     symbol="GENERIC")
        with tempfile.TemporaryDirectory() as tmp:
            self.seed(tmp,[wrong,record(source_url="https://fake.example.org/foo")])
            events,_,audit=m.collect(tmp,[A],NOW+dt.timedelta(minutes=1),live=True)
            self.assertEqual(events,[])
            self.assertEqual(len(audit["source_identity_rejections"]),2)
    def test_exact_pinned_render_pi_aero_and_secondary_operator(self):
        targets=[
            ({"cmc_id":5690,"symbol":"RENDER","name":"Render"},
             "https://github.com/RenderNetwork/RNPs/blob/main/RNP-024.md",None),
            ({"cmc_id":35697,"symbol":"PI","name":"Pi"},
             "https://minepi.com/blog/summit-schedule/",None),
            ({"cmc_id":29270,"symbol":"AERO","name":"Aero"},
             "https://help.wealthsimple.com/hc/en-ca/articles/51333835002907-Aero-AERO-Previously-Aerodrome-Finance-AERO",
             "https://support.valr.com/hc/en-us/articles/31265183991068-Migration-of-Aerodrome-Finance-AERO-on-VALR"),
            ({"cmc_id":2634,"symbol":"XDC","name":"XDC Network"},
             "https://xdc.org/articles/xdc-weekly-nov-1",None),
            ({"cmc_id":4705,"symbol":"PAXG","name":"PAX Gold"},
             "https://www.paxos.com/blog/paxg-launches-on-base-bringing-regulated-gold-to-borrowers-on-coinbase",None),
            ({"cmc_id":13502,"symbol":"WLD","name":"Worldcoin"},
             "https://world.org/blog/announcements/trusted-agent-delegation-cloudflare-world",None),
            ({"cmc_id":11092,"symbol":"BGB","name":"Bitget Token"},
             "https://www.bitget.com/de/support/articles/12560603849567",None),
        ]
        for a,source,second in targets:
            r=record(cmc_id=a["cmc_id"],symbol=a["symbol"],name=a["name"],
                source_url=source)
            if second:
                r["corroborating_source_url"]=second
                r["corroborated_exact_claim"]="Platform migration report"
            self.assertIsNone(m.validate_record(r,{a["cmc_id"]:a}))
            if a["cmc_id"]==5690:
                r["source_url"]="https://github.com/OTHER/RNPs/blob/main/RNP-024.md"
                self.assertEqual(m.validate_record(r,{a["cmc_id"]:a}),
                                 "UNRELATED_GITHUB_REPOSITORY_OR_PROPOSAL")
            if second:
                r["corroborating_source_url"]="https://scam.example/token"
                self.assertEqual(m.validate_record(r,{a["cmc_id"]:a}),
                                 "CORROBORATION_SOURCE_IDENTITY_NOT_PINNED")
    def test_future_calendar_date_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.seed(tmp,[record(publisher_date_only="2099-01-01")])
            events,_,audit=m.collect(tmp,[A],NOW+dt.timedelta(minutes=1),live=True)
            self.assertEqual(events,[])
            self.assertIn("SOURCE_CALENDAR_DATE_IN_FUTURE",
                audit["source_identity_rejections"].values())

if __name__=="__main__":unittest.main()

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
    def test_future_calendar_date_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.seed(tmp,[record(publisher_date_only="2099-01-01")])
            events,_,audit=m.collect(tmp,[A],NOW+dt.timedelta(minutes=1),live=True)
            self.assertEqual(events,[])
            self.assertIn("SOURCE_CALENDAR_DATE_IN_FUTURE",
                audit["source_identity_rejections"].values())

if __name__=="__main__":unittest.main()

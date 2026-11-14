"""Tests for substantive, strict, non-causal material-event source triage."""
import datetime as dt
import pathlib
import sys
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
import material_event_intelligence as triage

NOW=dt.datetime(2026,11,14,18,tzinfo=dt.timezone.utc)
A={"cmc_id":52,"name":"XRP","symbol":"XRP"}
B={"cmc_id":1839,"name":"BNB","symbol":"BNB"}

def event(title,body,asset=A,**extra):
    result={"id":"test_"+str(len(title)),"source_plane":"research",
            "title":title,"excerpt":body,"url":"https://example.com/research/123",
            "candidate_cmc_ids":[asset["cmc_id"]],
            "scope":"ASSET_CANDIDATE",
            "first_observed_utc":"2026-11-14T17:00:00Z",
            "published_utc":"2026-11-14T16:00:00Z",
            "source_id":"example"}
    result.update(extra)
    return result

BODY=("The XRP project published detailed issuer information about a scheduled "
      "unlock of 120 million XRP tokens on November 15, with an independent "
      "distribution plan, a treasury migration timetable, vesting recipient "
      "rules and operational instructions to network participants.")
class Cases(unittest.TestCase):
    def test_tokenomics_requires_strong_asset_identity_and_evidence_depth(self):
        e=event("XRP token unlock on November 15",BODY)
        found,status=triage.classify(e,A,NOW)
        self.assertEqual(status,"CANDIDATES")
        self.assertIn("TOKENOMICS",[x["category"] for x in found])
        r=next(x for x in found if x["category"]=="TOKENOMICS")
        self.assertEqual(r["publication_window"],"0_24H")
        self.assertFalse(r["token_price_mechanism_verified"])
        self.assertEqual(r["independent_corroboration"],"NOT_ESTABLISHED")
        bad=event("XRP token unlock on November 15","XRP unlock announcement.")
        self.assertEqual(triage.classify(bad,A,NOW)[0],[])
    def test_project_release_by_exact_curated_source_not_an_alpha_signal(self):
        e=event("v4.1.2",("BNB Chain node release notes describe updated validator "
          "state validation, codebase security hardening, runtime stability "
          "improvements and upgrade instructions with required operator checks. "
          "The release is designed for BSC mainnet operators and improves "
          "network operation reliability."),B,
          source_project_mapping="EXPLICIT_CURATED_PUBLISHER_TO_CMC_COIN")
        rows,_=triage.classify(e,B,NOW)
        self.assertEqual(rows,[])  # no actual exploit or economic action
    def test_refuted_security_claim_and_prediction_do_not_become_events(self):
        e=event("XRP no breach",("XRP developers confirmed there was no breach "
            "and published technical documentation about preventative "
            "operational controls, log review procedures and monitoring "
            "during the past month for validator operators across the network."))
        rows,reason=triage.classify(e,A,NOW)
        self.assertEqual(rows,[])
        self.assertEqual(reason,"EXPLICITLY_REFUTED_OR_NEGATED_NOT_POSITIVE_EVENT")
        e=event("XRP price prediction",("XRP has a short term price prediction "
            "based on RSI moving averages, market momentum, technical chart "
            "formations, historical forecasts and quantitative oscillators "
            "with no source referenced announcement, documented policy event "
            "or independently verified news."))
        self.assertEqual(triage.classify(e,A,NOW)[0],[])
    def test_actual_security_incident_claim_is_flagged_not_verified(self):
        e=event("XRP network wallet hack reported",("XRP ecosystem wallet "
             "provider reported a data breach and unauthorized access to "
             "customer accounts, outlining account suspension procedures, "
             "a mitigation timeline, preliminary findings and ongoing "
             "investigation into compromised wallet credentials."))
        rows,_=triage.classify(e,A,NOW)
        q=[r for r in rows if r["category"]=="SECURITY_INCIDENT"]
        self.assertEqual(len(q),1)
        self.assertEqual(q[0]["source_evidence_status"],"SOURCE_TEXT_CANDIDATE_NOT_FACT_CHECKED")
    def test_ticker_collision_and_google_redirect_blocked(self):
        c={"cmc_id":35491,"name":"MemeCore","symbol":"M"}
        e=event("M token unlock this week",BODY,c)
        self.assertEqual(triage.classify(e,c,NOW)[0],[])
        e=event("XRP wallet exploit",BODY, url="https://news.google.com/rss/articles/opaque")
        self.assertEqual(triage.classify(e,A,NOW)[0],[])
    def test_no_future_or_untimed_publication_relabel(self):
        future=event("XRP token unlock",BODY,published_utc="2026-11-15T17:00:00Z")
        self.assertEqual(triage.classify(future,A,NOW)[0],[])
        e=event("XRP token unlock",BODY,published_utc=None)
        found,_=triage.classify(e,A,NOW)
        self.assertTrue(found)
        self.assertEqual(found[0]["publication_window"],"PUBLICATION_TIME_UNKNOWN")
    def test_six_lane_audit_for_every_coin_never_invents_catalysts(self):
        q=triage.build([event("XRP token unlock",BODY)], [A,B],NOW)
        self.assertEqual(len(q["by_coin"]),2)
        self.assertEqual(q["coins_with_any_material_event_candidate"],1)
        self.assertEqual(q["coins_with_no_event_candidate"],[{"cmc_id":1839,"symbol":"BNB"}])
        self.assertEqual(len(q["candidate_categories"]),6)
        self.assertTrue(q["all_100_coins_checked"] is False)  # only 2 test coins
    def test_onchain_requires_quantified_claim_not_verified_transaction(self):
        e=event("XRP whale transferred tokens to exchange",("An XRP whale wallet transferred "
            "125 million XRP to exchange wallets via an onchain transaction, "
            "according to a public blockchain-tracking account. The report "
            "cites reported address activity and claims the transfer "
            "occurred at block 12345678. The receiving wallet and controlling "
            "entity have not been independently confirmed."))
        found,_=triage.classify(e,A,NOW)
        got=[r for r in found if r["category"]=="ONCHAIN_FLOW"]
        self.assertEqual(len(got),1)
        self.assertFalse(got[0]["onchain_transaction_verified"])
    def test_binance_security_incident_not_bitcoin_security_incident(self):
        btc={"cmc_id":1,"name":"Bitcoin","symbol":"BTC"}
        x=event("Binance $6 billion hack hurts Bitcoin sentiment",
           ("Bitcoin markets reacted to a Binance exchange security incident "
            "in which customer assets were reportedly drained from multiple "
            "exchange wallets. The company announced reimbursement plans, "
            "technical investigations, account protections and further "
            "exchange-side infrastructure checks."),btc)
        found,_=triage.classify(x,btc,NOW)
        self.assertFalse(any(q["category"]=="SECURITY_INCIDENT" for q in found))

    def test_ripple_lawsuit_does_not_become_stellar_regulatory_event(self):
        xlm={"cmc_id":512,"name":"Stellar","symbol":"XLM"}
        x=event("Stellar XLM price rises after Ripple XRP SEC settlement",
            ("Stellar Lumens market prices increased following an SEC court "
             "settlement involving Ripple Labs and XRP. Analysts discussed "
             "spillovers, risk appetite, crypto market sentiment and the "
             "wider outlook for regulatory enforcement across blockchain "
             "technologies. The settlement did not involve Stellar."),xlm)
        found,_=triage.classify(x,xlm,NOW)
        self.assertFalse(any(q["category"]=="REGULATORY_LEGAL" for q in found))

    def test_uniswap_governance_source_not_owned_by_avalanche_token(self):
        avax={"cmc_id":5805,"name":"Avalanche","symbol":"AVAX"}
        x=event("Governance proposal to update Avalanche bridge parameters",
           ("Uniswap governance members considered a proposal about crosschain "
            "bridge permissions involving Avalanche network addresses and "
            "deployment roles. The discussion concerned Uniswap's DAO "
            "access-control contract, not a vote by Avalanche tokenholders."),
           avax,source_project_mapping="EXPLICIT_CURATED_PUBLISHER_TO_CMC_COIN",
           project_mapped_cmc_id=7083)
        found,_=triage.classify(x,avax,NOW)
        self.assertFalse(any(q["category"]=="GOVERNANCE" for q in found))

    def test_onchain_percentage_without_transaction_proof_rejected(self):
        x=event("XRP whale wallet deposits 100 million tokens",
           ("XRP holders were reported to have sent one hundred million "
            "units to exchange deposit addresses. The story cites an onchain "
            "chart and argues that market liquidity and large-holder behavior "
            "changed in recent sessions without providing a transaction "
            "hash, a block height, the actual addresses or an explorer link."))
        found,_=triage.classify(x,A,NOW)
        self.assertFalse(any(q["category"]=="ONCHAIN_FLOW" for q in found))

    def test_exchange_listing_nft_context_not_token_listing(self):
        e=event("BNB NFT collection listing on Binance",("An NFT artwork collection "
            "was listed on a marketplace while BNB transactions continue "
            "to be available for payments. The project published details "
            "about creator royalties, nonfungible token metadata, artwork "
            "provenance, community distribution and holder benefits."),B)
        self.assertFalse(any(r["category"]=="EXCHANGE_LISTING"
               for r in triage.classify(e,B,NOW)[0]))

if __name__=="__main__":unittest.main()

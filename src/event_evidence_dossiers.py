#!/usr/bin/env python3
"""Source-grounded market-event evidence dossiers, never fabricated synthesis.

All fields come from the published candidate source excerpt, timestamp or
identity-pinned primary record. Topic-neighbor links are possible corroboration
leads, NOT independent confirmation. Each of 100 assets gets its own audit,
including missing data and follow-up research tasks.
"""
from __future__ import annotations
import collections
import datetime as dt
import hashlib
import re
import urllib.parse

MIN_SENTENCE=35
UNITS=re.compile(
    r"(?<!\w)(?:[$€£]\s*)?\d[\d,.]*(?:\s*(?:%|bps|billion|million|thousand|"
    r"trillion|bn|mm|m|k|BTC|ETH|USDT|USDC|tokens?|coins?|USD|EUR))(?=\W|$)",
    re.I)
CHAIN_IDS=re.compile(r"\b0x[a-f0-9]{40,64}\b|\b(?:block|height)\s*#?\d{6,}\b",re.I)
STOP={"a","an","and","the","of","with","from","for","after","about","will",
      "new","into","that","now","its","are","over","more","under","on","at",
      "to","in","by","as","token","crypto","network","proposal","launch",
      "this","what","how","why","2026"}
QUESTIONS={
    "TOKENOMICS":["Official vesting/supply document or on-chain issuance event",
                  "Affected token amount and circulating float denominator",
                  "Exact unlock/transaction time and beneficiary distribution",
                  "Whether scheduled release implies an actual exchange sale"],
    "GOVERNANCE":["Original proposal ID and voting window",
                  "Vote choice totals, quorum and recorded outcome",
                  "On-chain execution transaction if implementation is claimed",
                  "Mechanism connecting DAO action to this traded token"],
    "EXCHANGE_LISTING":["Exchange-authored original listing/delisting notice",
                        "Exact base/token identifier, network and tradable pairs",
                        "Publication time versus actual trading start/end",
                        "Separate spot from perpetual or NFT marketplace listing"],
    "REGULATORY_LEGAL":["Regulator docket/primary court order or filing",
                        "Named defendant, applicant and exact token issuer",
                        "Judgment versus allegation and date of effect",
                        "Direct token-specific legal consequence"],
    "SECURITY_INCIDENT":["Original protocol incident statement",
                         "Affected contract and transaction hashes",
                         "Funds affected, custody scope, chronology",
                         "Actual exploit versus preventive patch or unrelated breach"],
    "ONCHAIN_FLOW":["Verified transaction hashes / block numbers",
                    "Exact token contract and receiving addresses",
                    "Attribution source for wallet or exchange identification",
                    "Amount relative to traded float and liquidity"]
}
def canonical_title(title):
    return set(x for x in re.findall(r"[a-z][a-z0-9]{2,}",str(title or "").casefold())
               if x not in STOP)
def sent(text):
    return [re.sub(r"\s+"," ",z).strip() for z in
            re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])|\n+",str(text or ""))
            if len(z.strip())>=MIN_SENTENCE]
def domain(url):
    return (urllib.parse.urlsplit(str(url or "")).hostname or "").lower().removeprefix("www.")
def closeness(a,b):
    x,y=canonical_title(a),canonical_title(b)
    return len(x&y)/max(1,len(x|y)) if len(x)>=3 and len(y)>=3 else 0
def compact(event):
    title=str(event.get("title") or "")[:230]
    raw=str(event.get("source_excerpt") or "")
    excerpts=sent(raw)
    if not excerpts and len(raw)>=MIN_SENTENCE:excerpts=[raw[:650]]
    important=excerpts[:3]
    quantities=list(dict.fromkeys(UNITS.findall(title+" "+raw)))[:12]
    addresses=list(dict.fromkeys(CHAIN_IDS.findall(title+" "+raw)))[:6]
    return {"title":title,
       "evidence_sentences":important,
       "numbers_in_source_text_unverified":quantities,
       "onchain_identifiers_in_source_text_not_validated":addresses,
       "relevant_event_category":event["category"],
       "document_url":event["source_url"],
       "original_publisher_domain":event["source_domain"],
       "publication_utc":event.get("publication_utc"),
       "first_observed_utc":event.get("first_observed_utc"),
       "publication_window":event.get("publication_window"),
       "source_origin":event.get("source_origin"),
       "asset_identity_status":event.get("coin_mapping_status"),
       "source_event_id":event.get("source_event_id"),
       "offchain_proposal_existence_verifiable_from_publisher":event.get("source_origin")==
            "SNAPSHOT_DIRECT_OFFCHAIN_GOVERNANCE_RECORD_NOT_ONCHAIN_EXECUTION",
       "factual_claim_verified_by_independent_source":False,
       "token_price_effect_verified":False,
       "event_id":event.get("event_id")}
def build(ledger):
    """Full 100-asset candidate dossier plus uncovered source-based questions."""
    groups=collections.defaultdict(list)
    for card in ledger["by_coin"].values():
        cid=card["cmc_id"]
        for r in card["events"]:
            groups[(cid,r["category"])].append(r)
    output={};qa=collections.Counter()
    for cid,card in ledger["by_coin"].items():
        detailed=[]
        for event in card["events"]:
            x=compact(event)
            neighbors=[]
            for candidate in groups[(card["cmc_id"],event["category"])]:
                if candidate["source_url"]==event["source_url"]:continue
                if candidate["source_domain"]==event["source_domain"]:continue
                overlap=closeness(event["title"],candidate["title"])
                if overlap>=.45:
                    neighbors.append({"url":candidate["source_url"],
                        "source_domain":candidate["source_domain"],
                        "title_overlap":round(overlap,3),
                        "status":"INDEPENDENT_DOMAIN_SIMILAR_HEADLINE_NOT_INDEPENDENT_FACT_VERIFICATION"})
            x["possible_cross_source_followups"]=neighbors[:3]
            if x["publication_utc"]:qa["dated_candidate_count"]+=1
            if x["numbers_in_source_text_unverified"]:qa["numeric_details_in_candidate_count"]+=1
            if x["onchain_identifiers_in_source_text_not_validated"]:qa["chain_reference_candidate_count"]+=1
            if neighbors:qa["cross_domain_topic_candidates_count"]+=1
            if x["offchain_proposal_existence_verifiable_from_publisher"]:
                qa["direct_snapshot_proposal_count"]+=1
            detailed.append(x)
        output[cid]={
          "cmc_id":card["cmc_id"],"symbol":card["symbol"],"name":card["name"],
          "candidate_count":card["candidate_count"],
          "dossiers":detailed,
          "directly_documented_current_price_catalysts":0,
          "missing_source_research_by_category":{
              category:([] if category in card["categories"] else questions)
              for category,questions in QUESTIONS.items()},
          "review_status":"EVIDENCE_CANDIDATES_ONLY" if detailed else
               "NO_SUBSTANTIVE_MATERIAL_EVENT_CANDIDATE_DETECTED_NOT_PROOF_OF_NONE",
          "primary_event_claims_fact_checked":0
        }
    return {
      "schema_version":"cmc100-material-evidence-dossier-v1",
      "asof_utc":ledger["cutoff_utc"],
      "coins":output,
      "full_100_coin_dossiers":len(output)==100,
      "metrics":{
        **dict(qa),
        "coins_with_evidence_dossiers":sum(bool(v["dossiers"]) for v in output.values()),
        "coins_without_material_evidence_dossiers":sum(not v["dossiers"] for v in output.values()),
        "independently_verified_event_claims":0,
        "publisher_document_existence_is_not_claim_verification":True,
        "cross_domain_topic_overlap_is_not_independent_confirmation":True,
      },
      "policy":"Source-derived short excerpts and numbers only; no synthetic facts, trade signals or realized return attribution."
    }

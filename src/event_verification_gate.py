#!/usr/bin/env python3
"""Conservative CMC100 claim-verification gate; no internet/API/LLM calls.

Converts a 100-asset material-event candidate ledger into a prioritized,
PIT-aware research queue. Candidate source text NEVER verifies its own claim.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import datetime as dt
import hashlib
import json
import pathlib
from urllib.parse import urlsplit
from collections import Counter
from decimal import Decimal, InvalidOperation
try:
    from .semantic_research import validate_decision, candidate_fingerprint
except ImportError:
    from semantic_research import validate_decision, candidate_fingerprint

UTC = dt.timezone.utc
RULES = {
    "TOKENOMICS": ["Original issuer vesting/allocation document", "Exact UTC unlock, amount and beneficiary", "Executed transaction or circulating-supply evidence"],
    "GOVERNANCE": ["Original proposal ID, voting window and result", "Execution transaction if implementation is claimed", "Direct token economic linkage"],
    "EXCHANGE_LISTING": ["Exchange-authored announcement and exact instrument", "Publication time and actual trading activation", "Check trading pair, chain and token contract"],
    "REGULATORY_LEGAL": ["Original regulator filing or court docket", "Named party and direct CMC asset linkage", "Filing versus final legal outcome"],
    "SECURITY_INCIDENT": ["Issuer or protocol incident disclosure", "Affected contract, transaction and amount", "Confirm exploit rather than vulnerability report"],
    "ONCHAIN_FLOW": ["Explorer transaction hash and token contract", "Independent wallet/entity attribution", "Transaction time and liquidity context"],
}
PRIMARY_PLANES = {"snapshot_governance", "direct_project_feed", "direct_project_sitemap", "linked_project_repository", "manual_original_research"}

def parse_time(value):
    if not value:
        return None
    try:
        parsed = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return parsed.astimezone(UTC) if parsed.tzinfo else None
    except (ValueError, TypeError, OverflowError):
        return None

def valid_url(value):
    try:
        p = urlsplit(str(value or ""))
        return p.scheme == "https" and bool(p.hostname) and not p.username and not p.password
    except ValueError:
        return False

def assess(event, asset, cutoff):
    """One source is evidence of a claim, not corroboration of event occurrence."""
    cid = int(asset["cmc_id"])
    category = event.get("category") or "UNKNOWN"
    url = event.get("source_url")
    observed = parse_time(event.get("first_observed_utc"))
    published = parse_time(event.get("publication_utc"))
    identity = event.get("coin_mapping_status") or "UNKNOWN"
    reasons = []
    if int(event.get("cmc_id", -1)) != cid:
        reasons.append("CMC_ID_MISMATCH")
    if not valid_url(url):
        reasons.append("INVALID_SOURCE_URL")
    if not observed:
        reasons.append("UNKNOWN_FIRST_OBSERVED_UTC")
    elif observed > cutoff:
        reasons.append("FIRST_OBSERVED_AFTER_CUTOFF")
    if event.get("publication_utc") and not published:
        reasons.append("INVALID_PUBLICATION_UTC")
    if published and published > cutoff:
        reasons.append("PUBLISHED_AFTER_CUTOFF")
    if published and observed and published > observed + dt.timedelta(minutes=5):
        reasons.append("PUBLICATION_AFTER_OBSERVATION")
    if identity in {"UNCONFIRMED", "AMBIGUOUS_SYMBOL", "UNKNOWN"}:
        reasons.append("ASSET_IDENTITY_NOT_PINNED")
    if category not in RULES:
        reasons.append("UNKNOWN_EVENT_CATEGORY")
    primary = event.get("source_plane") in PRIMARY_PLANES
    if primary:
        reasons.append("ORIGINAL_RECORD_NOT_PROOF_OF_EXECUTION")
    else:
        reasons.append("SECONDARY_REPORT_REQUIRES_PRIMARY_SOURCE")
    # Avoid a false independent-source claim: the existing ledger has no
    # claim-level, independently checked secondary source with attributable text.
    reasons.append("INDEPENDENT_CLAIM_CORROBORATION_NOT_ESTABLISHED")
    excerpt = str(event.get("source_excerpt") or "")
    if len(excerpt.strip()) < 160:
        reasons.append("INSUFFICIENT_SOURCE_CONTEXT")
    if category in {"TOKENOMICS", "ONCHAIN_FLOW", "GOVERNANCE"}:
        reasons.append("EXECUTION_NOT_PROVEN_BY_ARTICLE")
    eligible = not any(x in reasons for x in (
        "CMC_ID_MISMATCH", "INVALID_SOURCE_URL", "UNKNOWN_FIRST_OBSERVED_UTC",
        "FIRST_OBSERVED_AFTER_CUTOFF", "INVALID_PUBLICATION_UTC",
        "PUBLISHED_AFTER_CUTOFF", "PUBLICATION_AFTER_OBSERVATION",
        "ASSET_IDENTITY_NOT_PINNED", "UNKNOWN_EVENT_CATEGORY"))
    score = (40 if primary else 10) + (20 if len(excerpt.strip()) >= 160 else 0)
    score += 15 if published else 0
    score += 15 if identity in {"PROJECT_SOURCE_ASSOCIATED", "FULL_PROJECT_NAME_TITLE"} else 0
    # This is review priority, NOT evidence quality, confidence or price effect.
    score += 10 if event.get("publication_window") == "0_24H" else 0
    key = str(event.get("event_id") or hashlib.sha256((str(cid) + str(url) + str(category)).encode()).hexdigest()[:22])
    return {
        "event_id": key, "cmc_id": cid, "category": category,
        "title": event.get("title"), "source_url": url,
        "publication_utc": event.get("publication_utc"),
        "first_observed_utc": event.get("first_observed_utc"),
        "source_plane": event.get("source_plane"),
        "source_identity": identity,
        "source_claim_type": "PROJECT_OR_PRIMARY_RECORD" if primary else "THIRD_PARTY_ASSERTION",
        "point_in_time_eligible": eligible,
        "review_priority": min(score, 100),
        "verification_status": "NOT_INDEPENDENTLY_VERIFIED",
        "event_execution_verified": False,
        "token_price_effect_verified": False,
        "blockers": reasons,
        "source_work": RULES.get(category, ["Locate original named claim and issuer"]),
        "secondary_source_requirement": "Independent publisher with a source-backed statement about the SAME precise claim; different domains alone are insufficient",
    }

# This is an occurrence gate, NOT a price-catalyst certification.
VERIFIED = {"INDEPENDENTLY_REVIEWED_OCCURRENCE", "MATCHED_STORED_CHAIN_TRANSFER"}

def read_review_batches(base):
    seen=set()
    rows=[]
    for path in sorted((base/"manual_inputs/semantic_reviews").glob("*.json")):
        batch=json.loads(path.read_text(encoding="utf-8"))
        if batch.get("schema_version")!="cmc100-semantic-review-batch-v1":
            raise ValueError("Invalid review batch schema")
        ident=batch.get("batch_id")
        if not ident or ident in seen:
            raise ValueError("Missing or repeated review batch ID")
        seen.add(ident)
        rows.extend((ident, r) for r in batch.get("claim_reviews",[]))
    return rows

def select_reviews(candidates, reviews, verification_cutoff):
    """Only latest valid exact-snapshot decision; same-time conflict fails closed."""
    selected={}
    conflicts=set()
    rejected=Counter()
    for batch_id,r in reviews:
        event_id=r.get("event_id")
        if event_id not in candidates:
            rejected["CANDIDATE_NOT_IN_SNAPSHOT"]+=1
            continue
        reason=validate_decision(r,candidates[event_id],verification_cutoff)
        if reason:
            rejected[reason]+=1
            continue
        when=parse_time(r["reviewed_utc"])
        old=selected.get(event_id)
        if old is None or when>parse_time(old[1]["reviewed_utc"]):
            selected[event_id]=(batch_id,r)
            conflicts.discard(event_id)
        elif when==parse_time(old[1]["reviewed_utc"]) and r!=old[1]:
            conflicts.add(event_id)
    for event_id in conflicts:
        selected.pop(event_id,None)
        rejected["CONFLICTING_SAME_TIME_REVIEWS"]+=1
    return selected,dict(rejected)

def apply_review(card, event, selected):
    if not selected:
        return
    batch_id,r=selected
    card["review_evidence"]={
        "batch_id":batch_id,"candidate_fingerprint":candidate_fingerprint(event),
        "reviewed_utc":r["reviewed_utc"],"reviewer":r["reviewer"],
        "level":r["level"],"disposition":r["disposition"],
        "reason":r["reason"],"sources":r.get("sources",[]),
        "uncertainty":r.get("uncertainty"),
        "confirmed_claim":r.get("exact_confirmed_claim"),
        "independence_rationale":r.get("independence_rationale"),
        "economic_mechanism":r.get("economic_mechanism"),
        "asserts_execution":r.get("asserts_execution"),
    }
    if r["disposition"]!="CORROBORATED_OCCURRENCE" or not card["point_in_time_eligible"]:
        return
    # A separate, explicit scope adjudication is required. A narrower
    # corroboration cannot close an execution/amount/market-impact claim.
    scope=r.get("gate_scope")
    card["verification_status"]="REVIEWER_CORROBORATED_SCOPE_NOT_GATE_CERTIFIED"
    if (r.get("gate_matches_material_claim") is not True
            or not str(r.get("gate_scope_rationale") or "").strip()
            or scope not in {"PROPOSAL_OCCURRENCE","FILING_OCCURRENCE","ANNOUNCEMENT_OCCURRENCE","DECISION_OCCURRENCE"}
            or r.get("asserts_execution") is not False):
        return
    title=str(event.get("title") or "").casefold()
    scope_words={"PROPOSAL_OCCURRENCE":("proposal","draft","rfc","arfc","aip","mip","proposes"),
                 "FILING_OCCURRENCE":("filing","filed","application","registration"),
                 "ANNOUNCEMENT_OCCURRENCE":("announc","notice","schedules","scheduled"),
                 "DECISION_OCCURRENCE":("decision","approved","rejected","vote result","resolution")}
    if not any(x in title for x in scope_words[scope]):
        return
    if any(x in title for x in ("[executed]","completed burn","execution completed","transfer completed","burned","executed","trading activation","launch completed")):
        return
    card["verification_status"]="INDEPENDENTLY_REVIEWED_OCCURRENCE"
    card["confirmed_scope"]=scope
    card["confirmed_claim"]=r["exact_confirmed_claim"]
    card["scope_rationale"]=r["gate_scope_rationale"]
    card["verification_basis"]="VALIDATED_EXTERNAL_REVIEW_RECORD_NOT_MACHINE_FACT_CHECK"
    card["blockers"]=[b for b in card["blockers"] if b!="INDEPENDENT_CLAIM_CORROBORATION_NOT_ESTABLISHED"]

# Pin exact asset, contract, transaction, candidate URL, amount and source
# identity from the previous source review and public RPC artifact. Never
# match by ticker alone. A later receipt cannot verify an earlier snapshot.
TRON_TRANSFER="ddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
TRON_PINS={
    16086: {
        "symbol":"BTT","event_id":"MC:05fb2ada35296f282958af",
        "candidate_sha256":"7ec7b351a09dd1ffbbf506e789d8d26703215747b2c1f27a1cf2a3ba925e0e47",
        "url":"https://www.bittorrent.com/btt/btt-docs/BitTorrent_%28BTT%29_White_Paper_2026_Oct_EN.pdf#page=26",
        "hash":"4d9596617780e329bbd4e644ee0dffd780ec4cf3749f324d03eb98157eb04ae5",
        "contract":"032017411f4663b317fe77c257d28d5cd1b26e3d","amount":"21621611510729.6"},
    5488: {
        "symbol":"JST","event_id":"MC:7e7f809fa5c24cd7c2b622",
        "candidate_sha256":"12017bbeaefda4c87d68d49becfa6c233b7cf23d30fc7ffa619cd91263e98d28",
        "url":"https://support.justlend.org/hc/en-us/articles/63334976912025-Announcement-on-Completion-of-the-5th-JST-Buyback-and-Burn",
        "hash":"0cb7d79bd0511ed98b061edb586bf36a868cb510158071ca6fbe3dc56ff86f93",
        "contract":"18fd0626daf3af02389aef3ed87db9c33f638ffa","amount":"170723144"},
}
def hex64(value):
    return isinstance(value,str) and len(value)==64 and all(ch in "0123456789abcdef" for ch in value)

def load_chain_observations(base):
    path=base/"manual_inputs/20261208_chain_gap_evidence.json"
    if not path.exists():
        return ()
    evidence=json.loads(path.read_text(encoding="utf-8"))
    if (evidence.get("schema_version")!="cmc100-chain-gap-evidence-v1"
        or evidence.get("workflow_run")!=48047576834
        or evidence.get("artifact_id")!=16161441675
        or evidence.get("artifact_zip_sha256")!="023ee0de1a59d6597f24f20b606e50dcda063d37520ee6f39fc0ed3968ca3398"):
        raise ValueError("Unrecognized chain evidence provenance")
    raw_path=base/"manual_inputs/20261208_chain_gap_raw.json.gz.b64"
    if not raw_path.exists():
        return ()  # extract alone is insufficient to promote a claim
    raw=gzip.decompress(base64.b64decode(raw_path.read_text(encoding="utf-8").strip(),validate=True))
    expected="7ac26c781ebb99717c6004efec8e3be406adbd9cdba3c12d6b6462d15ac3fa22"
    if hashlib.sha256(raw).hexdigest()!=expected or evidence.get("artifact_chain_file_sha256")!=expected:
        raise ValueError("Stored raw RPC artifact SHA mismatch")
    original=json.loads(raw)
    verified=[]
    for r in evidence.get("tron",[]):
        matches=[x for x in original.get("tron",[]) if x.get("hash")==r.get("hash")]
        if len(matches)!=1:
            continue
        x=matches[0]
        response=x.get("response") or {}
        log={"address":r.get("contract"),"topics":r.get("topics"),"data":r.get("data")}
        if (x.get("exact_match") is True
                and x.get("symbol")==r.get("symbol")
                and x.get("url")==r.get("endpoint")
                and x.get("observed_utc")==r.get("observed_utc")
                and x.get("response_sha256")==r.get("response_sha256")
                and response.get("id")==r.get("hash")
                and response.get("blockNumber")==r.get("blockNumber")
                and response.get("blockTimeStamp")==r.get("blockTimeStamp")
                and response.get("receipt",{}).get("result")==r.get("receipt_result")
                and log in response.get("log",[]) and log in x.get("matching_logs",[])):
            verified.append({**r,"raw_artifact_member_sha256":expected})
    return tuple(verified)

def transfer_matches(event, r, cutoff):
    pin=TRON_PINS.get(event.get("cmc_id"))
    if not pin or event.get("event_id")!=pin["event_id"] or event.get("source_url")!=pin["url"]:
        return False
    if candidate_fingerprint(event)!=pin["candidate_sha256"]:
        return False
    if event.get("category")!="TOKENOMICS" or event.get("symbol")!=pin["symbol"]:
        return False
    if not all(r.get(k)==pin[k] for k in ("symbol","hash","contract","amount")):
        return False
    if r.get("raw_artifact_member_sha256")!="7ac26c781ebb99717c6004efec8e3be406adbd9cdba3c12d6b6462d15ac3fa22":
        return False
    if r.get("hash") not in str(event.get("source_excerpt") or ""):
        return False
    observed=parse_time(r.get("observed_utc"))
    try:
        block_time=dt.datetime.fromtimestamp(r["blockTimeStamp"]/1000, tz=UTC)
        if not observed or not block_time<=observed<=cutoff:
            return False
        if r.get("receipt_result")!="SUCCESS" or r.get("decimals")!=18 or int(r["blockNumber"])<=0:
            return False
        if r.get("endpoint")!="https://api.trongrid.io/wallet/gettransactioninfobyid" or not hex64(r.get("response_sha256")):
            return False
        topics=r.get("topics",[])
        if len(topics)!=3 or topics[0]!=TRON_TRANSFER or topics[1]!=r.get("sender") or topics[2]!="0"*64:
            return False
        if not all(hex64(t) for t in topics) or not hex64(r.get("data")):
            return False
        return Decimal(int(r["data"],16))==Decimal(pin["amount"])*10**18
    except (ValueError,TypeError,KeyError,OverflowError,InvalidOperation):
        return False

def apply_chain_observations(card,event,observations,cutoff):
    matches=[r for r in observations if transfer_matches(event,r,cutoff)]
    if not matches or any(r!=matches[0] for r in matches[1:]):
        return
    # This proves the matching transfer log in the retained RPC extract,
    # not token supply reduction, funding, burn ordinal or price impact.
    r=matches[0]
    card["chain_observations"]=[r]
    card["verification_status"]="MATCHED_STORED_CHAIN_TRANSFER"
    card["confirmed_scope"]="EXACT_TRANSFER_TO_ZERO_ADDRESS"
    card["confirmed_claim"]="Matching successful contract Transfer log: "+r["amount"]+" "+r["symbol"]+" to zero address."
    card["verification_basis"]="REVALIDATED_STORED_PUBLIC_RPC_EXTRACT"
    card["event_execution_verified"]=True
    card["execution_scope"]="Transfer log only; buyback funding, burn ordinal, total supply and downstream effects unverified"
    card["blockers"]=[b for b in card["blockers"] if b not in {"INDEPENDENT_CLAIM_CORROBORATION_NOT_ESTABLISHED","EXECUTION_NOT_PROVEN_BY_ARTICLE","SECONDARY_REPORT_REQUIRES_PRIMARY_SOURCE"}]

def build(ledger, cutoff, reviews=(), verification_cutoff=None, chain_observations=()):
    if not isinstance(ledger.get("by_coin"), dict):
        raise ValueError("Missing by_coin ledger")
    assets = ledger["by_coin"]
    if len(assets) != 100:
        raise ValueError("Expected exactly 100 CMC coin cards")
    verification_cutoff=verification_cutoff or cutoff
    if verification_cutoff<cutoff:
        raise ValueError("Verification cutoff precedes source cutoff")
    candidates={}
    for asset in assets.values():
        for e in asset.get("events",[]):
            ident=e.get("event_id")
            if ident:
                if ident in candidates: raise ValueError("Duplicate candidate ID")
                candidates[ident]=e
    selected,rejected=select_reviews(candidates,reviews,verification_cutoff)
    rows = []
    coverage = []
    checked_ids = set()
    for key, asset in assets.items():
        cid = int(asset["cmc_id"])
        if str(cid) != str(key) or cid in checked_ids:
            raise ValueError("Unstable or duplicated CMC ID")
        checked_ids.add(cid)
        events = asset.get("events", [])
        if not isinstance(events, list):
            raise ValueError("Invalid coin events")
        cards = [assess(e, asset, cutoff) for e in events]
        for e,card in zip(events,cards):
            apply_review(card,e,selected.get(e.get("event_id")))
            if card["point_in_time_eligible"]:
                apply_chain_observations(card,e,chain_observations,verification_cutoff)
        verified=sum(x["verification_status"] in VERIFIED for x in cards)
        rows.extend(cards)
        coverage.append({
            "cmc_id": cid, "name": asset.get("name"), "symbol": asset.get("symbol"),
            "candidates_screened": len(cards),
            "pit_eligible_candidates": sum(x["point_in_time_eligible"] for x in cards),
            "independently_verified_events": verified,
            "current_event_confirmed": False,
            "research_status": ("SCOPED_CONFIRMED_OCCURRENCES_REVIEW_INCOMPLETE" if verified else "UNVERIFIED_CANDIDATES_REQUIRE_MANUAL_RESEARCH") if cards else "NO_CANDIDATE_IN_THIS_LEDGER_NOT_PROOF_OF_NO_EVENT",
            "research_completed": False,
        })
    rows.sort(key=lambda r: (-r["review_priority"], r["cmc_id"], r["event_id"]))
    coverage.sort(key=lambda r: r["cmc_id"])
    return {
        "schema_version": "cmc100-claim-verification-gate-v1",
        "asof_utc": cutoff.isoformat().replace("+00:00", "Z"),
        "verification_cutoff_utc": verification_cutoff.isoformat().replace("+00:00", "Z"),
        "review_import_rejections": rejected,
        "verification_semantics":"Exact occurrence only; reviewer attestations and validated stored receipt extracts distinguished. Not proof of market impact or complete research.",
        "no_network_or_paid_api_calls": True,
        "forecast_unchanged": True,
        "independent_verification_requires_external_claim_review": True,
        "counts": {
            "coins_screened": len(coverage), "candidate_claims": len(rows),
            "pit_eligible_candidates": sum(x["point_in_time_eligible"] for x in rows),
            "independently_verified_event_occurrences": sum(x["verification_status"] in VERIFIED for x in rows),
            "coins_with_independently_verified_events": sum(x["independently_verified_events"]>0 for x in coverage),
            "coins_with_no_candidate_in_input": sum(x["candidates_screened"] == 0 for x in coverage),
            "candidates_with_excerpt_ge_160_chars_not_quality_verified": sum("INSUFFICIENT_SOURCE_CONTEXT" not in x["blockers"] for x in rows),
            "claim_level_secondary_sources_independently_checked": sum(x.get("review_evidence",{}).get("level")=="INDEPENDENT_REVIEW" for x in rows),
            "scoped_chain_observation_rows": sum(bool(x.get("chain_observations")) for x in rows),
        },
        "acceptance": {
            "target_verified_material_claims_fraction": 0.9,
            "target_substantive_source_fraction": 0.7,
            "research_9_out_of_10_certified": False,
            "reason": "Only exact independently reviewed occurrences or matching stored receipt extracts may close a candidate. Original thresholds unchanged; no automatic 9/10 or price inference.",
        },
        "coverage": coverage, "priority_queue": rows,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parents[1]))
    ap.add_argument("--verification-cutoff", help="Explicit later review cutoff for a frozen-snapshot audit; production defaults to source cutoff")
    ap.add_argument("--out", type=pathlib.Path, help="Separate report path for retrospective audits")
    args = ap.parse_args()
    root = pathlib.Path(args.root)
    base = root / "docs/intelligence"
    ledger = json.loads((base / "material_event_candidates.json").read_text(encoding="utf-8"))
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
    cutoff = parse_time(manifest.get("cutoff_utc"))
    if not cutoff:
        raise ValueError("Invalid or missing manifest PIT cutoff")
    review_cutoff=parse_time(args.verification_cutoff) if args.verification_cutoff else cutoff
    if not review_cutoff:
        ap.error("Invalid verification cutoff")
    if review_cutoff!=cutoff and (not args.out or args.out.resolve()==(base / "event_verification_gate.json").resolve()):
        ap.error("A later verification cutoff requires a separate --out path")
    report = build(ledger, cutoff,read_review_batches(base),review_cutoff,load_chain_observations(base))
    target = args.out or base / "event_verification_gate.json"
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report["counts"], sort_keys=True))
    print("Claim verification gate: scoped external evidence evaluated without price inference.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Snapshot-bound semantic research workbench, separate from raw capture.

The automated collector supplies immutable inputs; a reviewer records actual
source reads and claim-specific decisions. Planning, excerpt screening, body
review, corroboration and verified execution are distinct. No network, LLM
API, score inflation or automatic price conclusions in this module.
"""
from __future__ import annotations
import argparse
import collections
import datetime as dt
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

UTC=dt.timezone.utc
ROOT=Path(__file__).resolve().parents[1]
FAMILIES={
    "TOKENOMICS":"issuer tokenomics vesting unlock supply burn treasury contract",
    "GOVERNANCE":"official governance proposal vote execution transaction",
    "EXCHANGE_LISTING":"exchange official listing delisting suspension notice",
    "SECURITY_INCIDENT":"project incident disclosure exploit recovery postmortem",
    "REGULATORY_LEGAL":"regulator official filing court decision legal announcement",
    "ONCHAIN_FLOW":"block explorer contract transaction balance supply flows",
}
DISPOSITIONS={
    "PROPOSAL_ONLY","HISTORICAL_OR_BACKGROUND","SOURCE_ASSERTS_EXECUTION",
    "PERSONAL_INCIDENT_CLAIM","NO_TOKEN_SPECIFIC_EVENT","DUPLICATE_CATEGORY",
    "REJECTED_PROPOSAL","SOURCE_ASSERTION_UNRESOLVED","CORROBORATED_OCCURRENCE",
}
LEVELS={"EXCERPT_SCREEN","ORIGINAL_BODY_REVIEW","INDEPENDENT_REVIEW"}


def iso(t):
    return t.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00","Z")


def parse(value):
    try:
        x=dt.datetime.fromisoformat(str(value).replace("Z","+00:00"))
        return x.astimezone(UTC) if x.tzinfo else None
    except (ValueError,TypeError,OverflowError):
        return None


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")


def candidate_fingerprint(row):
    # Bind any judgment to the precise candidate, not merely a ticker or URL.
    return digest({k:row.get(k) for k in ("event_id","cmc_id","category","title","source_url",
        "source_excerpt","publication_utc","first_observed_utc")})


def public_url(s):
    try:
        u=urlsplit(s)
        return u.scheme=="https" and bool(u.hostname) and not u.username and not u.password
    except (ValueError,TypeError):
        return False


def source_read_ok(source,reviewed):
    observed=parse(source.get("observed_utc"))
    return (source.get("access_status")=="BODY_READ" and public_url(source.get("url"))
            and observed is not None and observed<=reviewed
            and bool(str(source.get("publisher") or "").strip())
            and bool(str(source.get("exact_claim_evidence") or "").strip())
            and len(str(source.get("document_sha256") or ""))==64
            and all(ch in "0123456789abcdef" for ch in str(source.get("document_sha256") or "")))


def validate_decision(review,candidate,cutoff):
    """Validate provenance/consistency, not the truth of a reviewer assertion."""
    reviewed=parse(review.get("reviewed_utc"))
    observed=parse(candidate.get("first_observed_utc"))
    if not reviewed or not observed or reviewed<observed or reviewed>cutoff:
        return "PIT_REVIEW_NOT_ELIGIBLE"
    if (digest(review.get("candidate_snapshot"))!=candidate_fingerprint(candidate)
            or review.get("cmc_id")!=candidate.get("cmc_id")
            or review.get("event_id")!=candidate.get("event_id")):
        return "CANDIDATE_CHANGED"
    if review.get("level") not in LEVELS or review.get("disposition") not in DISPOSITIONS:
        return "UNKNOWN_REVIEW_CLASS"
    if not str(review.get("reason") or "").strip() or not str(review.get("reviewer") or "").strip():
        return "NO_REVIEW_RATIONALE"
    if review["level"]=="EXCERPT_SCREEN" and review["disposition"]=="CORROBORATED_OCCURRENCE":
        return "EXCERPT_IS_NOT_CORROBORATION"
    sources=review.get("sources") or []
    if review["level"]!="EXCERPT_SCREEN":
        if not any(s.get("role")=="PRIMARY" and source_read_ok(s,reviewed) for s in sources):
            return "PRIMARY_BODY_NOT_READ"
    if review["disposition"]=="CORROBORATED_OCCURRENCE":
        if review["level"]!="INDEPENDENT_REVIEW":
            return "INDEPENDENT_REVIEW_REQUIRED"
        primary=[s for s in sources if s.get("role")=="PRIMARY" and source_read_ok(s,reviewed)]
        secondary=[s for s in sources if s.get("role")=="INDEPENDENT" and source_read_ok(s,reviewed)]
        if not any(p["publisher"].casefold()!=q["publisher"].casefold()
                   and urlsplit(p["url"]).hostname!=urlsplit(q["url"]).hostname
                   and p["document_sha256"]!=q["document_sha256"] for p in primary for q in secondary):
            return "NO_DISTINCT_PRIMARY_AND_INDEPENDENT_BODY"
        if not all(str(review.get(k) or "").strip() for k in
                   ("exact_confirmed_claim","independence_rationale","economic_mechanism","uncertainty")):
            return "MISSING_EXACT_CLAIM_OR_LIMITS"
        if review.get("unresolved_contradiction") is not False:
            return "CONTRADICTION_NOT_RESOLVED"
        # Execution requires separately recorded primary execution evidence.
        if review.get("asserts_execution") and not str(review.get("execution_reference") or "").strip():
            return "EXECUTION_EVIDENCE_MISSING"
    return None


def build(root,cutoff=None):
    root=Path(root); base=root/"docs/intelligence"
    manifest=read(base/"manifest.json"); news=read(base/"news_event_coverage.json")
    ledger=read(base/"material_event_candidates.json"); audit=read(base/"coverage_audit.json")
    gate=read(base/"event_verification_gate.json")
    data_time=parse(manifest.get("cutoff_utc"))
    cutoff=cutoff or dt.datetime.now(UTC)
    if not data_time or cutoff<data_time:
        raise ValueError("review cutoff precedes source snapshot")
    market=read(root/"docs/latest.json")
    market_assets={str(a["cmc_id"]):a for a in market["assets"]}
    if len(market["assets"])!=100 or len(market_assets)!=100 or parse(market.get("snapshot_completed_utc"))!=parse(manifest["source_snapshots"]["market"]):
        raise ValueError("market snapshot does not match research inputs")
    assets=ledger["by_coin"]
    if len(assets)!=100 or set(assets)!=set(news["coins"]) or set(assets)!=set(market_assets):
        raise ValueError("100 exact CMC IDs required across source ledgers")
    if parse(ledger.get("cutoff_utc"))!=data_time or parse(gate.get("asof_utc"))!=data_time:
        raise ValueError("source snapshot mismatch")
    candidates={}
    for key,asset in assets.items():
        if int(key)!=asset["cmc_id"] or news["coins"][key]["cmc_id"]!=asset["cmc_id"]:
            raise ValueError("asset identity mismatch")
        if (asset.get("symbol"),asset.get("name"))!=(news["coins"][key].get("symbol"),news["coins"][key].get("name")):
            raise ValueError("name or ticker mismatch")
        if (asset.get("symbol"),asset.get("name"))!=(market_assets[key].get("symbol"),market_assets[key].get("name")):
            raise ValueError("market asset identity mismatch")
        for raw in asset.get("events",[]):
            if raw.get("cmc_id")!=asset["cmc_id"] or not raw.get("event_id") or raw["event_id"] in candidates:
                raise ValueError("duplicate or mismatched claim")
            candidates[raw["event_id"]]=raw
    if len(candidates)!=gate["counts"]["candidate_claims"]:
        raise ValueError("original candidate denominator changed")
    reviews={}; searches=collections.defaultdict(list); rejects=collections.Counter(); batch_ids=set()
    for path in sorted((base/"manual_inputs/semantic_reviews").glob("*.json")):
        batch=read(path)
        if batch.get("schema_version")!="cmc100-semantic-review-batch-v1":
            raise ValueError("unsupported review batch")
        if not batch.get("batch_id") or batch["batch_id"] in batch_ids:
            raise ValueError("duplicate batch")
        batch_ids.add(batch["batch_id"])
        for review in batch.get("claim_reviews",[]):
            candidate=candidates.get(review.get("event_id"))
            if not candidate:
                rejects["CANDIDATE_NOT_IN_SNAPSHOT"]+=1; continue
            why=validate_decision(review,candidate,cutoff)
            if why:
                rejects[why]+=1;continue
            previous=reviews.get(review["event_id"])
            if not previous or parse(previous["reviewed_utc"])<parse(review["reviewed_utc"]):
                reviews[review["event_id"]]=review
        for search in batch.get("asset_searches",[]):
            key=str(search.get("cmc_id"))
            asset=assets.get(key)
            observed=parse(search.get("observed_utc"))
            if not asset or (search.get("name"),search.get("symbol"))!=(asset.get("name"),asset.get("symbol")):
                rejects["SEARCH_IDENTITY_MISMATCH"]+=1; continue
            if not observed or observed<data_time or observed>cutoff:
                rejects["SEARCH_OUTSIDE_REVIEW_WINDOW"]+=1; continue
            if (search.get("family") not in FAMILIES or not str(search.get("query") or "").strip()
                or search.get("status") not in {"BODY_READ","INDEX_ONLY","ACCESS_LIMITED","NO_QUALIFYING_RESULT"}
                or not str(search.get("finding") or "").strip()):
                rejects["INCOMPLETE_SEARCH_RECORD"]+=1; continue
            if search["status"]=="BODY_READ" and (not public_url(search.get("url")) or
                    not str(search.get("uncertainty") or "").strip()):
                rejects["MISSING_BODY_PROVENANCE"]+=1; continue
            searches[key].append(search)
    groups=collections.Counter((e["cmc_id"],e["source_url"]) for e in candidates.values())
    result_rows=[]; tasks=[]
    for key,asset in assets.items():
        n=news["coins"][key]; cid=asset["cmc_id"]
        ids=[e["event_id"] for e in asset.get("events",[])]
        status="MISSING_SUBSTANTIVE_CONTEXT" if not n["substantive_mapped_source_items"] else (
            "NO_FRESH_7D_CONTEXT" if n["no_fresh_7d_evidence_observed"] else "RECENT_SOURCE_CONTEXT")
        actual=searches[key]
        families={x["family"] for x in actual}
        tasks.append({"cmc_id":cid,"name":asset["name"],"symbol":asset["symbol"],
            "automatic_source_context":status,"raw_candidate_ids":ids,
            "screened_candidates":sum(i in reviews for i in ids),
            "source_search_status":"ALL_SIX_FAMILIES_ATTEMPTED_NOT_COMPLETION_CERTIFICATION" if families==set(FAMILIES) else ("PARTIAL_SOURCE_SEARCH" if actual else "NOT_YET_INDEPENDENTLY_RESEARCHED"),
            "actual_searches":actual,"searched_families":sorted(families),
            "queries":[{"family":family,"query":f'"{asset["name"]}" "{asset["symbol"]}" {words}',
                        "status":"PLANNED_NOT_EXECUTED"} for family,words in FAMILIES.items()],
            "prior_substantive_source_items":n["substantive_mapped_source_items"],
            "prior_latest_published_utc":n.get("newest_published_utc"),
            "prior_source_leads":n.get("recent_items",[])})
        for i in ids:
            raw=candidates[i]; r=reviews.get(i)
            result_rows.append({"event_id":i,"cmc_id":cid,"category":raw["category"],
                "source_url":raw["source_url"],"title":raw.get("title"),
                "candidate_fingerprint":candidate_fingerprint(raw),
                "source_excerpt":raw.get("source_excerpt"),"original_candidate_preserved":True,
                "review":r,"review_status":r["level"] if r else "NOT_REVIEWED"})
    tasks.sort(key=lambda t:(t["automatic_source_context"]!="MISSING_SUBSTANTIVE_CONTEXT",
        t["automatic_source_context"]!="NO_FRESH_7D_CONTEXT",-len(t["raw_candidate_ids"]),t["cmc_id"]))
    result_rows.sort(key=lambda r:(r["cmc_id"],r["event_id"]))
    reviewed=list(reviews.values())
    counts={"universe":100,"raw_candidate_rows":len(candidates),"distinct_asset_source_pairs":len(groups),
        "multi_category_source_pairs":sum(v>1 for v in groups.values()),
        "candidate_rows_screened":len(reviewed),
        "candidate_rows_original_body_reviewed":sum(r["level"]!="EXCERPT_SCREEN" for r in reviewed),
        "candidate_rows_reviewer_corroborated":sum(r["disposition"]=="CORROBORATED_OCCURRENCE" for r in reviewed),
        "assets_with_any_documented_search":sum(bool(t["actual_searches"]) for t in tasks),
        "assets_with_original_or_operator_body_read":sum(any(s["status"]=="BODY_READ" for s in t["actual_searches"]) for t in tasks),
        "assets_with_all_six_families_attempted":sum(t["source_search_status"]=="ALL_SIX_FAMILIES_ATTEMPTED_NOT_COMPLETION_CERTIFICATION" for t in tasks),
        "planned_search_tasks":sum(len(t["queries"]) for t in tasks),
        "dispositions":dict(collections.Counter(r["disposition"] for r in reviewed))}
    return {"schema_version":"cmc100-semantic-workbench-v1",
        "source_cutoff_utc":iso(data_time),"review_cutoff_utc":iso(cutoff),
        "source_fingerprints":{"manifest":digest(manifest),"candidate_ledger":digest(ledger),
            "coverage_audit":digest(audit),"news_coverage":digest(news),"market_snapshot":digest(market)},
        "counts":counts,"rejected_reviews":dict(rejects),
        "original_metrics":{"verification_cutoff_utc":gate.get("verification_cutoff_utc",gate["asof_utc"]),
            "canonical_leads":audit["evidence_counts"]["canonical_research_leads"],
            "substantive_leads":audit["evidence_counts"]["substantive_source_excerpt_leads"],
            "substantive_share":audit["research_quality_gate"]["substantive_context_share"],
            "independently_verified_event_occurrences":gate["counts"]["independently_verified_event_occurrences"],
            "original_candidate_denominator":gate["counts"]["candidate_claims"],
            "original_target_verified_fraction":gate["acceptance"]["target_verified_material_claims_fraction"],
            "original_target_substantive_fraction":gate["acceptance"]["target_substantive_source_fraction"]},
        "original_weights":{"breadth":20,"source_quality":20,"depth":25,"freshness_pit":15,"novelty":10,"robustness":10},
        "research_quality_status":"PARTIAL_RESEARCH","research_9_out_of_10_certified":False,
        "limits":"A reviewer assessment is not automatic independent fact validation. Excerpt screening, planned searches and missing news do not prove external investigation or event absence. Occurrence gate imports only separately scoped exact candidate evidence at its own cutoff. Collector-only verification and price-effect claims remain distinct; forecasting unchanged.",
        "assets":tasks,"claims":result_rows}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--review-cutoff")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    cutoff=parse(a.review_cutoff) if a.review_cutoff else None
    if a.review_cutoff and not cutoff:
        p.error("invalid review cutoff")
    result=build(a.root,cutoff)
    write(a.out or a.root/"docs/intelligence/semantic_research_workbench.json",result)
    print(json.dumps({"counts":result["counts"],"original_metrics":result["original_metrics"],
                      "quality_status":result["research_quality_status"]},ensure_ascii=False))


if __name__=="__main__":
    main()

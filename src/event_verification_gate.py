#!/usr/bin/env python3
"""Conservative CMC100 claim-verification gate; no internet/API/LLM calls.

Converts a 100-asset material-event candidate ledger into a prioritized,
PIT-aware research queue. Candidate source text NEVER verifies its own claim.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import pathlib
from urllib.parse import urlsplit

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

def build(ledger, cutoff):
    if not isinstance(ledger.get("by_coin"), dict):
        raise ValueError("Missing by_coin ledger")
    assets = ledger["by_coin"]
    if len(assets) != 100:
        raise ValueError("Expected exactly 100 CMC coin cards")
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
        rows.extend(cards)
        coverage.append({
            "cmc_id": cid, "name": asset.get("name"), "symbol": asset.get("symbol"),
            "candidates_screened": len(cards),
            "pit_eligible_candidates": sum(x["point_in_time_eligible"] for x in cards),
            "independently_verified_events": 0,
            "current_event_confirmed": False,
            "research_status": "UNVERIFIED_CANDIDATES_REQUIRE_MANUAL_RESEARCH" if cards else "NO_CANDIDATE_IN_THIS_LEDGER_NOT_PROOF_OF_NO_EVENT",
            "research_completed": False,
        })
    rows.sort(key=lambda r: (-r["review_priority"], r["cmc_id"], r["event_id"]))
    coverage.sort(key=lambda r: r["cmc_id"])
    return {
        "schema_version": "cmc100-claim-verification-gate-v1",
        "asof_utc": cutoff.isoformat().replace("+00:00", "Z"),
        "no_network_or_paid_api_calls": True,
        "forecast_unchanged": True,
        "independent_verification_requires_external_claim_review": True,
        "counts": {
            "coins_screened": len(coverage), "candidate_claims": len(rows),
            "pit_eligible_candidates": sum(x["point_in_time_eligible"] for x in rows),
            "independently_verified_event_occurrences": 0,
            "coins_with_independently_verified_events": 0,
            "coins_with_no_candidate_in_input": sum(x["candidates_screened"] == 0 for x in coverage),
            "candidates_with_excerpt_ge_160_chars_not_quality_verified": sum("INSUFFICIENT_SOURCE_CONTEXT" not in x["blockers"] for x in rows),
            "claim_level_secondary_sources_independently_checked": 0,
        },
        "acceptance": {
            "target_verified_material_claims_fraction": 0.9,
            "target_substantive_source_fraction": 0.7,
            "research_9_out_of_10_certified": False,
            "reason": "Source candidates and original publications are not independent claim confirmation; no price inference.",
        },
        "coverage": coverage, "priority_queue": rows,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parents[1]))
    args = ap.parse_args()
    root = pathlib.Path(args.root)
    base = root / "docs/intelligence"
    ledger = json.loads((base / "material_event_candidates.json").read_text(encoding="utf-8"))
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
    cutoff = parse_time(manifest.get("cutoff_utc"))
    if not cutoff:
        raise ValueError("Invalid or missing manifest PIT cutoff")
    report = build(ledger, cutoff)
    target = base / "event_verification_gate.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report["counts"], sort_keys=True))
    print("Claim verification gate: research queue generated; no false independent-confirmation claims.")

if __name__ == "__main__":
    main()

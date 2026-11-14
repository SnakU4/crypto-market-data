#!/usr/bin/env python3
"""Read explicitly reviewed primary publications into the CMC100 event pipeline.

This is a MANUAL ChatGPT/browser verification bridge, not an LLM call in CI.
It checks only publisher/asset association and records what was *published*;
no independent assertion verification, event execution or token-price impact.
A day-only source date never becomes a made-up 00:00 UTC publication time.
First observed is set on the first live GitHub ingestion and persisted.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import json
import pathlib
import re
import urllib.parse

UTC=dt.timezone.utc
INPUT="docs/intelligence/manual_primary_publication_reviews.json"
HISTORY="docs/intelligence/primary_web_review_evidence.json"
DOMAINS={1659:{"forum.gnosis.io"},26997:{"layerzero.network"},
         21159:{"ondo.finance"},6538:{"news.curve.finance"},
         2011:{"tezos.com"},9481:{"investor.pendle.finance"},
         2694:{"blog.kraken.com"},5690:{"github.com"},
         35697:{"minepi.com"},29270:{"help.wealthsimple.com"},
         2634:{"xdc.org"},4705:{"www.paxos.com"},
         13502:{"world.org"},11092:{"www.bitget.com"}}

def stamp(t):
    return t.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00","Z")

def parsed(t):
    try:
        x=dt.datetime.fromisoformat(str(t or "").replace("Z","+00:00"))
        return x.astimezone(UTC) if x.tzinfo else None
    except (ValueError,TypeError,OverflowError):return None

def validate_record(row,assets):
    if not isinstance(row,dict):return "NOT_OBJECT"
    try:cid=int(row["cmc_id"])
    except (KeyError,ValueError,TypeError):return "UNKNOWN_CMC_ID"
    asset=assets.get(cid)
    if not asset or (row.get("symbol"),row.get("name"))!=(asset.get("symbol"),asset.get("name")):
        return "EXACT_CMC_ID_NAME_SYMBOL_MISMATCH"
    u=urllib.parse.urlsplit(str(row.get("source_url") or ""))
    if u.scheme!="https" or (u.hostname or "").lower() not in DOMAINS.get(cid,set()):
        return "NOT_PINNED_ORIGINAL_PUBLISHER"
    if cid==5690 and (u.path!="/RenderNetwork/RNPs/blob/main/RNP-024.md"):
        return "UNRELATED_GITHUB_REPOSITORY_OR_PROPOSAL"
    if cid==11092 and u.path!="/de/support/articles/12560603849567":
        return "UNRELATED_BGB_PLATFORM_NOTICE"
    second=row.get("corroborating_source_url")
    if second:
        s=urllib.parse.urlsplit(str(second))
        secondary_host={2694:"nexo.com",29270:"support.valr.com"}.get(cid)
        if (not secondary_host or s.scheme!="https" or
            s.hostname!=secondary_host or s.hostname==u.hostname
            or not row.get("corroborated_exact_claim")):
            return "CORROBORATION_SOURCE_IDENTITY_NOT_PINNED"
    date=row.get("publisher_date_only")
    if not isinstance(date,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",date):
        return "NO_EXPLICIT_SOURCE_CALENDAR_DATE"
    try:dt.date.fromisoformat(date)
    except ValueError:return "INVALID_SOURCE_CALENDAR_DATE"
    body=str(row.get("original_source_summary") or "")
    if len(body)<200 or len(body.split())<35:return "NOT_SUBSTANTIVE_DOCUMENT_REVIEW"
    if not isinstance(row.get("facts_as_source_assertions"),list) or not row["facts_as_source_assertions"]:
        return "NO_SOURCE_ATTRIBUTED_DETAILS"
    return None

def collect(root,assets,cutoff,live=False):
    root=pathlib.Path(root)
    try:input_doc=json.loads((root/INPUT).read_text(encoding="utf-8"))
    except (OSError,ValueError,TypeError):input_doc={}
    try:past=json.loads((root/HISTORY).read_text(encoding="utf-8"))
    except (OSError,ValueError,TypeError):past={}
    old=past.get("events") or []
    indexed={e["id"]:e for e in old if isinstance(e,dict) and e.get("id")}
    superseded=[e for e in past.get("superseded_events") or []
                if isinstance(e,dict) and e.get("id")]
    ids={int(a["cmc_id"]):a for a in assets}
    rejected={}
    new=0;corrected=0
    if live:
        now=dt.datetime.now(UTC)
        # The caller's initial cutoff is a few microseconds older than this
        # actual first observation. Admit the source on THIS live run; the
        # pipeline freezes its final PIT cutoff only after collection.
        cutoff=max(cutoff,now)
        for i,row in enumerate(input_doc.get("findings") or []):
            why=validate_record(row,ids)
            if why:
                rejected[str(i)]=why
                continue
            source_day=dt.date.fromisoformat(row["publisher_date_only"])
            # Date-only cannot establish publication before an intra-day
            # cutoff. Admit on live ingestion only if calendar date is <= now.
            if source_day>now.date():
                rejected[str(i)]="SOURCE_CALENDAR_DATE_IN_FUTURE"
                continue
            cid=int(row["cmc_id"])
            url=row["source_url"]
            key="MW:"+hashlib.sha256((str(cid)+":"+url).encode()).hexdigest()[:20]
            was=indexed.get(key)
            indexed[key]={
                "id":key,"title":str(row["title"])[:230],"url":url,
                "excerpt":row["original_source_summary"][:850],
                "source_plane":"manual_original_research",
                "source_id":"PUBLICATION_REVIEW_"+str(cid),
                "source_family":row.get("kind","PUBLISHER_DOCUMENT"),
                "context_origin":"ORIGINAL_SOURCE_MANUALLY_READ_PUBLIC_WEB",
                "scope":"ASSET_CANDIDATE","candidate_cmc_ids":[cid],
                "source_project_mapping":"EXPLICIT_CURATED_PUBLISHER_TO_CMC_COIN",
                "project_mapped_cmc_id":cid,
                "source_project_mapping_status":"PUBLISHER_ASSOCIATION_NOT_TOKEN_CAUSALITY",
                "identity_status":"MANUAL_PUBLICATION_SOURCE_EXACT_CMC_ASSET",
                "published_utc":None,
                "publisher_calendar_date":row["publisher_date_only"],
                "publication_time_status":"SOURCE_DAY_ONLY_NO_PRECISE_UTC_TIME",
                "first_observed_utc":stamp(now),
                "source_assertions_not_independently_verified":row["facts_as_source_assertions"],
                "second_independent_primary_source_url":row.get("corroborating_source_url"),
                "manually_corrobated_event_occurrence":bool(row.get("corroborating_source_url")),
                "corroborated_occurrence_claim":row.get("corroborated_exact_claim"),
                "primary_review_claim_status":row.get("claim_status"),
                "claim_status":"ORIGINAL_PUBLISHER_PUBLICATION_NOT_INDEPENDENT_FACT_CONFIRMATION",
                "priority":65,"themes":[],"provenance_ids":[key]
            }
            if was:
                compared=("title","excerpt","publisher_calendar_date",
                    "source_assertions_not_independently_verified",
                    "primary_review_claim_status","second_independent_primary_source_url",
                    "corroborated_occurrence_claim")
                if all(was.get(k)==indexed[key].get(k) for k in compared):
                    indexed[key]=was
                    continue
                prior={**was,"superseded_at_utc":stamp(now),
                    "superseded_reason":"MANUAL_SOURCE_REVIEW_CORRECTION_NOT_RETROACTIVE"}
                superseded.append(prior)
                indexed[key]["supersedes_earlier_observation"]=True
                corrected+=1
            else:
                new+=1
    retained=[]
    for e in superseded+list(indexed.values()):
        observed=parsed(e.get("first_observed_utc"))
        superseded_at=parsed(e.get("superseded_at_utc"))
        linked=e.get("candidate_cmc_ids") or []
        if (observed and observed<=cutoff
            and (not superseded_at or cutoff<superseded_at)
            and linked and linked[0] in ids
            and e.get("project_mapped_cmc_id")==linked[0]):
            retained.append(e)
    retained.sort(key=lambda e:e.get("first_observed_utc") or "")
    audit={
        "source_type":"REVIEWED_ORIGINAL_PUBLISHER_DOCUMENTS",
        "original_publications_new":new,
        "source_review_corrections_new":corrected,
        "earlier_source_versions_preserved":len(superseded),
        "source_review_revisions_never_backdated":True,
        "original_publications_available_at_cutoff":len(retained),
        "coin_count_with_reviewed_original_publication":len({e["candidate_cmc_ids"][0] for e in retained}),
        "date_only_never_promoted_to_timestamp":True,
        "source_text_not_independent_claim_verification":True,
        "source_identity_rejections":rejected,
        "manual_two_primary_publisher_event_confirmations":sum(
            bool(e.get("manually_corrobated_event_occurrence")) for e in retained),
        "event_occurrence_is_not_verified_token_price_effect":True,
        "CI_uses_no_LLM_or_paid_api":True
    }
    return retained,{"schema_version":"reviewed-original-publications-v1",
                     "events":list(indexed.values()),
                     "superseded_events":superseded[-250:],
                     "date_only_is_not_published_utc":True},audit

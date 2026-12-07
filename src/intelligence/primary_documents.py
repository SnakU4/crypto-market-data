"""Bounded acquisition of exact-identity, manually located original event pages.

Search results only locate documents. Require real body text and both pinned
anchors; preserve first observation, do not infer publication time or verify
event execution. No access workarounds, credentials or paid APIs.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import re
from .pit import UTC, iso, parse_time

if __package__ == "src.intelligence":
    from ..source_config.primary_documents import DOCUMENTS
    from ..discovery_quality import extract_article, has_additional_information, public_html_url
else:
    from source_config.primary_documents import DOCUMENTS
    from discovery_quality import extract_article, has_additional_information, public_html_url


def direct_body(url):
    return extract_article(url, body_only=True, max_chars=12000)


def acquire(assets, seen_urls, checks, cutoff, network=False, fetcher=None,
            documents=DOCUMENTS, budget=8, clock=None):
    """Return new leads and an explicit per-document success/rejection audit."""
    clock = clock or (lambda: dt.datetime.now(UTC))
    fetcher = fetcher or direct_body
    assets = {int(a["cmc_id"]): a for a in assets}
    checks = dict(checks or {})
    events, audit = [], []
    if not network:
        return events, checks, audit
    attempts = 0
    for cid, name, symbol, url, title, day, anchors, source_class in documents:
        asset = assets.get(cid)
        if not asset or (asset.get("name"), asset.get("symbol")) != (name, symbol):
            continue
        if url in seen_urls:
            continue
        previous = parse_time((checks.get(url) or {}).get("attempted_utc"))
        now = clock()
        if previous and dt.timedelta(0) <= now - previous < dt.timedelta(hours=24):
            continue
        if attempts >= budget:
            break
        if not public_html_url(url):
            continue
        if day and dt.date.fromisoformat(day) > now.date():
            continue
        attempts += 1
        try:
            body = fetcher(url)
        except (OSError, ValueError, TimeoutError, TypeError):
            body = None
        observed = clock()
        row = {"cmc_id": cid, "symbol": symbol, "url": url,
               "attempted_utc": iso(observed), "source_class": source_class}
        text = re.sub(r"\s+", " ", str(body or "")).strip()
        match = [re.search(re.escape(a), text, re.I) for a in anchors]
        if len(text) < 250:
            row["status"] = "NO_ACCESSIBLE_SUBSTANTIVE_BODY"
        elif not all(match):
            row["status"] = "PINNED_IDENTITY_OR_EVENT_ANCHOR_MISSING"
        else:
            # Excerpt around the event anchor, not the site's menu or headline.
            start = max(0, match[-1].start() - 180)
            excerpt = text[start:start + 850]
            if not has_additional_information(title, excerpt):
                row["status"] = "BODY_NOT_SUBSTANTIVE"
            else:
                key = "PD:" + hashlib.sha256((str(cid) + ":" + url).encode()).hexdigest()[:22]
                events.append({
                    "id": key, "source_plane": "direct_news_publisher",
                    "source_id": "PINNED_ORIGINAL_DOCUMENT_" + str(cid),
                    "source_family": "PINNED_EVENT_DOCUMENT_" + source_class,
                    "title": title, "url": url, "excerpt": excerpt,
                    "scope": "ASSET_CANDIDATE", "candidate_cmc_ids": [cid],
                    "published_utc": None, "first_observed_utc": iso(observed),
                    "source_calendar_date_hint_not_verified_timestamp": day,
                    "published_timestamp_origin": "UNKNOWN",
                    "context_origin": "DIRECT_PUBLISHER_HTML_EXTRACTED_ROBOTS_RESPECTED",
                    "claim_status": "ORIGINAL_ARTICLE_READ_NOT_INDEPENDENT_FACT_CHECK",
                    "identity_status": "PINNED_CMC_ID_NAME_SYMBOL_AND_BODY_ANCHORS",
                    "priority": 63, "themes": [], "provenance_ids": [key],
                    "not_independent_claim_verification": True,
                })
                row["status"] = "SUBSTANTIVE_ORIGINAL_BODY"
                seen_urls.add(url)
        checks[url] = {"attempted_utc": row["attempted_utc"], "status": row["status"]}
        audit.append(row)
    return events, checks, audit

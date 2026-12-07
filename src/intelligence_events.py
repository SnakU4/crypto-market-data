"""Normalize evidence leads and preserve provenance during deduplication."""
from __future__ import annotations
import hashlib, json, re, urllib.parse

if __package__:
    from .intelligence_pit import is_before, parse_time
else:
    from intelligence_pit import is_before, parse_time

def clip(x,n=330):
    return re.sub(r"\s+"," ",str(x or "")).strip()[:n]

def ref(kind,item):
    value=str(item.get("event_id") or item.get("observation_id") or item.get("id") or item.get("url") or "")
    return kind+":"+hashlib.sha256(value.encode()).hexdigest()[:18]

def priority(event):
    text=str(event.get("excerpt") or "")
    title=str(event.get("title") or event.get("headline") or "")
    origins=event.get("source_families") or [event.get("source_family","")]
    origin=" ".join(origins)
    return (50 if len(text)>len(title)+80 else 0)+(18 if "PRIMARY" in origin or "GITHUB" in origin else 0)+(12 if "SECURITY" in origin or "GOVERNANCE" in origin else 0)+(8 if event.get("published_utc") else 0)

def event_doc(kind,e,cutoff):
    """Structured events are leads, not independently verified facts."""
    if not is_before(e,cutoff):return None
    title=clip(e.get("title") or e.get("headline"),230)
    url=str(e.get("resolved_article_url") or e.get("url") or "")[:550]
    if not title and not url:return None
    # Original provenance is never confused with verified relevance.
    ids=e.get("query_scoped_ids") if kind=="expanded" else e.get("cmc_ids") if kind=="research" else []
    ids=[int(x) for x in (ids or []) if str(x).isdigit()]
    themes=e.get("theme_leads") or []
    if kind=="expanded":
        themes+= [str(z.get("lens")) for z in e.get("search_origins",[]) if z.get("family")=="CROSS_SECTOR" and z.get("lens")]
    scope="SECTOR" if themes else "ASSET_CANDIDATE" if ids else "GLOBAL_UNRESOLVED"
    return {"id":ref(kind,e),"source_plane":kind,"title":title,"url":url,
            "excerpt":clip(e.get("excerpt"),1000),
            "context_origin":e.get("context_origin") or "UNSPECIFIED","published_utc":e.get("published_utc"),
            "first_observed_utc":e.get("first_observed_utc") or e.get("observed_utc"),
            "scope":scope,"candidate_cmc_ids":sorted(set(ids)),
            "themes":sorted(set(map(str,themes))),"identity_status":"SEARCH_OR_TEXT_CANDIDATE_NOT_VERIFIED" if ids else "NO_ASSET_LINK_ASSERTED",
            "claim_status":"NOT_INDEPENDENTLY_VERIFIED",
            "source_family":e.get("source_family") or (e.get("source_families") or ["UNSPECIFIED"])[0],
            "source_id":e.get("source_id") or (e.get("source_ids") or [None])[0],
            "priority":priority(e)}

def load_manual_findings(root,cutoff,known_cmc_ids):
    """Optional, append-only human/ChatGPT-verified leads re-enter the next pack.

    Source verification *claims* are retained as user annotations, not
    accepted as independent machine validation. Historical PIT inclusion
    is governed by the FIRST time evidence became available to research.
    """
    path=root/"docs/intelligence/manual_inputs/findings.jsonl"
    if not path.exists():return [],{"rows":0,"eligible":0,"post_cutoff":0}
    rows=[];total=0;post=0;ids=set()
    valid_scopes={"GLOBAL","SECTOR","ASSET","MULTI_ASSET","UNRESOLVED"}
    with path.open(encoding="utf-8") as f:
        for n,line in enumerate(f,1):
            if not line.strip():continue
            total+=1
            if total>10000:raise ValueError("manual findings unbounded")
            item=json.loads(line)
            if not isinstance(item,dict):raise ValueError("manual nonobject line "+str(n))
            rid=str(item.get("id") or "")
            url=str(item.get("source_url") or "")
            title=clip(item.get("title"),230)
            excerpt=clip(item.get("source_excerpt"),650)
            scope=item.get("scope")
            first=parse_time(item.get("first_observed_utc"))
            published=parse_time(item.get("published_utc")) if item.get("published_utc") else None
            if not rid or not title or not url.startswith("https://") or scope not in valid_scopes or not first:
                raise ValueError("manual finding missing required provenance, line "+str(n))
            if rid in ids:raise ValueError("manual finding id duplicated: "+rid)
            ids.add(rid)
            if first>cutoff or (published and published>cutoff):
                post+=1;continue
            cmc_ids=[]
            for x in item.get("cmc_ids") or []:
                if not str(x).isdigit() or int(x) not in known_cmc_ids:
                    raise ValueError("manual unknown CMC ID in "+rid)
                cmc_ids.append(int(x))
            if scope in ("ASSET","MULTI_ASSET") and not cmc_ids:
                raise ValueError("manual ASSET scope missing CMC ID: "+rid)
            if scope=="MULTI_ASSET" and len(set(cmc_ids))<2:
                raise ValueError("MULTI_ASSET requires at least two CMC IDs: "+rid)
            rows.append({"id":"M:"+rid,"source_plane":"manual",
               "title":title,"url":url,"excerpt":excerpt,
               "published_utc":item.get("published_utc"),"first_observed_utc":item["first_observed_utc"],
               "scope":("ASSET_CANDIDATE" if scope in ("ASSET","MULTI_ASSET") else
                        "SECTOR" if scope=="SECTOR" else "GLOBAL_UNRESOLVED"),
               "manual_scope":scope,"candidate_cmc_ids":sorted(set(cmc_ids)),
               "themes":[clip(x,60) for x in (item.get("themes") or [])],
               "identity_status":"MANUAL_MAPPING_ASSERTED_NOT_AUTOMATICALLY_VERIFIED" if cmc_ids else "NO_ASSET_LINK_ASSERTED",
               "claim_status":"MANUAL_RESEARCH_SOURCE_ANNOTATION_RECHECK_REQUIRED",
               "source_family":"MANUAL_RESEARCH","source_id":str(item.get("reviewer") or "chatgpt_manual"),
               "priority":70,"provenance_ids":["M:"+rid],
               "source_note":clip(item.get("verification_note"),500)})
    return rows,{"rows":total,"eligible":len(rows),"post_cutoff":post}

def deduplicate(events):
    """Deduplicate syndicated URLs within each stream, retain multiple provenance IDs."""
    by_key={}
    for e in events:
        u=urllib.parse.urlsplit(e["url"])
        # Snapshot SPA routes put the unique proposal ID AFTER '#'.
        # Dropping fragments collapsed every Snapshot vote into one URL
        # and mixed unrelated CMC IDs. This is an explicit safe exception
        # to normal publisher URL canonicalization.
        if (u.hostname or "").lower() in ("snapshot.box","www.snapshot.box") and u.fragment.startswith("/s:"):
            key=(u.scheme,u.hostname,u.path.rstrip("/"),u.fragment)
        else:
            key=(u.scheme,u.hostname or "",u.path.rstrip("/")) if u.hostname and "news.google." not in (u.hostname or "") else ("title",re.sub(r"[^a-z0-9]+"," ",e["title"].lower()).strip())
        if not any(key):key=("id",e["id"])
        if key not in by_key:
            by_key[key]={**e,"provenance_ids":[e["id"]]}
        else:
            old=by_key[key];old["provenance_ids"].append(e["id"])
            old["candidate_cmc_ids"]=sorted(set(old["candidate_cmc_ids"]+e["candidate_cmc_ids"]))
            old["themes"]=sorted(set(old["themes"]+e["themes"]))
            if e["priority"]>old["priority"]:
                old.update({k:e[k] for k in ("excerpt","source_family","source_id","priority")})
    return list(by_key.values())


"""Bounded public follow-up search and deterministic research task planning."""
from __future__ import annotations
import collections, datetime as dt, hashlib, re
import urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

if __package__:
    from .intelligence_config import STOP, UA
    from .intelligence_events import clip, ref
    from .intelligence_pit import UTC, iso
else:
    from intelligence_config import STOP, UA
    from intelligence_events import clip, ref
    from intelligence_pit import UTC, iso

def keyword_pairs(events,planes=("adjacent","research")):
    """Source-derived discoveries only. No hardwired sector taxonomy or predicted alpha."""
    scores=collections.defaultdict(lambda:{"sources":set(),"examples":[],"theme":set()})
    for e in events:
        if e["source_plane"] not in planes:continue
        tokens=[w.lower() for w in re.findall(r"[A-Za-z][A-Za-z-]{3,22}",e["title"])
                if w.lower() not in STOP]
        tokens=tokens[:20]
        for i in range(len(tokens)-1):
            a,b=tokens[i:i+2]
            if a in STOP or b in STOP or len(a)<4 or len(b)<4:continue
            term=a+" "+b
            z=scores[term];z["sources"].add(str(e["source_id"] or e["source_plane"]))
            if len(z["examples"])<3:z["examples"].append(e["id"])
            z["theme"].update(e["themes"])
    return [{"term":k,"independent_source_count":len(v["sources"]),"examples":v["examples"],
             "themes":sorted(v["theme"])} for k,v in
            sorted(scores.items(),key=lambda x:(-len(x[1]["sources"]),-len(x[1]["examples"]),x[0]))
            if len(v["sources"])>=2][:30]

def research_tasks(coins,events,market,limit=22):
    """Deterministic multi-hop discovery: source-emergent themes, event clues, anomalies."""
    seen=set();tasks=[]
    def add(query,scope,reason,ids=()):
        q=clip(query,150)
        key=q.casefold()
        if key in seen:return
        if len(tasks)>=limit:return
        seen.add(key)
        tasks.append({"task_id":"T:"+hashlib.sha256(q.encode()).hexdigest()[:12],
                      "query":q,"scope":scope,"trigger":reason,"evidence_ids":list(ids)[:4],
                      "status":"PLANNED","results":0})
    # Search phrases actually *discovered* across distinct existing source streams.
    for phrase in keyword_pairs(events)[:9]:
        add('"'+phrase["term"]+'" crypto financial markets when:2d',
            "GLOBAL_OR_SECTOR","NEW_CROSS_SOURCE_TOPIC",phrase["examples"])
    # Follow up on unusually positioned official CMC100 assets. Never invent a catalyst.
    ranked=[]
    for a in market["assets"]:
        quote=a.get("cmc_quote") or {}
        v=quote.get("volume_change_24h_pct")
        ret=quote.get("ret_24h_pct")
        try:
            x=abs(float(v or 0))/35 + abs(float(ret or 0))/8
        except (TypeError,ValueError):continue
        if x>0:ranked.append((x,a))
    for _,a in sorted(ranked,key=lambda x:-x[0])[:7]:
        add('"'+str(a["name"]).replace('"',"")+'" crypto when:2d',
            "ASSET_RESEARCH","OBSERVED_MARKET_ANOMALY")
    # Follow up on important *unresolved* leads, independently of coin attribution.
    for e in sorted(events,key=lambda x:-x["priority"]):
        if len(tasks)>=limit:break
        if e["source_plane"] not in ("adjacent","research") or e["candidate_cmc_ids"]:continue
        if len(e["excerpt"])<90:continue
        tokens=[w for w in re.findall(r"[A-Za-z][A-Za-z-]{4,25}",e["title"]) if w.lower() not in STOP][:5]
        if len(tokens)<3:continue
        add('"'+ " ".join(tokens[:3])+'" crypto financial impact when:3d',
            "UNRESOLVED","SUBSTANTIVE_UNLINKED_LEAD",[e["id"]])
    return tasks

def second_hop_tasks(first_results,earlier_tasks,limit=8):
    """A second search direction is mined from returned stories, not hardcoded."""
    existing=" ".join(t["query"].lower() for t in earlier_tasks)
    tasks=[];known=set()
    for p in keyword_pairs(first_results,planes=("adaptive",)):
        term=p["term"]
        if term in existing or term in known or len(tasks)>=limit:continue
        # Multiple independent result URLs are still *leads*, not independent proof.
        known.add(term)
        query='"'+term+'" crypto blockchain when:2d'
        tasks.append({"task_id":"T:"+hashlib.sha256(query.encode()).hexdigest()[:12],
          "query":query,"scope":"GLOBAL_OR_SECTOR",
          "trigger":"SECOND_HOP_FROM_NEW_FINDINGS","evidence_ids":p["examples"],
          "status":"PLANNED","results":0})
    return tasks

def adaptive_fetch(tasks,cutoff,max_requests=22,opener=None):
    """Execute free follow-up searches, record failures; never fabricate results."""
    op=opener or urllib.request.urlopen
    found=[];audit=[]
    for t in tasks[:max_requests]:
        query=t["query"]
        u="https://news.google.com/rss/search?"+urllib.parse.urlencode(
            {"q":query,"hl":"en-US","gl":"US","ceid":"US:en"})
        try:
            req=urllib.request.Request(u,headers={"User-Agent":UA,"Accept":"application/rss+xml"})
            with op(req,timeout=7) as resp:
                payload=resp.read(350_001)
            if len(payload)>350000:raise ValueError("OVERSIZED_RSS")
            root=ET.fromstring(payload)
            count=0
            for item in root.findall(".//item")[:12]:
                title=clip(item.findtext("title"),220);url=clip(item.findtext("link"),520)
                pub=item.findtext("pubDate")
                published=None
                try:published=parsedate_to_datetime(pub).astimezone(UTC) if pub else None
                except (ValueError,TypeError):pass
                if published and published>cutoff:continue
                if not title or not url:continue
                found.append({"id":ref("followup",{"url":url}),"source_plane":"adaptive",
                        "title":title,"url":url,"excerpt":clip(item.findtext("description"),320),
                        "published_utc":iso(published) if published else None,
                        "first_observed_utc":iso(dt.datetime.now(UTC)),"scope":t["scope"],
                        "candidate_cmc_ids":[],"themes":[],"identity_status":"NOT_ASSESSED",
                        "claim_status":"SEARCH_RESULT_ONLY","source_family":"ADAPTIVE_SEARCH",
                        "source_id":t["task_id"],"priority":0,"origin_task_id":t["task_id"]})
                count+=1
            t["status"]="QUERIED";t["results"]=count
            audit.append({"task_id":t["task_id"],"status":"OK","results":count})
        except (ValueError,ET.ParseError,urllib.error.URLError,TimeoutError,OSError) as exc:
            t["status"]="FAILED";t["error"]=type(exc).__name__+": "+clip(exc,120)
            audit.append({"task_id":t["task_id"],"status":"FAILED","error":t["error"]})
    return found,audit


#!/usr/bin/env python3
"""Public, keyless Snapshot governance *proposal* capture for verified CMC projects.

A Snapshot proposal/vote is real original-source governance evidence.
Closed != passed, passed off-chain != executed on-chain. Never infer returns,
token value accrual, governance adoption or binding execution from existence.
"""
from __future__ import annotations
import collections
import datetime as dt
import hashlib
import json
import pathlib
import re
import urllib.error
import urllib.request

UTC=dt.timezone.utc
CACHE="docs/intelligence/snapshot_governance_events.json"
API="https://hub.snapshot.org/graphql"
# Project/CMC identities corroborated by official governance documents and
# public Snapshot space references. Runtime checks compare space.id and name.
SPACES={
  7083:("UNI","uniswapgovernance.eth","uniswap"),
  8000:("LDO","lido-snapshot.eth","lido"),
  11841:("ARB","arbitrumfoundation.eth","arbitrum"),
  7278:("AAVE","aavedao.eth","aave"),
  7186:("CAKE","cakevote.eth","pancake"),
  34104:("MORPHO","morpho.eth","morpho")
}
QUERY="""query($space:String!,$created:Int!) {
 proposals(first:8,skip:0,where:{space:$space,created_gte:$created},
           orderBy:"created",orderDirection:desc){
  id title body created start end state
  space {id name symbol}
 }
}"""

def utc(t):
    return t.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00","Z")

def parse(t):
    try:
        x=dt.datetime.fromisoformat(str(t).replace("Z","+00:00"))
        return x.astimezone(UTC) if x.tzinfo else None
    except (ValueError,TypeError,OverflowError):return None

def query(space,created,opener=None):
    """Public GraphQL query (no API keys), never user-provided endpoints."""
    payload=json.dumps({"query":QUERY,
        "variables":{"space":space,"created":int(created)}}).encode("utf-8")
    req=urllib.request.Request(API,data=payload,method="POST",
        headers={"User-Agent":"CMC100-Governance-Observatory/1.0",
                 "Content-Type":"application/json",
                 "Accept":"application/json"})
    openf=opener or urllib.request.urlopen
    try:
        with openf(req,timeout=10) as response:
            # urllib follows redirects. Do not accept a changed URL.
            if response.geturl()!=API:return [],"INVALID_REDIRECT"
            raw=response.read(800_001)
        if len(raw)>800_000:return [],"OVERSIZED_JSON"
        obj=json.loads(raw)
        if not isinstance(obj,dict) or obj.get("errors"):
            return [],"GRAPHQL_ERROR"
        value=(obj.get("data") or {}).get("proposals")
        if not isinstance(value,list):return [],"MISSING_PROPOSALS"
        return value[:8],"OK"
    except urllib.error.HTTPError as exc:
        return [],"HTTP_"+str(exc.code)
    except (OSError,ValueError,TimeoutError,TypeError):
        return [],"ACCESS_OR_PARSE_ERROR"

def transform(proposal,asset,record,cutoff,observed):
    if not isinstance(proposal,dict):return None,"NOT_OBJECT"
    symbol,space,namehint=record
    ident=proposal.get("space") or {}
    if not isinstance(ident,dict) or ident.get("id")!=space:
        return None,"SPACE_ID_MISMATCH"
    realname=str(ident.get("name") or "")
    if namehint not in realname.casefold():
        return None,"SPACE_PROJECT_NAME_MISMATCH"
    pid=str(proposal.get("id") or "")
    if not re.fullmatch(r"(?:0x[a-fA-F0-9]{64}|Qm[a-zA-Z0-9]{30,})",pid):
        return None,"PROPOSAL_ID_UNRECOGNIZED"
    created=proposal.get("created")
    if not isinstance(created,(int,float)) or created<=0:
        return None,"NO_KNOWN_PUBLICATION_DATE"
    published=dt.datetime.fromtimestamp(created,UTC)
    if published>cutoff or published<cutoff-dt.timedelta(days=120):
        return None,"TIME_WINDOW_REJECTED"
    title=re.sub(r"\s+"," ",str(proposal.get("title") or "")).strip()[:225]
    body=re.sub(r"\s+"," ",str(proposal.get("body") or "")).strip()
    if len(body)<150 or len(body.split())<22 or not title:
        return None,"NO_SUBSTANTIVE_PROPOSAL_BODY"
    if not isinstance(proposal.get("state"),str):
        return None,"UNKNOWN_PROPOSAL_STATE"
    state=proposal["state"].lower()
    if state not in ("active","closed","pending","queued"):
        return None,"UNEXPECTED_PROPOSAL_STATE"
    link="https://snapshot.box/#/s:"+space+"/proposal/"+pid
    cid=int(asset["cmc_id"])
    ident_hash=hashlib.sha256((str(cid)+":"+space+":"+pid).encode()).hexdigest()[:20]
    return {"id":"SN:"+ident_hash,
        "source_plane":"snapshot_governance","source_id":"SNAPSHOT_"+space,
        "scope":"ASSET_CANDIDATE","candidate_cmc_ids":[cid],
        "project_mapped_cmc_id":cid,
        "source_project_mapping":"EXPLICIT_CURATED_PUBLISHER_TO_CMC_COIN",
        "source_family":"SNAPSHOT_PUBLIC_GOVERNANCE_RECORD",
        "title":title,"url":link,"excerpt":body[:850],
        "published_utc":utc(published),"first_observed_utc":observed,
        "context_origin":"PUBLIC_GOVERNANCE_PROPOSAL_DIRECT_GRAPHQL",
        "identity_status":"PINNED_SNAPSHOT_SPACE_AND_PROJECT_NAME_MATCH",
        "claim_status":"OFFCHAIN_PROPOSAL_STATE_NOT_VERIFIED_ONCHAIN_EXECUTION",
        "snapshot_proposal_id":pid,"snapshot_space":space,
        "snapshot_state":state,
        "snapshot_start":proposal.get("start"),
        "snapshot_end":proposal.get("end"),
        "offchain_passage_is_not_onchain_execution":True,
        "token_effect_not_verified":True,
        "priority":75,"themes":[],
        "provenance_ids":["SN:"+ident_hash]},None

def collect(root,assets,cutoff,network=False,query_fn=None,max_spaces=5):
    root=pathlib.Path(root);file=root/CACHE
    try:previous=json.loads(file.read_text(encoding="utf-8"))
    except (OSError,ValueError,TypeError):previous={}
    assets_by_id={int(a["cmc_id"]):a for a in assets}
    cached=[]
    for e in previous.get("events") or []:
        if not isinstance(e,dict):continue
        cid=(e.get("candidate_cmc_ids") or [None])[0]
        observed=parse(e.get("first_observed_utc"))
        pub=parse(e.get("published_utc"))
        if cid in assets_by_id and observed and observed<=cutoff and pub and pub<=cutoff:
            cached.append(e)
    target=[(cid,assets_by_id[cid],record) for cid,record in SPACES.items()
            if cid in assets_by_id and assets_by_id[cid].get("symbol")==record[0]][:max_spaces]
    new=[];statuses=[];rejects=collections.Counter()
    if network:
        query_fn=query_fn or query
        since=int((cutoff-dt.timedelta(days=120)).timestamp())
        for cid,a,record in target:
            payload,state=query_fn(record[1],since)
            rows=[]
            if state=="OK":
                for p in payload:
                    row,err=transform(p,a,record,cutoff,utc(dt.datetime.now(UTC)))
                    if row:rows.append(row)
                    else:rejects[err]+=1
            statuses.append({"cmc_id":cid,"symbol":a["symbol"],
                  "space":record[1],"status":state,
                  "records_received":len(payload),"substantive_records":len(rows)})
            new.extend(rows[:8])
    d={e["id"]:e for e in cached+new}
    items=sorted(d.values(),key=lambda e:e.get("published_utc") or "",reverse=True)[:200]
    audit={"checked_spaced_coins":len(target) if network else 0,
           "proposals_substantive_new":len(new),
           "proposals_persisted":len(items),
           "coins_with_published_proposals":len({x["candidate_cmc_ids"][0] for x in items}),
           "spaces":statuses,
           "rejection_reasons":dict(rejects),
           "free_no_auth_graphql":True,
           "closed_is_not_approved":True,
           "offchain_proposal_is_not_onchain_execution":True}
    return items,{"schema_version":"cmc100-snapshot-proposal-source-v1",
                  "events":items,
                  "source":"https://hub.snapshot.org/graphql",
                  "no_trade_or_execution_claim":True},audit

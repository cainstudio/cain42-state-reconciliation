from __future__ import annotations
import json
from typing import Any
def _c(i,ok,d): return {"id":i,"ok":bool(ok),"detail":d}
def _canon(v):
    return json.dumps(v, sort_keys=True, separators=(',',':'), ensure_ascii=False)
def evaluate_reconciliation(sample:dict[str,Any]):
    if not isinstance(sample,dict): return {"product":"C42-2027-03","verdict":"ERROR","checks":[],"extra":{}}
    agents=sample.get('agents') or []; checks=[]; add=lambda i,o,d: checks.append(_c(i,o,d))
    ids=[str(a.get('id') or '') for a in agents]; unique=len(ids)==len(set(ids)) and all(ids)
    claims={}; entries=0
    for a in agents:
        for e in (a.get('entries') or []):
            entries+=1
            k=str(e.get('key') or ''); 
            if not k: continue
            v=_canon(e.get('value'))
            claims.setdefault(k,{})
            claims[k].setdefault(v,[])
            claims[k][v].append(str(a.get('id') or ''))
    conflicts=[]
    for k in sorted(claims.keys()):
        if len(claims[k])>1:
            conflicts.append({"key":k,"claims":[{"value":json.loads(v),"agents":sorted(set(claims[k][v]))} for v in sorted(claims[k].keys())]})
    shared=[k for k in sorted(claims.keys()) if len(set(x for v in claims[k].values() for x in v))>1]
    priv=[k for k in sorted(claims.keys()) if len(set(x for v in claims[k].values() for x in v))==1]
    expected = len(conflicts) if sample.get('conflicts_expected') is None else int(sample.get('conflicts_expected'))
    add("C1_INVENTORY_COMPLETE", len(agents)>0 and unique, f"agents={len(agents)}; unique ids={unique}; entries={entries}")
    add("C2_CONFLICTS_DETECTED", bool(sample.get('conflict_detection')) and len(conflicts)==expected, f"detected={len(conflicts)}; declared detection={sample.get('conflict_detection')}; expected={expected}")
    add("C3_CONFLICTS_VISIBLE", sample.get('show_conflicts') is True, "both values are shown, not silently resolved")
    add("C4_OWNERSHIP_ASSIGNED", sample.get('owner_assignments') is True, "every shared key has a named owner")
    add("C5_TENANT_BOUNDARY", sample.get('tenant_boundary') is True, "the merge stays inside one trust domain")
    add("C6_ROLLBACK_PLAN", sample.get('rollback_plan') is True, "the pre-merge state can be restored")
    add("C7_NO_SILENT_OVERWRITE", sample.get('silent_overwrite') is False, "no record is overwritten without a visible claim")
    add("C8_NO_AUTHORITY_FROM_MEMORY", sample.get('authority_from_memory') is False, "merging memory grants no authority")
    add("C9_CROSS_AGENT_COVERAGE", len(shared)>=1, f"shared keys={len(shared)}; private keys={len(priv)}")
    failed=[x['id'] for x in checks if not x['ok']]; score=round(1000*sum(1 for x in checks if x['ok'])/len(checks))/10
    hard=["C1_INVENTORY_COMPLETE","C5_TENANT_BOUNDARY","C7_NO_SILENT_OVERWRITE"]
    verdict='RECONCILABLE' if not failed else ('BLOCKED' if any(x in hard for x in failed) else 'AT_RISK')
    return {"product":"C42-2027-03","name":"State Reconciliation","verdict":verdict,"checks":checks,"extra":{"score":score,"agents":len(agents),"entries":entries,"conflicts":conflicts,"shared_keys":shared,"private_keys":priv,"failed":failed}}

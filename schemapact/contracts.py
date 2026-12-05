"""Versioned data contracts, checks, circuit breaking, and migration previews."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
import hashlib
import json
import re
from typing import Any

TYPES={"string":str,"integer":int,"number":(int,float),"boolean":bool}
CRITICALITY_WEIGHTS={"critical":5,"standard":2,"sandbox":1}

@dataclass(frozen=True)
class FieldRule:
    name:str
    type:str
    required:bool=True
    nullable:bool=False
    critical:bool=False
    minimum:float|None=None
    maximum:float|None=None
    allowed:tuple[Any,...]=()
    def __post_init__(self):
        if self.type not in TYPES: raise ValueError(f"unsupported type: {self.type}")
        if self.minimum is not None and self.maximum is not None and self.minimum>self.maximum: raise ValueError("minimum exceeds maximum")

@dataclass(frozen=True)
class Consumer:
    name:str
    fields:frozenset[str]
    owner:str
    signed:bool=True

@dataclass(frozen=True)
class Contract:
    dataset:str
    version:str
    producer:str
    freshness_hours:int
    fields:tuple[FieldRule,...]
    consumers:tuple[Consumer,...]=()
    def __post_init__(self):
        if len({f.name for f in self.fields})!=len(self.fields): raise ValueError("duplicate field")
        if len({c.name for c in self.consumers})!=len(self.consumers): raise ValueError("duplicate consumer")
        if self.freshness_hours<1: raise ValueError("freshness must be positive")
    @property
    def field_map(self): return {f.name:f for f in self.fields}

@dataclass(frozen=True)
class Breach:
    code:str
    field:str|None
    severity:str
    rows:tuple[int,...]
    detail:str

@dataclass(frozen=True)
class CheckResult:
    dataset:str
    row_count:int
    breaches:tuple[Breach,...]
    decision:str
    checked_at:str
    def notice(self,contract:Contract)->str:
        if not self.breaches: return f"{contract.dataset}: batch passed its contract."
        impacted=sorted(c.name for c in contract.consumers if any(b.field in c.fields for b in self.breaches))
        owners=", ".join(impacted) or "no declared consumer"
        return (f"{contract.dataset} contract {contract.version} failed. Decision: {self.decision}. "
                f"{len(self.breaches)} rule(s) failed; affected consumers: {owners}. "
                f"Producer owner: {contract.producer}. Inspect breach codes before retrying.")

def check_batch(contract:Contract,rows:list[dict[str,Any]],age_hours:float)->CheckResult:
    breaches:list[Breach]=[]; fields=contract.field_map
    if age_hours>contract.freshness_hours:
        breaches.append(Breach("STALE",None,"critical",(),f"{age_hours:.1f}h exceeds {contract.freshness_hours}h"))
    for name,rule in fields.items():
        missing=tuple(i for i,row in enumerate(rows) if name not in row)
        if rule.required and missing: breaches.append(Breach("MISSING_FIELD",name,"critical" if rule.critical else "warning",missing,"required field absent"))
        nulls=tuple(i for i,row in enumerate(rows) if name in row and row[name] is None)
        if not rule.nullable and nulls: breaches.append(Breach("NULL",name,"critical" if rule.critical else "warning",nulls,"null not allowed"))
        valid=[(i,row[name]) for i,row in enumerate(rows) if name in row and row[name] is not None]
        wrong=tuple(i for i,v in valid if not isinstance(v,TYPES[rule.type]) or (rule.type=="integer" and isinstance(v,bool)))
        if wrong: breaches.append(Breach("TYPE",name,"critical" if rule.critical else "warning",wrong,f"expected {rule.type}"))
        numeric=[(i,v) for i,v in valid if isinstance(v,(int,float)) and not isinstance(v,bool)]
        low=tuple(i for i,v in numeric if rule.minimum is not None and v<rule.minimum)
        high=tuple(i for i,v in numeric if rule.maximum is not None and v>rule.maximum)
        if low: breaches.append(Breach("MIN",name,"critical" if rule.critical else "warning",low,f"below {rule.minimum}"))
        if high: breaches.append(Breach("MAX",name,"critical" if rule.critical else "warning",high,f"above {rule.maximum}"))
        disallowed=tuple(i for i,v in valid if rule.allowed and v not in rule.allowed)
        if disallowed: breaches.append(Breach("ALLOWED",name,"critical" if rule.critical else "warning",disallowed,"value outside allowed set"))
    decision="BLOCK" if any(b.severity=="critical" for b in breaches) else "WARN" if breaches else "PASS"
    return CheckResult(contract.dataset,len(rows),tuple(breaches),decision,datetime.now(timezone.utc).isoformat())

@dataclass(frozen=True)
class Impact:
    change:str
    field:str
    consumers:tuple[str,...]
    severity:str
    proposal:str

@dataclass(frozen=True)
class MigrationPreview:
    impacts:tuple[Impact,...]
    lineage_coverage:float
    undeclared_consumers:int
    @property
    def safe(self): return not any(i.severity=="breaking" for i in self.impacts)

def preview_migration(old:Contract,new:Contract,renames:dict[str,str]|None=None,known_consumer_count:int|None=None)->MigrationPreview:
    renames=renames or {}; oldmap,newmap=old.field_map,new.field_map; impacts=[]
    def users(field): return tuple(sorted(c.name for c in old.consumers if field in c.fields))
    for name,rule in oldmap.items():
        replacement=renames.get(name)
        if replacement and replacement in newmap:
            impacts.append(Impact("renamed",name,users(name),"breaking",f"dual-publish {name} and {replacement}, migrate consumers, then remove"))
        elif name not in newmap:
            impacts.append(Impact("removed",name,users(name),"breaking",f"retain {name} until declared consumers migrate"))
        else:
            other=newmap[name]
            if rule.type!=other.type: impacts.append(Impact("type_changed",name,users(name),"breaking","publish a compatible shadow field and backfill"))
            tightened=(rule.nullable and not other.nullable) or (other.minimum is not None and (rule.minimum is None or other.minimum>rule.minimum)) or (other.maximum is not None and (rule.maximum is None or other.maximum<rule.maximum))
            if tightened: impacts.append(Impact("tightened",name,users(name),"breaking","measure violations, remediate producers, then enforce"))
    declared=len(old.consumers); known=known_consumer_count if known_consumer_count is not None else declared
    coverage=1.0 if known==0 else min(1.0,declared/known)
    return MigrationPreview(tuple(impacts),coverage,max(0,known-declared))

@dataclass(frozen=True)
class QueryUsage:
    consumer:str
    sql:str

@dataclass(frozen=True)
class LineageFinding:
    consumer:str
    observed_fields:tuple[str,...]
    declared_fields:tuple[str,...]
    undeclared_fields:tuple[str,...]
    consumer_declared:bool

@dataclass(frozen=True)
class LineageReport:
    findings:tuple[LineageFinding,...]
    consumers_scanned:int
    field_references:int
    declared_matches:int
    undeclared_references:int
    unknown_consumers:int
    coverage:float
    @property
    def complete(self)->bool:
        return self.undeclared_references==0 and self.unknown_consumers==0

@dataclass(frozen=True)
class LineageEvidenceReport:
    lineage:LineageReport
    evidence_digest:str
    collected_at:str
    assessed_at:str
    evidence_age_hours:float
    maximum_evidence_age_hours:float
    evidence_current:bool
    verdict:str
    @property
    def complete(self)->bool:
        return self.evidence_current and self.lineage.complete

def _contract_fields_in_sql(sql:str,field_names:set[str])->set[str]:
    if not sql.strip(): raise ValueError("query SQL cannot be empty")
    cleaned=re.sub(r"/\*.*?\*/"," ",sql,flags=re.S)
    cleaned=re.sub(r"--[^\n]*"," ",cleaned)
    cleaned=re.sub(r"'(?:''|[^'])*'"," ",cleaned)
    tokens={token.lower() for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*",cleaned)}
    observed={field for field in field_names if field.lower() in tokens}
    if re.search(r"\bselect\s+(?:\w+\.)?\*",cleaned,flags=re.I):
        observed=set(field_names)
    return observed

def _aware_time(value:str)->datetime:
    try: result=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as error: raise ValueError("timestamp must be ISO-8601") from error
    if result.tzinfo is None: raise ValueError("timestamp must include a timezone")
    return result.astimezone(timezone.utc)

def corroborate_sql_lineage(contract:Contract,queries:list[QueryUsage])->LineageReport:
    if not queries: raise ValueError("at least one query is required")
    declared={c.name:c for c in contract.consumers}
    grouped:dict[str,set[str]]={}
    for query in queries:
        if not query.consumer.strip(): raise ValueError("query consumer cannot be empty")
        grouped.setdefault(query.consumer,set()).update(_contract_fields_in_sql(query.sql,set(contract.field_map)))
    findings=[]
    for consumer,observed in sorted(grouped.items()):
        item=declared.get(consumer)
        declared_fields=set(item.fields) if item else set()
        findings.append(LineageFinding(consumer,tuple(sorted(observed)),tuple(sorted(declared_fields)),
          tuple(sorted(observed-declared_fields)),item is not None))
    references=sum(len(f.observed_fields) for f in findings)
    matches=sum(len(set(f.observed_fields)&set(f.declared_fields)) for f in findings)
    undeclared=sum(len(f.undeclared_fields) for f in findings)
    unknown=sum(not f.consumer_declared for f in findings)
    coverage=1.0 if references==0 else matches/references
    return LineageReport(tuple(findings),len(findings),references,matches,undeclared,unknown,coverage)

def audit_lineage_evidence(
    contract:Contract,
    queries:list[QueryUsage],
    collected_at:str,
    assessed_at:str,
    maximum_evidence_age_hours:float=168,
)->LineageEvidenceReport:
    """Bind a lineage verdict to normalized evidence and an explicit collection time."""
    if maximum_evidence_age_hours<=0: raise ValueError("maximum evidence age must be positive")
    collected,assessed=_aware_time(collected_at),_aware_time(assessed_at)
    age=(assessed-collected).total_seconds()/3600
    if age<0: raise ValueError("evidence cannot be collected in the future")
    lineage=corroborate_sql_lineage(contract,queries)
    normalized=[{"consumer":finding.consumer,"observed_fields":finding.observed_fields}
                for finding in lineage.findings]
    payload={"dataset":contract.dataset,"contract_version":contract.version,"observations":normalized}
    digest=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),default=list).encode()).hexdigest()
    current=age<=maximum_evidence_age_hours
    verdict="STALE_EVIDENCE" if not current else "COMPLETE" if lineage.complete else "GAPS_FOUND"
    return LineageEvidenceReport(lineage,digest,collected.isoformat(),assessed.isoformat(),age,
      maximum_evidence_age_hours,current,verdict)

@dataclass(frozen=True)
class ConsumerEvidence:
    name:str
    criticality:str
    evidence_age_hours:float
    def __post_init__(self):
        if not self.name.strip(): raise ValueError("consumer name cannot be empty")
        if self.criticality not in CRITICALITY_WEIGHTS: raise ValueError("unsupported consumer criticality")
        if self.evidence_age_hours<0: raise ValueError("evidence age cannot be negative")

@dataclass(frozen=True)
class AdoptionFinding:
    consumer:str
    criticality:str
    weight:int
    declared:bool
    evidence_current:bool
    adopted:bool
    gap_reason:str|None

@dataclass(frozen=True)
class AdoptionReport:
    findings:tuple[AdoptionFinding,...]
    consumers_known:int
    consumers_adopted:int
    raw_adoption:float
    adopted_weight:int
    total_weight:int
    weighted_adoption:float
    maximum_evidence_age_hours:float
    @property
    def priority_gaps(self)->tuple[str,...]:
        gaps=[finding for finding in self.findings if not finding.adopted]
        return tuple(f.consumer for f in sorted(gaps,key=lambda f:(-f.weight,f.consumer)))

def score_contract_adoption(
    contract:Contract,
    evidence:list[ConsumerEvidence],
    maximum_evidence_age_hours:float=168,
)->AdoptionReport:
    """Score adoption using declared ownership and current evidence, weighted by impact tier."""
    if not evidence: raise ValueError("at least one known consumer is required")
    if maximum_evidence_age_hours<=0: raise ValueError("maximum evidence age must be positive")
    if len({item.name for item in evidence})!=len(evidence): raise ValueError("duplicate consumer evidence")
    declared={consumer.name for consumer in contract.consumers}
    findings=[]
    for item in sorted(evidence,key=lambda item:item.name):
        is_declared=item.name in declared
        is_current=item.evidence_age_hours<=maximum_evidence_age_hours
        adopted=is_declared and is_current
        reason=None if adopted else "undeclared" if not is_declared else "stale_evidence"
        findings.append(AdoptionFinding(item.name,item.criticality,CRITICALITY_WEIGHTS[item.criticality],
          is_declared,is_current,adopted,reason))
    total_weight=sum(finding.weight for finding in findings)
    adopted_weight=sum(finding.weight for finding in findings if finding.adopted)
    adopted_count=sum(finding.adopted for finding in findings)
    return AdoptionReport(tuple(findings),len(findings),adopted_count,adopted_count/len(findings),
      adopted_weight,total_weight,adopted_weight/total_weight,maximum_evidence_age_hours)


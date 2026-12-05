import argparse,json
from dataclasses import asdict,replace
from pathlib import Path
from .contracts import ConsumerEvidence,QueryUsage,audit_lineage_evidence,check_batch,corroborate_sql_lineage,preview_migration,FieldRule,score_contract_adoption
from .fixtures import contract_v1,good_rows
def main():
    p=argparse.ArgumentParser(); p.add_argument("--output",type=Path,default=Path("report.json")); a=p.parse_args()
    old=contract_v1(); bad=[dict(r) for r in good_rows()]; bad[1]["amount"]=-4
    check=check_batch(old,bad,age_hours=30)
    fields=tuple(FieldRule("total_amount","number",critical=True,minimum=10) if f.name=="amount" else f for f in old.fields)
    new=replace(old,version="2.0.0",fields=fields)
    preview=preview_migration(old,new,{"amount":"total_amount"},known_consumer_count=4)
    lineage=corroborate_sql_lineage(old,[
      QueryUsage("revenue-dashboard","SELECT order_id, amount, status FROM orders"),
      QueryUsage("fulfillment","SELECT order_id, customer_id, status FROM orders"),
      QueryUsage("risk-model","SELECT customer_id, amount, status FROM orders"),
    ])
    adoption=score_contract_adoption(old,[
      ConsumerEvidence("revenue-dashboard","critical",12),
      ConsumerEvidence("fulfillment","standard",12),
      ConsumerEvidence("risk-model","standard",240),
      ConsumerEvidence("executive-dashboard","critical",12),
      ConsumerEvidence("sandbox-export","sandbox",12),
    ])
    critical_missing=score_contract_adoption(old,[
      ConsumerEvidence("revenue-dashboard","critical",12),
      ConsumerEvidence("fulfillment","standard",12),
      ConsumerEvidence("risk-model","standard",12),
      ConsumerEvidence("executive-dashboard","critical",12),
    ])
    sandbox_missing=score_contract_adoption(old,[
      ConsumerEvidence("revenue-dashboard","critical",12),
      ConsumerEvidence("fulfillment","standard",12),
      ConsumerEvidence("risk-model","standard",12),
      ConsumerEvidence("sandbox-export","sandbox",12),
    ])
    evidence_queries=[QueryUsage("risk-model","SELECT customer_id, amount FROM orders")]
    current_evidence=audit_lineage_evidence(old,evidence_queries,"2026-12-04T00:00:00Z","2026-12-05T00:00:00Z")
    equivalent_evidence=audit_lineage_evidence(old,[QueryUsage("risk-model"," select amount, customer_id from orders -- equivalent")],"2026-12-04T00:00:00Z","2026-12-05T00:00:00Z")
    stale_evidence=audit_lineage_evidence(old,evidence_queries,"2026-11-20T00:00:00Z","2026-12-05T00:00:00Z")
    report={"check":asdict(check),"notice":check.notice(old),"migration":asdict(preview),"migration_safe":preview.safe,
      "sql_lineage":asdict(lineage),"sql_lineage_complete":lineage.complete,
      "contract_adoption":{**asdict(adoption),"priority_gaps":adoption.priority_gaps},
      "adoption_experiment":{"critical_missing_score":critical_missing.weighted_adoption,
        "sandbox_missing_score":sandbox_missing.weighted_adoption,
        "critical_gap_has_greater_impact":critical_missing.weighted_adoption<sandbox_missing.weighted_adoption},
      "lineage_evidence_experiment":{"current":asdict(current_evidence),"stale":asdict(stale_evidence),
        "stable_digest":current_evidence.evidence_digest==equivalent_evidence.evidence_digest,
        "stale_verdict_held":stale_evidence.lineage.complete and not stale_evidence.complete and stale_evidence.verdict=="STALE_EVIDENCE",
        "acceptance_passed":current_evidence.complete and current_evidence.evidence_age_hours==24 and current_evidence.evidence_digest==equivalent_evidence.evidence_digest and not stale_evidence.complete}}
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"decision":check.decision,"breaches":len(check.breaches),"affected_consumers":sorted({c for i in preview.impacts for c in i.consumers}),"migration_lineage_coverage":preview.lineage_coverage,"sql_lineage_coverage":lineage.coverage,"undeclared_references":lineage.undeclared_references,"weighted_adoption":adoption.weighted_adoption,"priority_gaps":adoption.priority_gaps,"critical_gap_has_greater_impact":report["adoption_experiment"]["critical_gap_has_greater_impact"]},indent=2))
if __name__=="__main__": main()


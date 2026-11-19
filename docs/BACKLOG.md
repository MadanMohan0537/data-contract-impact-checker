# Feature backlog

| Priority | Feature | User problem | Behavior | Dependencies | Success test | Risks / tradeoffs | Status |
|---|---|---|---|---|---|---|---|
| P0 | Contract checker and breaker | Bad data reaches consumers | Validate batch and block only critical breaches | Python stdlib | Seeded stale/negative batch blocks; warning-only batch continues | Poor severity choices either block too much or too little | Shipped |
| P1 | Compatibility migration preview | Producers cannot see who a schema change breaks | Diff versions against declared field usage and propose staged migration | Versioned contracts, lineage | Rename identifies 2/2 declared affected consumers; controls classify correctly | Undeclared dependencies remain invisible | Shipped |
| P1 | SQL lineage corroboration | Declarations rot silently | Compare declared fields with scoped query-token evidence | Query samples | Seeded undeclared `status` yields 8/9 coverage and one finding | Dynamic SQL and transitive lineage remain invisible | Shipped |
| P1 | Contract adoption score | Coverage percentage hides critical gaps | Weight declared, current evidence by criticality; retain raw counts and rank reasons | Consumer registry, reviewed tiers, evidence age | Missing executive dashboard scores worse than missing sandbox at the same declared baseline | Tiers and recency limits are policy choices that can be gamed | **Shipped** |
| P1 | Lineage evidence fingerprint | Teams cannot tell whether audit evidence is stale | Hash normalized query evidence and record its collection time | Query ingestion metadata | Unchanged evidence has a stable digest; expired evidence is flagged | Hash stability can hide materially changed runtime frequency | Explored |
| P2 | Quarantine and repair provenance | One bad row blocks valid records | Split valid/invalid rows and replay repairs with original IDs | Durable batch ledger | No duplicate consumption and full repair lineage | Partial processing changes totals | Planned |
| P2 | Sampling recency guard | High coverage from old queries creates false confidence | Report evidence age and minimum sampling window beside coverage | Timestamped query samples | Expired seeded sample prevents a complete verdict | Retention and warehouse cost | Explored |
| P2 | SLA acknowledgement workflow | Notices do not ensure ownership | Track owner receipt, acknowledgement and escalation | Identity, messaging | Critical breach acknowledged within tier SLA | Alert fatigue and blame culture | Explored |
| P2 | Constraint drift proposal | Contracts become stale | Suggest bounded changes from stable observed patterns | History and review workflow | Legitimate shift yields reviewable proposal, not auto-change | Normalizes upstream defects | Explored |
| P3 | Consumer rehearsal sandbox | Static diffs miss semantic failures | Replay sampled consumer queries against shadow schema | Safe query runner | Seeded semantic break fails before rollout | Cost and sensitive-query handling | Explored |
| P3 | Blast-radius prioritization | Many consumers make migrations unmanageable | Rank affected paths by business criticality and transitive lineage | Full graph, service tiers | Highest-impact path ranks first | Incorrect tiers distort priority | Explored |
| P3 | Transitive SQL lineage | Direct references miss views and intermediate models | Resolve view-to-view references into an explainable dependency path | Catalog metadata, dialect parser | Seeded view chain attributes the terminal field to the dashboard | Graph cycles and dialect complexity | Explored |
| P3 | Privacy-safe breach evidence | Row examples may expose customer data | Redact/hash samples by field policy | Classification rules | Sensitive seeded values never enter notice | Redaction can impede debugging | Explored |

## Newly evaluated extensions

| Priority | Feature | User problem | Behavior | Dependencies | Success test | Risks / tradeoffs | Status |
|---|---|---|---|---|---|---|---|
| P1 | Tier governance ledger | A team can improve its score by quietly downgrading a consumer | Version every tier change with reviewer, rationale and before/after score | Identity, immutable policy history | Downgrading the executive dashboard invalidates the old score and requires approval | Governance can add delay without improving tier quality | Planned |
| P2 | Runtime-frequency exposure | A rarely sampled query and a high-volume dashboard currently receive the same evidence treatment | Report observed run counts separately and optionally rank remediation by weighted exposure | Scheduler/query telemetry with privacy controls | Seeded high-volume critical gap ranks above an otherwise identical low-volume gap while raw adoption remains unchanged | Frequency can reward inefficient workloads and may expose usage patterns | Planned |
| P2 | Confidence interval for sampled adoption | A point score hides uncertainty from incomplete query sampling | Bootstrap consumers or sampling windows and publish uncertainty beside the deterministic policy score | Repeated evidence windows, sampling design | Sparse seeded evidence yields a wider interval than a complete frozen window | Statistical intervals cannot correct systematic missing lineage | Planned |

Next internal slice: lineage evidence fingerprint and recency guard, because the new adoption score depends on evidence age but cannot yet prove which evidence snapshot was scored. The cross-project rotation proceeds to MetricPact.


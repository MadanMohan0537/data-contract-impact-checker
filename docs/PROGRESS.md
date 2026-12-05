# Project Lab progress

## 2026-11-03 — SchemaPact

- **Increment:** shipped deterministic SQL lineage corroboration against declared consumer fields.
- **Core integrity:** retained compatibility analysis for removals and renames; duplicate consumer identities are rejected.
- **Evidence:** 28 tests pass; the reproducible demo observes nine contract-field references, matches eight declarations, and flags the risk model's undeclared `status` reference (88.9% coverage).
- **Boundaries:** scoped token analysis is not a full SQL parser; evidence recency, dynamic SQL, derived fields and transitive views remain unverified.
- **Next SchemaPact priority:** contract adoption score, followed by quarantine and repair provenance.
- **Rotation:** MetricPact is next in the existing-repository sequence.

## 2026-11-19 — SchemaPact

- **Increment:** shipped tier- and recency-weighted contract adoption scoring with raw denominators and ranked gap reasons.
- **Core integrity:** retained batch blocking, migration previews and SQL corroboration; all prior regression tests remain green.
- **Evidence:** 36 tests pass; the demo reports 2/5 raw adoption, 7/15 weighted adoption, and ranks an undeclared executive dashboard above stale standard and undeclared sandbox consumers. The controlled critical-gap score is 64.3%, versus 90.0% for the sandbox gap.
- **Boundaries:** tiers, weights, evidence age and the known-consumer universe are caller-supplied; the score is prioritization evidence, not proof of complete lineage or business impact.
- **Next SchemaPact priority:** fingerprint and timestamp lineage evidence, then implement quarantine and repair provenance.
- **Rotation:** MetricPact is next in the existing-repository sequence.

## 2026-12-05 — SchemaPact

- **Increment:** shipped normalized lineage evidence fingerprints and a recency-gated verdict.
- **Core integrity:** retained batch blocking, migration previews, SQL corroboration and weighted adoption; all prior regression tests remain green.
- **Evidence:** 43 tests pass; equivalent query formatting yields one stable digest, current 24-hour evidence is complete, and structurally complete 360-hour evidence is held stale under the 168-hour policy; Python 3.11–3.13 CI.
- **Boundaries:** timestamps are caller-supplied; normalized observed fields omit runtime frequency and semantic query changes.
- **Next SchemaPact priority:** quarantine and repair provenance.
- **Rotation:** MetricPact is next in the existing-repository sequence.

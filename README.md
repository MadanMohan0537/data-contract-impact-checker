# SchemaPact

[![CI](https://github.com/MadanMohan0537/data-contract-impact-checker/actions/workflows/ci.yml/badge.svg)](https://github.com/MadanMohan0537/data-contract-impact-checker/actions/workflows/ci.yml)

SchemaPact makes data quality a producer–consumer agreement rather than an isolated test: versioned contracts define schema, nullability, ranges, freshness, ownership, severity and consumer usage; failures become circuit-breaker decisions and impact-focused notices.

> **Project Lab traceability:** Idea 15 — Data Quality Contracts. SchemaPact is the product name; the original title remains only as metadata.

## Shipped MVP

- Versioned contracts with producer, freshness SLA, fields and consumers
- Type, required, null, range, allowed-value and freshness checks
- Critical failures block downstream work; non-critical failures warn
- Breaches retain codes, affected row indexes and details
- Plain-language notice naming producer and declared impacted consumers
- Consumer lineage and coverage metric
- **P1 compatibility migration preview** for renames, removals, type changes and tightened constraints
- **P1 SQL lineage corroboration** that audits observed contract-field references against consumer declarations
- Exact lineage coverage, undeclared-reference and unknown-consumer evidence
- **P1 contract adoption score** weighted by consumer criticality and evidence recency, with exact raw and weighted denominators
- Ranked adoption gaps that distinguish undeclared consumers from stale evidence
- **Lineage evidence fingerprints:** normalized snapshot digests, collection times, exact age, and stale-evidence holds
- Staged migration proposals for each breaking change
- TOML contract example, reproducible bad batch, JSON report
- 43 focused tests and Python 3.11–3.13 CI

No credentials, paid services or external dependencies are required.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
python -m schemapact.cli --output report.json
```

The demo injects both a stale batch and a negative critical amount, blocks downstream processing, generates an impact notice, previews an `amount` → `total_amount` migration, and audits three synthetic SQL queries.

## Compatibility experiment

The frozen contract declares three consumers. Renaming `amount` must identify both consumers that use it; removing `status`, changing a type, and tightening a range must also be classified as breaking. Adding an optional field is the non-breaking control. A fourth known-but-undeclared consumer reduces lineage coverage to 75%, making invisible dependencies explicit rather than implying full coverage.

## SQL lineage experiment

Three deterministic query samples contain nine references to contract fields. Eight agree with the declared consumer contracts; the risk model also reads undeclared `status`. The report therefore records 8/9 (88.9%) corroboration and one undeclared reference. Comments and string literals are ignored, and `SELECT *` is conservatively expanded to every contract field.

## Adoption-score experiment

Five known consumers are evaluated against the contract registry and a seven-day evidence window. Two have current declarations; the risk model's evidence is stale, while the executive dashboard and sandbox export are undeclared. Raw adoption is 2/5 (40.0%); tier weighting produces 7/15 (46.7%) and ranks the undeclared executive dashboard first. A controlled comparison gives the same declared baseline either one missing critical consumer or one missing sandbox: the critical gap lowers weighted adoption to 64.3%, versus 90.0% for the sandbox gap.

## Lineage-evidence experiment

A complete risk-model query sample collected 24 hours before assessment receives
a stable SHA-256 evidence digest and a `COMPLETE` verdict. Equivalent field order,
formatting, and comments produce the same digest. The identical lineage sample
collected 360 hours earlier remains structurally complete but receives
`STALE_EVIDENCE`, preventing it from supporting a current complete-lineage claim.

## Architecture

```text
contract + batch -> checker -> PASS / WARN / BLOCK -> notice
       |
       + old/new versions + field usage -> migration preview + coverage
       + query samples -> SQL corroboration -> drift evidence
       + consumer tiers + evidence age -> weighted adoption + priority gaps
```

## Evidence boundaries

This is a portfolio-scale policy engine, not a production catalog. Contracts are Python objects with a TOML example rather than a full parser/registry; timestamps and consumer tiers are caller-supplied; notices are deterministic templates; and the breaker returns a decision but does not control an orchestrator. SQL corroboration is intentionally scoped token analysis—not a full SQL parser—so dynamic SQL, derived aliases and transitive dependencies can remain invisible. The fingerprint records normalized observed fields, not runtime frequency or query semantics. The adoption score is a prioritization aid, not proof of business coverage, and always retains its raw counts and weights. See [method and limitations](docs/METHOD.md), [feature backlog](docs/BACKLOG.md), and [progress record](docs/PROGRESS.md).

## License

MIT


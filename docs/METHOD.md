# Method and limitations

## Evaluation

The fixture models an orders feed with critical identifiers and amount, plus a non-critical status. The demo seeds a negative amount and a 30-hour-old batch against a 24-hour SLA. Both must contribute to a BLOCK decision.

For the P1 experiment, the proposed contract renames amount to total_amount. The preview compares the versions with declared consumer field usage. Acceptance criteria are fixed in advance: identify both affected consumers, classify rename/removal/type/tightening changes as breaking, keep an optional addition non-breaking, and report 75% coverage when one of four known consumers lacks declarations.

For SQL lineage corroboration, three synthetic queries provide nine observable contract-field references. The fixed acceptance criterion is to match eight declarations and flag the risk model's undeclared `status` reference, producing exact 8/9 coverage. Tests also require comments and quoted literals not to create false lineage, `SELECT alias.*` to expand conservatively, unknown consumers to remain visible, and empty evidence to fail closed.

For contract adoption, each known consumer has a reviewed impact tier (`critical` = 5, `standard` = 2, `sandbox` = 1) and caller-supplied evidence age. Adoption requires both a declaration in the contract and evidence no older than 168 hours. The report retains adopted/known consumers and adopted/total weight, then ranks gaps by weight and name. The frozen fixture accepts the feature only if a missing critical consumer lowers the weighted score more than a missing sandbox at an otherwise identical declared baseline. The demo additionally includes a stale declared consumer so recency cannot be mistaken for declaration coverage.

For lineage evidence, normalized consumer names and observed contract fields are
bound to the dataset and contract version with SHA-256. Collection and assessment
timestamps must be timezone-aware; age is reported exactly. Evidence no older
than 168 hours may support `COMPLETE` when corroboration has no gaps. Older
evidence receives `STALE_EVIDENCE` even if its structural lineage is complete.
The frozen checks require equivalent formatting/comments to retain one digest,
a material observed-field change to alter it, 24-hour evidence to remain current,
and a 360-hour sample to be held stale.

## Limitations

- No durable registry, authentication, signatures or approval workflow.
- TOML is demonstrated but loading/serialization is not yet implemented.
- Type checks model Python values, not warehouse-specific coercion.
- Row indices may expose sensitive context in real notifications.
- SQL corroboration recognizes contract field tokens and stars; it is not dialect-aware and does not resolve derived aliases, CTE semantics, stored procedures, dynamic SQL or transitive views.
- Query timestamps are caller-supplied and unauthenticated; recency does not establish representativeness.
- The normalized fingerprint captures observed contract fields, not runtime frequency, predicates, joins, parameter values, or semantic equivalence.
- Consumer criticality and evidence age are supplied by the caller and are not independently verified.
- The 5/2/1 weights and 168-hour evidence window are explicit workflow choices, not calibrated estimates of financial or safety impact.
- Weighted adoption can conceal raw counts if presented alone; SchemaPact therefore emits both denominators and per-consumer reasons.
- A high score cannot reveal consumers absent from the known-consumer input, and tier labels can be strategically downgraded without a governance ledger.
- Incomplete declarations and incomplete query samples can still create false negatives.
- Freshness is passed by the caller and not verified from source metadata.
- Notices are templates, not generated or localized prose.
- The circuit breaker does not integrate with an orchestrator.


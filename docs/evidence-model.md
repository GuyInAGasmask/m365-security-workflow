# Evidence and result model

`Environment`, `Observation`, `Finding`, `Status` and `Stage` are dataclasses/enums in `models.py`. `controls.json` is the pinned catalog. JSON is the portable interchange format. The finding contains all lifecycle fields listed in the project brief, plus mode, tenant, fingerprint, confidence, priority explanation and change plan.

| Source | Normalized state | Consequence |
|---|---|---|
| Exact Pass, complete row, consistent OriginalResult | PASS | Observation only; never auto-close |
| Fail | FAIL | Create/update stable finding |
| Warning | FAIL | Unmet recommendation; source Warning and SHOULD preserved; does not mean Critical |
| N/A | NOT_TESTED | Often manual review; never assume inapplicable |
| Omitted | NOT_TESTED | Exclusion/omission is not compliance |
| Incorrect Result | INSUFFICIENT_DATA | Requires human review of disputed output |
| Error / Error - Test results missing | ERROR | Assessment incomplete |
| Missing row/property/unknown result | INSUFFICIENT_DATA | No guessed decision |
| Unknown scoped control | UNSUPPORTED | Catalog upgrade or scope decision needed |
| Collector 401 | NOT_TESTED | Authentication failed; no usable assessment |
| Collector 403 | PERMISSION_DENIED | Incomplete product coverage |
| Exhausted 429/5xx/timeout | ERROR | Evidence remains unavailable |
| Explicit pinned Teams government-cloud exception plus raw assigned-plan evidence | NOT_APPLICABLE | Source Pass retained; excluded from passing count |

Service errors are workflow-side profile fields, not invented native ScubaGear fields. Do not infer error codes by searching narrative Details. Fatal malformed report metadata yields an incomplete assessment with ERROR observations and preserved bytes. Wrong version/tenant cannot establish PASS. Valid rows in a partially failed service collection do not override explicit collector failure.

Findings exist for actual failed controls; latest assessment coverage includes all scoped controls, including unavailable and passing ones. `last_seen` means last scoped observation, even if unavailable. `first_seen` is first failure. Each observation records its assessment ID, time, raw hash and state; closed historical findings remain historical closures after inconclusive later scans, while their latest result becomes unavailable. An explicit later FAIL reopens the same fingerprint and ticket and clears the old change plan.

The fingerprint is SHA-256 over a canonical JSON tuple `[uppercase control ID, lowercase tenant ID, resource ID]`. It excludes dates, prose and assessment IDs. Findings aggregate at `tenant-configuration`; per-user/site/mailbox resources are not guessed from HTML text. Control revision changes intentionally create a different key and require reviewed migration.

## Closure contract

Only the simulated Teams email control has executable remediation and verification support. A full latest scoped scan must be complete, contain an exact unannotated Pass for the matching control, tenant and resource, and postdate the recorded execution. The independent collector must identify the same mode, tenant, control, resource and assessment, use the allowed independent source, come from a different named actor, have a complete successful read, and contain the boolean false for AllowEmailIntoChannel. A string "false", missing property, old assessment, future timestamp, or HTTP 200 without configuration is insufficient.

Scan and independent evidence must be no older than 24 hours at verification/closure. The separate reader timestamp must follow reassessment. Closure rereads and hashes raw artifacts, re-parses the assessment, and rechecks the audit chain. VERIFIED and CLOSED are separate audited operations. A newer inconclusive scan blocks closure. Repeated execution returns ALREADY_EXECUTED, but still cannot verify the finding.

## Preservation and security

Each raw combined report, profile, pre-change configuration, execution receipt and independent read is stored under SHA-256 with restricted file permissions. Input bytes are preserved exactly. The importer does not copy an entire arbitrary directory; operators retain original HTML/CSV/YAML alongside protected live exports. Published artifacts contain only synthetic evidence and an unchanged public CISA sample. CISA's sample is not the source of the demo's tenant findings.

Events record actor, action, timestamp, finding/assessment IDs, evidence reference and result. The hash chain can reveal accidental edits; it is not cryptographic proof that the original scanner ran. Export redaction protects common token/secret patterns but is not a substitute for reviewing live evidence before sharing. Never collect credentials into raw evidence in the first place.

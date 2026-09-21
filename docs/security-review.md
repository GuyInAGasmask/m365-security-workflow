# Workflow security review and final self-audit

| Question | Implemented answer | Practical limit |
|---|---|---|
| Can an API failure create a false PASS? | Explicit service error overrides rows; absent/malformed results stay unavailable; tests exercise 401/403/429/500/timeout | Collector profile must faithfully record upstream failures |
| Can an incomplete scan close a finding? | Latest complete scope and explicit matching PASS are required; absence never closes | Policy is conservative: even unrelated unavailable scoped checks block automatic closure |
| Can repeated scans duplicate tickets? | Stable key, SQL uniqueness, remote fingerprint reconciliation, local process lock, durable pending POST intent | One coordinated writer/store is required; no distributed exactly-once guarantee |
| Can proposal or successful execution imply verification? | Dedicated states and separate read/reassessment gate | Only local simulated execution/closure is implemented |
| Can evidence be tampered with? | Content hashes, reread/reparse and append-only hash-chained event history | No external anchor; local administrator can forge entire history |
| Can secrets leak through tickets or logs? | Environment-only credentials; no response-body logging; issue allowlist; common secret-pattern export redaction; tests inject canary strings | Raw evidence remains private and exact; arbitrary sensitive prose still needs human review |
| Can simulation become live through a CLI switch? | Mode/tenant/scope bound to store; synthetic marker rejected for LIVE conclusions; executor and verifier reject LIVE | A malicious local operator could manufacture imported files; no signed provenance |
| Is remediation overprivileged? | Local simulator has no Microsoft client or permissions | Provided live assessment wrapper needs release-documented privileges; SharePoint app-only scope is broad |
| Is approval authenticated? | Exact hash, separate actor strings, reason, timestamp and expiry | This is a workflow demo, not organizational IAM/RBAC enforcement |
| Is rollback automatic? | Exact prior state recorded and restoration documented | Simulation rollback is a manual runbook; no automatic rollback engine |

## Deployment hardening still needed

Bind actors and tenant authorization to an organizational identity provider, use real approval records, sign collector attestations, move evidence/audit anchors to protected external storage, and implement authenticated live readback before enabling LIVE closure. Add remote locking/outbox orchestration if multiple workers or stores must coordinate. Validate Windows PowerShell commands in the authorized tenant's cloud and module versions. Apply retention/access policies to raw tenant exports, and use a dedicated private ticket repository.

No scanner, live tenant API, real change, external ticket or ServiceNow screenshot is claimed. The source includes a real GitHub REST adapter, exercised only with mocks. A separate baseline official sample is public CISA data; the project demo's environment and observations are synthetic.

## Raw data and sharing

Only synthetic run evidence and the public upstream sample belong in this archive. Live imported data must stay in a separate store and must never be copied into a public portfolio repository. File permissions are best-effort local protection; Windows ACLs and storage encryption must be managed by the operator. Evidence hashes establish integrity relative to the stored reference, not origin authenticity.

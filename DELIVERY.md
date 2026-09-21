# Delivery record

**SIMULATION ONLY.** No real tenant, real remediation or external issue publication was performed.

The repository uses CISA ScubaGear v1.8.0's released combined JSON contract, verified against CISA's current official repository and its unchanged public sample. The main branch documents newer behavior; this implementation remains pinned to the released contract. Twelve controls cover Entra ID, Exchange Online, Teams and SharePoint/OneDrive. The architecture separates raw evidence, deterministic observations, tracked findings, issue synchronization, exact-plan approval, execution and independent verification.

## Observed results

| Measure | Observed value |
|---|---:|
| Scoped controls | 12 |
| Initial failed findings / mock tickets | 7 / 7 |
| Newly created tickets on repeat | 0 |
| Latest PASS / FAIL / unavailable | 6 / 6 / 0 |
| Simulated change executed | 1 |
| Verified closed / outstanding findings | 1 / 6 |
| Captured assessment runs | 5 |
| Preserved evidence artifacts | 13 |
| Automated tests | 84 passed |

The exact installed CLI and test commands appear in docs/acceptance.md. `reports/test-results.txt` records `84 passed in 0.53s` from `.venv/bin/python -m pytest -q` in this environment. Runtime/package versions are recorded separately.

## Centerpiece lifecycle

MS.TEAMS.4.1v1, finding `ac7b2984e4750e9777dcdfe91aec07a054ead1cd4c96e5567f77bf467f981fdb`:

DETECTED -> TRIAGED -> TICKET_CREATED -> repeat assessment without duplicate -> injected 403/PERMISSION_DENIED (still open) -> collection recovered -> REMEDIATION_PROPOSED -> REMEDIATION_APPROVED -> DRY_RUN -> REMEDIATION_EXECUTED -> REASSESSED/PASS -> VERIFIED -> CLOSED.

The precise simulated change is Global AllowEmailIntoChannel=true to false. Rollback restores the captured true value. A separate process read the lab-state file after execution; the verifier re-parsed the preserved reassessment bytes and required matching tenant/control/resource/mode, correct boolean, fresh ordered timestamps and valid evidence hashes. This is independent **simulation evidence**, not a live Microsoft readback.

## Component status

| Component | Status |
|---|---|
| CISA repository/schema/baseline research | Official sources reviewed; pinned files and hashes included |
| Python parser and lifecycle | Implemented and tested locally |
| Microsoft 365 assessment | Synthetic fixtures; ScubaGear not run |
| PowerShell live assessment wrapper | Provided and source-reviewed; not executed |
| GitHub Issues REST adapter | Implemented; mock-tested only |
| Demonstration tickets | Offline local GitHub Issues mock |
| Remediation / approval / verification | Simulation only; separate actor names are not authenticated identities |
| LIVE remediation and closure | Intentionally blocked pending trusted collectors |
| ServiceNow | Not implemented or claimed |

## Deliverables

README and source code; 84 automated tests; current research and permission notes; 12-control scope and official NIST mappings; remediation/rollback runbook; security self-audit; five-minute demo guide; portfolio/interview material; detailed technical report; one-page management PDF; JSON finding/assessment/issue/audit snapshots; original synthetic evidence.

See repository-tree.txt for the complete packaged layout. MANIFEST.sha256 covers every packaged file except the manifest itself.

## Remaining limits

No real tenant integration validation, no authenticated approval service, no distributed locking, no signed evidence origin or external immutable audit anchor. Raw live evidence requires private storage and manual sharing review. The importer supports the released combined JSON format only. Operational deployment requires reviewed business context, tenant authorization, licensing/permission checks, tested Windows execution and organization-authenticated collectors.

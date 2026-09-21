# Microsoft 365 Security Assessment & Remediation Workflow

**SIMULATION ONLY for all delivered demonstrations.** No Microsoft tenant was assessed or changed. Ticket demonstrations use a local GitHub Issues mock; the real REST adapter is mock-tested. ServiceNow was not used.

A runnable portfolio project for **ASSESS -> NORMALIZE -> PRIORITIZE -> TRACK -> REMEDIATE -> VERIFY -> REPORT**, built around the released **CISA ScubaGear v1.8.0 JSON contract**. A reviewer can trace one Teams finding from detection through exact-plan approval, simulated execution, fresh reassessment, separate configuration read, verified closure and audit history.

## Quickstart - no tenant required

Python 3.11+; core workflow has no third-party runtime dependencies.

```bash
python -m venv .venv
# Activate the virtual environment using your platform's normal command.
python -m pip install -e '.[test,reports]'
m365sec --store work/demo demo
m365sec --store work/demo report --output reports/my-demo
python scripts/render_brief.py --reports reports/my-demo
python -m pytest -q
```

Without installation, set PYTHONPATH=src and use `python -m m365_security.cli` instead of `m365sec`. The demo requires an empty store; use `work/demo-2` for a separate rerun. Repeat-assessment and repeat-ticket behavior is exercised inside every demo and by automated tests.

Expected demonstration invariants: 12 selected controls; 7 initial findings/tickets; 0 new tickets on repeat; injected Teams 403 becomes PERMISSION_DENIED and remains open; 1 approved simulated change; 1 verified closure; final 6 PASS / 6 FAIL. Actual recorded run evidence is in [reports/demo-result.json](reports/demo-result.json), [reports/test-results.txt](reports/test-results.txt) and [reports/audit-events.json](reports/audit-events.json).

## Why ScubaGear

CISA SCuBA supplies independently defined security baselines; ScubaGear collects configuration and evaluates it with OPA/Rego. This project orchestrates finding lifecycle around that authority. No LLM participates in compliance decisions. Synthetic fixtures model the official JSON shape and are conspicuously marked; they are not ScubaGear execution claims.

Research identified a difference between current main-branch documentation and the latest published release. The implementation pins v1.8.0 and does not assume main-branch v2 behavior. See [current research](docs/current-scuba-research.md), [scope and NIST mappings](docs/control-scope.md), and the checked upstream files/hash manifest under `docs/research/`.

## Architecture

```mermaid
flowchart TD
    A["ScubaGear or labeled fixture"] --> B["Preserved raw evidence"]
    B --> C["Normalization and finding store"]
    C --> D["GitHub Issues integration"]
    C --> E["Technical and executive reports"]
    C --> F["Propose and approve exact change"]
    F --> G["Simulated execution"]
    G --> H["Reassessment"]
    G --> I["Independent configuration read"]
    H --> J["Verification gate"]
    I --> J
    J --> K["Verified closure and audit history"]
    K --> D
```

[Architecture and trust boundaries](docs/architecture.md) explains the module responsibilities and limits. Original assessment bytes remain separate from normalized findings. Findings are aggregate tenant/control records; the project does not infer resource IDs from HTML prose.

## Commands

| Command | Purpose |
|---|---|
| `m365sec --store work/import import PATH --profile FILE` | Import combined ScubaResults JSON or a directory containing exactly one |
| `m365sec --store work/demo findings` | Export tracked findings, including history and closure evidence |
| `m365sec --store work/demo sync-tickets` | Upsert offline mock issues |
| `m365sec --store work/demo transition ID TRIAGED --actor reviewer` | Record triage; dispositions require reason/evidence |
| `m365sec --store work/demo propose ID --lab FILE --actor engineer` | Create exact simulated change plan |
| `m365sec --store work/demo approve ID --plan-hash HASH --actor approver --reason TEXT` | Bind approval to unchanged plan |
| `m365sec --store work/demo remediate ID --lab FILE --actor executor` | Preview; `--execute` performs local simulated change |
| `m365sec collect-lab FILE --assessment-id ID --output proof.json` | Separate read-only simulation collector |
| `m365sec --store work/demo verify ID --evidence proof.json --actor reviewer` | Require independent evidence and fresh reassessment |
| `m365sec --store work/demo transition ID CLOSED --actor reviewer` | Recheck evidence and record closure |
| `m365sec --store work/demo audit` | Validate/export hash-chained event history |
| `m365sec --store work/demo report --output reports/my-demo` | Generate detailed Markdown and evidence-linked JSON |
| `m365sec --store work/demo brief --output reports/my-demo` | Generate the same synchronized report set including executive brief |

IDs are full finding fingerprints. `demo` orchestrates the entire scenario and creates its own fresh reassessment. For individual operations, import an independently produced reassessment after execution; a receipt alone cannot satisfy verification.

## Live tenant setup

[Live setup and permissions](docs/permissions-and-live-setup.md) covers authorization, Windows PowerShell 5.1, release-pinned ScubaGear dependencies, delegated/application roles, certificate authentication and collection limitations. `scripts/invoke_scubagear.ps1` wraps an authorized read-only scan with WhatIf support. It has not been run here. LIVE import and reporting exist; LIVE automated remediation and verified closure intentionally reject execution.

Run assessments and remediation actions only in Microsoft 365 tenants you own or are explicitly authorized to administer.

## Findings, priorities and safe closure

PASS, FAIL, NOT_APPLICABLE, NOT_TESTED, INSUFFICIENT_DATA, PERMISSION_DENIED, UNSUPPORTED and ERROR remain distinct from the lifecycle. Generic ScubaGear N/A is not automatically inapplicable. Severity is a documented project rubric, not an official CISA rating. [Evidence model](docs/evidence-model.md) and [prioritization](docs/prioritization.md) describe exact rules.

Stable SHA-256 fingerprints exclude timestamps and assessment IDs. Repeated scans append evidence and update last_seen. Missing controls never close findings. A later explicit FAIL reopens the same record. The lifecycle includes NEW, TRIAGED, APPROVED, REMEDIATION_IN_PROGRESS, AWAITING_VERIFICATION, VERIFIED and CLOSED, plus tracked exception dispositions.

`propose != execute`; `execute != verify`; `verify != close without evidence`. The [remediation process](docs/remediation-process.md) includes exact proposed/rollback settings, user impact, approval and readback. Default execution is a dry run. Only the simulated Teams channel-email setting has an automated executor.

## Ticketing and failure handling

[GitHub Issues integration](docs/ticketing.md) documents the real REST adapter and offline mock. To publish sanitized tickets later, use an authorized private repository, set environment-only credentials, review content, and explicitly pass `--provider github --publish` in a separate store. No outbound ticket action was taken to build this project.

401/403 remain unavailable. 429 honors Retry-After. GET/PATCH retries for 5xx/timeouts are bounded. Ambiguous POST creation never triggers a blind retry. The local process lock prevents concurrent CLI writers to the same store; independent distributed stores require additional coordination.

## Reports and demonstration

- [Technical assessment](reports/technical-assessment.md)
- [One-page management brief PDF](reports/management-brief.pdf)
- [Management brief Markdown](reports/management-brief.md)
- [Five-minute presenter guide](docs/five-minute-demo.md)
- [Portfolio and interview materials](docs/portfolio-material.md)
- [Acceptance evidence](docs/acceptance.md)

Metrics derive from the normalized latest assessment and finding store. No dashboard or decorative visualization substitutes for evidence. The delivered `reports/evidence/` folder contains the synthetic run's actual raw/proof artifacts. `reports/assessment-history.json` connects all scans and profile hashes; `reports/issues.json` contains mock ticket bodies.

## Known limitations

This is a tested local simulation and import workflow, not a deployed security platform. There is no real Microsoft tenant validation, no executed PowerShell validation, no live change/closure collector, no authenticated RBAC/approval service, no ServiceNow adapter, no distributed locking and no external tamper-proof log. SQLite/event hashes do not defeat a malicious local administrator. Secret redaction is defensive and cannot guarantee removal of arbitrary sensitive prose. Unsupported tool versions and separate-JSON exports need an explicit adapter upgrade. Catalog priority/context values describe the synthetic environment and require review before live use.

Read [security review](docs/security-review.md) before adapting this to authorized operational work. Keep live evidence outside public repositories. The included upstream reference files are public CISA material; project code is MIT-licensed, with upstream attribution in THIRD_PARTY_NOTICES.md.

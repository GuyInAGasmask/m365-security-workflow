# Acceptance record

Environment: **SIMULATION ONLY**. Read alongside `reports/test-results.txt`, `reports/demo-result.json`, `reports/audit-events.json` and `reports/metrics.json`. No live tenant verification is claimed.

| Requirement | Evidence / outcome |
|---|---|
| Current official documentation reviewed | current-scuba-research.md, release metadata, 20 checked upstream files and hashes |
| Scope documented | 12 real control IDs, four products, official NIST mappings in control-scope.md |
| LIVE versus SIMULATION explicit | Environment dataclass, source Simulation marker, store binding and mode-isolation test |
| Raw assessment evidence preserved | 13 exact content-addressed artifacts in reports/evidence, five assessment records |
| Typed normalized schema | models.py dataclasses/enums and portable reports/normalized-findings.json |
| PASS/FAIL/unavailable distinct | Parameterized parser and API failure tests; latest coverage records all 12 controls |
| Deterministic fingerprints | Canonical tuple hashing, collision-boundary and tenant isolation tests |
| No duplicate tickets on repeat | Seven first tickets, zero on repeat; three-assessment unit test and REST adapter mocks |
| API failures cannot create PASS | 401/403/429/500/timeout/missing/unsupported tests; partial success retained |
| Incomplete scans cannot close findings | Closure rejection tests including incomplete unrelated service and absent target |
| Remediation explicitly approved | Exact plan hash, separate actor, reason, expiry and compare-before-change |
| Rollback guidance | Exact true pre-state and command in approved plan; remediation-process.md |
| Execution is not verification | Receipt records NOT_PERFORMED; shortcut attempts rejected |
| Independent verification evidence | Separate reader process, exact boolean check, fresh matching IDs/times, raw reassessment reparse |
| Complete demonstrated lifecycle | MS.TEAMS.4.1v1 reaches VERIFIED then CLOSED in the audit events |
| Ticket synchronization | GitHub REST adapter mock-tested; offline issue snapshots include seven records |
| Accurate ServiceNow/GitHub claims | No ServiceNow adapter or screenshots; remote GitHub was not used |
| Secret handling | Environment-only credentials; issue field allowlist; canary redaction tests; private raw evidence |
| Automated tests pass | Actual command and output in reports/test-results.txt; final observed count 84 |
| Technical report generated | reports/technical-assessment.md |
| One-page brief generated | reports/management-brief.pdf; one page verified with pypdf and visual rendering |
| README limitations accurate | Live writes/closure disabled; no authenticated approval or external audit anchor |

## Commands actually run for the delivered snapshot

```bash
.venv/bin/python -m pip install --no-build-isolation -e '.[test]'
.venv/bin/m365sec --store work/final-demo demo
.venv/bin/m365sec --store work/final-demo report --output reports
.venv/bin/python scripts/render_brief.py --reports reports
.venv/bin/python scripts/export_demo_snapshot.py --store work/final-demo --output reports
.venv/bin/python -m pytest -q
```

The virtual environment inherited the supplied runtime's reportlab/pypdf packages. For an independent machine, install `.[test,reports]` as documented in README. `reports/runtime-versions.json` captures the tested versions. Tests make no real ticket or Microsoft API calls. The generated brief was rendered and visually inspected after embedding fonts.

## Operational limits versus acceptance

The requested no-tenant demonstration is complete. Authorization, approvals, execution and independent configuration reads are simulated. Live import and a source-reviewed ScubaGear wrapper are present, but no Windows PowerShell execution was performed. Real GitHub synchronization code is implemented and mocked; remote account behavior remains unvalidated. Production RBAC, signed collector origin, WORM audit storage, distributed locking and live remediation/closure are intentionally not claimed.

# Five-minute demonstration

Display **SIMULATION ONLY** before starting. Explain that ScubaGear itself is authoritative in a live deployment; this no-tenant demo uses explicitly synthetic results based on the official JSON schema.

Run from the extracted repository:

```bash
python -m pip install -e '.[test,reports]'
m365sec --store work/review-demo demo
m365sec --store work/review-demo report --output reports/review-demo
python scripts/render_brief.py --reports reports/review-demo
```

Use a fresh store directory on each new demo. A rerun against the same completed demo store is rejected to avoid rewriting history. Individual repeated imports/ticket syncs are idempotent and covered by tests.

| Time | Show | Explanation |
|---|---|---|
| 0:00-0:40 | samples/environment.json; docs/control-scope.md | 12 real baseline IDs, four product areas, no actual tenant or licenses |
| 0:40-1:20 | Initial evidence and MS.TEAMS.4.1v1 finding | AllowEmailIntoChannel=true in synthetic commercial Global configuration; explain external mail routing and workflow dependencies |
| 1:20-2:00 | demo-result.json | Seven tickets first run; zero newly created on repeat; stable fingerprint |
| 2:00-2:40 | failure block and audit events | HTTP 403 -> PERMISSION_DENIED; scan incomplete; target remains TRIAGED/open |
| 2:40-3:35 | Proposal hash, approval, dry run and receipt | Distinct simulated approval; precise true-to-false setting; rollback true; execution explicitly unverified |
| 3:35-4:25 | New assessment and independent read | Separate process rereads lab state, matching tenant/control/resource and fresh time; verifier rereads raw artifacts |
| 4:25-5:00 | VERIFIED then CLOSED events; brief | Six latest PASS / six FAIL; one verified closure and six open findings; explain next owner decisions |

The source of observed output is `reports/demo-result.json` in the delivered snapshot and the newly generated store's demo-result.json on replay. Evidence and event timestamps are actual execution timestamps; fixture mode is prominently retained. A statement such as “independently verified” means a separate simulated read, not an independent real tenant audit or authenticated third-party attestation.

For a deliberate failed shortcut, attempt `transition FINDING_ID CLOSED --actor reviewer` before verification; it is rejected. Read the test suite for wrong-tenant, wrong-mode, stale evidence, property-missing, incomplete scan and tampering demonstrations.

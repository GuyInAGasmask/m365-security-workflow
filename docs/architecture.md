# Architecture

```mermaid
flowchart TD
    A["Authorized ScubaGear run or labeled fixtures"] --> B["Combined JSON and environment profile"]
    B --> C["Private evidence archive"]
    B --> D["Schema adapter and coverage checks"]
    D --> E["Findings and observation history"]
    E --> F["Issue synchronization"]
    E --> G["Technical and management reports"]
    E --> H["Proposal and exact-plan approval"]
    H --> I["Simulation executor"]
    I --> J["Fresh reassessment"]
    I --> K["Separate configuration reader"]
    J --> L["Deterministic verification gate"]
    K --> L
    C --> L
    L --> M["Verified closure and audit event"]
    M --> F
```

`parser.py` adapts only the released combined JSON contract. `models.py` defines typed dataclasses and enums. `workflow.py` upserts stable tenant/control/resource findings and preserves observations, including incomplete scans. `store.py` uses SQLite transactions and a unique finding key. Raw artifacts are separate content-addressed files; application paths never execute evidence as code.

`remediation.py` has no network client and can change only the local boolean for the demonstrated Teams control. `verification.py` independently re-parses preserved reassessment bytes and checks a separate collector artifact. `ticketing.py` has an offline mock and a real GitHub REST adapter. `reporting.py` generates evidence-linked JSON and Markdown, and a separate script lays out the management PDF.

The CLI owns an exclusive store lock. SQLite uses BEGIN IMMEDIATE for finding and audit mutations. External ticket creation cannot be atomic with SQLite, so the real adapter records durable create intent before POST and reconciles the remote fingerprint before any create. Ambiguous outcomes halt instead of risking duplicates. Multiple machines with separate stores are outside the concurrency guarantee.

## Trust boundaries

| Boundary | Implemented check | Remaining limit |
|---|---|---|
| Fixture versus live | Mode bound to store; tenant/scope identity pinned; synthetic marker rejected in LIVE | Local operators can edit files; this is not remote attestation |
| Assessment versus lifecycle | Status and closure_status are separate fields | Manual triage is still needed to assess business applicability |
| Approval versus execution | Exact plan hash, distinct named actor, freshness, compare-before-change, default dry run | Actor names are not authenticated; simulation approval only |
| Execution versus verification | Fresh scan plus separate process read; no success-receipt shortcut | Both simulation readers trust the same local lab state |
| Evidence versus exports | Raw private storage; issue allowlist and export redaction | Heuristic redaction cannot guarantee removal of arbitrary sensitive prose |
| Audit versus administrator | Hash chain and append-only SQL triggers | No external signature/WORM anchor; malicious local admin can replace all data |

No LLM runs in the pipeline. Text explanations and rubric entries are reviewed static catalog content. Test fixtures explicitly identify themselves as synthetic; they are not live ScubaGear execution results.

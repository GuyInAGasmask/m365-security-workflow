# Portfolio language grounded in delivered capabilities

All language below describes a local simulation project. It does not claim production administration, live remediation, real ServiceNow experience or a deployed service.

## Resume bullet

Built and tested a simulation-first Microsoft 365 security finding lifecycle around CISA ScubaGear's JSON contract, normalizing 12 SCuBA controls, deduplicating recurring findings, mock-testing a GitHub Issues adapter, and requiring reassessment plus separate configuration evidence before verified closure.

## 30-second explanation

I built the workflow around a scanner, rather than inventing a new compliance engine. I researched and pinned a released CISA ScubaGear schema, then built a typed finding store with stable fingerprints, explicit unavailable states, ticket synchronization, approved remediation and evidence-based closure. In a local simulation, one Teams finding goes from detection to closure, repeat scans produce no duplicate tickets, and a permission failure leaves the finding open. I did not use a live tenant or ServiceNow.

## Two-minute technical explanation

ScubaGear owns the control result. My Python layer imports its combined nested JSON, preserves original bytes by hash and normalizes a selected set of 12 real baseline controls. I tested the adapter against an unchanged official sample as well as synthetic fixtures. A useful detail is that generic N/A can mean a manual check, while a specific government-cloud Teams exception is inapplicable; those must not inflate the pass count.

A finding's ID is a hash of control ID, tenant and stable aggregate resource key. SQLite transactions and unique keys prevent local duplicates. The GitHub adapter reconciles all open and closed issues by a marker, handles pagination and keeps durable pending intent before POST so an uncertain create response cannot lead to a blind duplicate retry. That adapter was mock-tested, not connected to a real repository.

The demonstration injects a 403, preserves other successful observations and keeps the affected finding open. For remediation, a plan captures the before state and exact change. A distinct named simulated approver approves its hash. Execution is a dry run by default and checks for drift. The only automated write is to a local Teams lab-state file. A new synthetic scan and a separate reader process then prove the expected boolean, matching tenant, control, resource and timestamps before VERIFIED and CLOSED are permitted. Hashes and append-only event history make accidental tampering visible, but I clearly document that real RBAC and external audit anchoring remain deployment work.

## LinkedIn / GitHub description

A simulation-first, evidence-driven Microsoft 365 security workflow using CISA SCuBA control definitions and the released ScubaGear JSON format. Demonstrates deterministic normalization, risk prioritization, deduplication, a mock-tested GitHub Issues adapter, explicit change approval, failure injection, and independently read simulated verification evidence. Includes a technical assessment, management brief and a reproducible five-minute demo. No production tenant or ServiceNow integration was used.

## Architecture talking points

- Separate source result, normalized assessment state and finding workflow stage.
- Preserve before/after source artifacts; make tickets references to private evidence rather than data dumps.
- Treat absent findings and successful process exits as insufficient for closure.
- Distinguish idempotent local updates from uncertain remote POST side effects.
- Pin release contracts; do not copy development-branch behavior into a released integration.

## Likely interview questions

**How can you claim independent verification in a simulation?** A separate process reads the local configuration after the simulated change; the verifier also re-parses fresh assessment bytes. This tests the separation of execution and verification. It is not proof of Microsoft cloud state or authenticated third-party attestation. Live closure is explicitly disabled until those collectors exist.

**What happens if GitHub creates an issue but the request times out?** Pending create intent is already durable. A subsequent run searches the issue marker across open and closed issues. It updates a match, or stops if the intent is unresolved. It does not blindly POST again. The concurrency guarantee is limited to one coordinated store/writer.

**Why not map every unavailable or missing control to FAIL?** That would confuse evidence of misconfiguration with failure to collect evidence. I retain the last historical finding, record the latest unavailable status, and require fresh explicit evidence before closure. Technical severity and business priority are separate, deterministic catalog decisions; an LLM does not assign compliance states.

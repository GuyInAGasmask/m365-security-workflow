# Technical security assessment

ASSESSMENT MODE: SIMULATION

Generated 2026-09-19T02:30:40.216999+00:00

## Executive summary

The latest scoped assessment has 6 PASS, 6 FAIL and 0 unavailable results. 1 historical finding has verified closure; 6 remain open. These are synthetic configuration observations, not a measurement of a real organization. No Microsoft tenant was assessed or changed, and all demonstrated tickets are local GitHub Issues mocks.

## Scope and limitations

Environment: `synthetic-commercial-tenant`; assessment `simulation-reassessment-16a6ce1917ec` at 2026-09-19T02:30:40.073511+00:00. Tool contract: ScubaGear 1.8.0; legacy baseline marker 1; individual control revisions retained. Services: aad, exo, teams, sharepoint. Exclusions: defender, powerplatform.

- No live API calls; injected responses only
- No tenant or licenses verified
- Synthetic assessment modeled after official JSON; ScubaGear was not run
- Control IDs contain per-control revisions; Raw baseline_version 1 is a legacy bundle marker
- Aggregate tenant-level findings; no inferred per-resource parsing from HTML

## Methodology

Preserve report bytes and profile with SHA-256 references; parse nested product/group/control JSON; normalize exact result states; assign stable fingerprints; retain historical findings; synchronize issues; bind change approval to an exact plan; require fresh reassessment and a separate configuration read before verified closure. No LLM assigns control state.

## Latest control coverage

| Control | Service | Latest result | Severity | Priority | Ticket | Workflow |
|---|---|---|---|---|---|---|
| MS.AAD.1.1v1 | AAD | FAIL | HIGH | P1 | github-mock #4 | NEW |
| MS.AAD.3.6v1 | AAD | FAIL | HIGH | P1 | github-mock #2 | NEW |
| MS.AAD.5.1v1 | AAD | PASS | MEDIUM | - | - | - |
| MS.EXO.5.1v1 | EXO | FAIL | HIGH | P1 | github-mock #7 | NEW |
| MS.EXO.13.1v1 | EXO | PASS | MEDIUM | - | - | - |
| MS.EXO.7.1v1 | EXO | FAIL | MEDIUM | P2 | github-mock #6 | NEW |
| MS.TEAMS.4.1v1 | TEAMS | PASS | MEDIUM | P2 | github-mock #5 | CLOSED |
| MS.TEAMS.1.1v1 | TEAMS | FAIL | MEDIUM | P2 | github-mock #1 | NEW |
| MS.TEAMS.1.2v2 | TEAMS | PASS | MEDIUM | - | - | - |
| MS.SHAREPOINT.1.1v1 | SHAREPOINT | FAIL | HIGH | P1 | github-mock #3 | NEW |
| MS.SHAREPOINT.1.2v1 | SHAREPOINT | PASS | HIGH | - | - | - |
| MS.SHAREPOINT.2.2v1 | SHAREPOINT | PASS | MEDIUM | - | - | - |

## Detailed tracked findings

### MS.AAD.1.1v1 - Block legacy authentication

- Finding: `80b1bb7058bba06444d27ea0087e8e7ceece4cc6feb7b2a7769fe1ed128f7f38`
- Requirement: Legacy authentication SHALL be blocked.
- Source: [CISA baseline](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/baselines/aad.md#msaad11v1)
- Official NIST mapping: CM-7
- Applicability: Commercial synthetic tenant; service enabled. Licensing is assumed, not measured.
- Assessment source: imported ScubaGear JSON contract; mode SIMULATION.
- Observed configuration: SIMULATION: no enabled Conditional Access policy blocks legacy authentication for all scoped users.
- Expected configuration: Legacy authentication SHALL be blocked.
- Result / confidence: FAIL / CONFIRMED within the stated mode
- Risk: Legacy protocols can expose accounts to password-only attacks.
- Business context: Synthetic commercial collaboration tenant; tenant-wide scope. Live business context must be reviewed.
- Resource: Tenant configuration (aggregate); stable key `tenant-configuration`
- Severity / priority: HIGH / P1
- Priority rationale: score=14; 2*impact(3) + privilege(2) + exposure(1) + scope(3) + relevance(2) - compensating(0); project rubric, not CISA severity
- Owner: Identity engineering
- Remediation: Pilot a blocking Conditional Access policy after reviewing legacy sign-ins and emergency access exclusions.
- Rollback: Restore the exact exported pre-change configuration under a separate approved change; reassess after rollback.
- Ticket: github-mock #4; remote URL: none (offline mock)
- Workflow: NEW
- Verification: Fresh ScubaGear PASS plus independent configuration read; see verification contract.
- Evidence references: `98f53889d7bb5de6fde594389bee16f752c80cde4ddf8457dd62b3dc006b3605`, `8d0334f0ea1d2da6ce3d118f5c939dd7ef4531f8b193a9cd54a176b083a3454e`, `53c6543ba3588d3bb0ef40f553920bd979deb84ee676f9ebb027c7072c7f30ee`, `8bc310db389b0cdb03fbdbcb10d7958a5d60171585387085fe471fedc577b468`, `018b50bbd73140c26cac91207e686a8bf298a6e9a72308f52e979925a97af50b`

**Outstanding decision:** Identity engineering to validate applicability and dependencies, prepare a rollback-tested plan, and obtain change approval. No remediation execution is claimed for this finding.

### MS.AAD.3.6v1 - Protect privileged sign-ins

- Finding: `45e96348b27d88b45ce933364962bf3c631985bfce7303ec40184e0dc77b8a7b`
- Requirement: Phishing-resistant MFA SHALL be required for highly privileged roles.
- Source: [CISA baseline](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/baselines/aad.md#msaad36v1)
- Official NIST mapping: IA-2(1), IA-5c, IA-5g, IA-2(8)
- Applicability: Commercial synthetic tenant; service enabled. Licensing is assumed, not measured.
- Assessment source: imported ScubaGear JSON contract; mode SIMULATION.
- Observed configuration: SIMULATION: privileged role policy uses ordinary MFA without phishing-resistant authentication strength.
- Expected configuration: Phishing-resistant MFA SHALL be required for highly privileged roles.
- Result / confidence: FAIL / CONFIRMED within the stated mode
- Risk: Phishable privileged credentials can give an attacker tenant administration access.
- Business context: Synthetic commercial collaboration tenant; tenant-wide scope. Live business context must be reviewed.
- Resource: Tenant configuration (aggregate); stable key `tenant-configuration`
- Severity / priority: HIGH / P1
- Priority rationale: score=15; 2*impact(3) + privilege(3) + exposure(1) + scope(3) + relevance(2) - compensating(0); project rubric, not CISA severity
- Owner: Identity engineering
- Remediation: Pilot phishing-resistant authentication strength for privileged roles; validate emergency access.
- Rollback: Restore the exact exported pre-change configuration under a separate approved change; reassess after rollback.
- Ticket: github-mock #2; remote URL: none (offline mock)
- Workflow: NEW
- Verification: Fresh ScubaGear PASS plus independent configuration read; see verification contract.
- Evidence references: `98f53889d7bb5de6fde594389bee16f752c80cde4ddf8457dd62b3dc006b3605`, `8d0334f0ea1d2da6ce3d118f5c939dd7ef4531f8b193a9cd54a176b083a3454e`, `53c6543ba3588d3bb0ef40f553920bd979deb84ee676f9ebb027c7072c7f30ee`, `8bc310db389b0cdb03fbdbcb10d7958a5d60171585387085fe471fedc577b468`, `018b50bbd73140c26cac91207e686a8bf298a6e9a72308f52e979925a97af50b`

**Outstanding decision:** Identity engineering to validate applicability and dependencies, prepare a rollback-tested plan, and obtain change approval. No remediation execution is claimed for this finding.

### MS.EXO.5.1v1 - Disable SMTP AUTH

- Finding: `dd87119d792c2c3392795223beeba793023a408a2ffd437924567e8404810a46`
- Requirement: SMTP AUTH SHALL be disabled.
- Source: [CISA baseline](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/baselines/exo.md#msexo51v1)
- Official NIST mapping: CM-7
- Applicability: Commercial synthetic tenant; service enabled. Licensing is assumed, not measured.
- Assessment source: imported ScubaGear JSON contract; mode SIMULATION.
- Observed configuration: SIMULATION: SmtpClientAuthenticationDisabled=false at organization scope.
- Expected configuration: SMTP AUTH SHALL be disabled.
- Result / confidence: FAIL / CONFIRMED within the stated mode
- Risk: SMTP AUTH exposure can enable unauthorized outbound mail through compromised accounts.
- Business context: Synthetic commercial collaboration tenant; tenant-wide scope. Live business context must be reviewed.
- Resource: Tenant configuration (aggregate); stable key `tenant-configuration`
- Severity / priority: HIGH / P1
- Priority rationale: score=14; 2*impact(3) + privilege(2) + exposure(1) + scope(3) + relevance(2) - compensating(0); project rubric, not CISA severity
- Owner: Messaging engineering
- Remediation: Inventory devices and applications; disable tenant and mailbox SMTP AUTH exceptions after migration.
- Rollback: Restore the exact exported pre-change configuration under a separate approved change; reassess after rollback.
- Ticket: github-mock #7; remote URL: none (offline mock)
- Workflow: NEW
- Verification: Fresh ScubaGear PASS plus independent configuration read; see verification contract.
- Evidence references: `98f53889d7bb5de6fde594389bee16f752c80cde4ddf8457dd62b3dc006b3605`, `8d0334f0ea1d2da6ce3d118f5c939dd7ef4531f8b193a9cd54a176b083a3454e`, `53c6543ba3588d3bb0ef40f553920bd979deb84ee676f9ebb027c7072c7f30ee`, `8bc310db389b0cdb03fbdbcb10d7958a5d60171585387085fe471fedc577b468`, `018b50bbd73140c26cac91207e686a8bf298a6e9a72308f52e979925a97af50b`

**Outstanding decision:** Messaging engineering to validate applicability and dependencies, prepare a rollback-tested plan, and obtain change approval. No remediation execution is claimed for this finding.

### MS.SHAREPOINT.1.1v1 - Restrict SharePoint sharing

- Finding: `57fb2522fa3788a3acd5fd802c074535dbc58925fad96d8686a95d0c74ee7c39`
- Requirement: External sharing for SharePoint SHALL be limited to "Existing guests" or "Only people in your organization".
- Source: [CISA baseline](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/baselines/sharepoint.md#mssharepoint11v1)
- Official NIST mapping: AC-2, AC-3, IA-8
- Applicability: Commercial synthetic tenant; service enabled. Licensing is assumed, not measured.
- Assessment source: imported ScubaGear JSON contract; mode SIMULATION.
- Observed configuration: SIMULATION: SharePoint SharingCapability=ExternalUserAndGuestSharing.
- Expected configuration: External sharing for SharePoint SHALL be limited to "Existing guests" or "Only people in your organization".
- Result / confidence: FAIL / CONFIRMED within the stated mode
- Risk: Broad external sharing increases the chance of unauthorized document disclosure.
- Business context: Synthetic commercial collaboration tenant; tenant-wide scope. Live business context must be reviewed.
- Resource: Tenant configuration (aggregate); stable key `tenant-configuration`
- Severity / priority: HIGH / P1
- Priority rationale: score=14; 2*impact(3) + privilege(2) + exposure(1) + scope(3) + relevance(2) - compensating(0); project rubric, not CISA severity
- Owner: Collaboration engineering
- Remediation: Set SharePoint tenant sharing to Existing guests or organization only; review site overrides.
- Rollback: Restore the exact exported pre-change configuration under a separate approved change; reassess after rollback.
- Ticket: github-mock #3; remote URL: none (offline mock)
- Workflow: NEW
- Verification: Fresh ScubaGear PASS plus independent configuration read; see verification contract.
- Evidence references: `98f53889d7bb5de6fde594389bee16f752c80cde4ddf8457dd62b3dc006b3605`, `8d0334f0ea1d2da6ce3d118f5c939dd7ef4531f8b193a9cd54a176b083a3454e`, `53c6543ba3588d3bb0ef40f553920bd979deb84ee676f9ebb027c7072c7f30ee`, `8bc310db389b0cdb03fbdbcb10d7958a5d60171585387085fe471fedc577b468`, `018b50bbd73140c26cac91207e686a8bf298a6e9a72308f52e979925a97af50b`

**Outstanding decision:** Collaboration engineering to validate applicability and dependencies, prepare a rollback-tested plan, and obtain change approval. No remediation execution is claimed for this finding.

### MS.EXO.7.1v1 - Enable external sender warnings

- Finding: `bf7115208eea67e3a475b101bb8e58cb9158ebabb6b0ff310deebf3e86087bf0`
- Requirement: External sender warnings SHALL be implemented.
- Source: [CISA baseline](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/baselines/exo.md#msexo71v1)
- Official NIST mapping: SI-8
- Applicability: Commercial synthetic tenant; service enabled. Licensing is assumed, not measured.
- Assessment source: imported ScubaGear JSON contract; mode SIMULATION.
- Observed configuration: SIMULATION: ExternalInOutlook.Enabled=false; no equivalent external-sender warning rule.
- Expected configuration: External sender warnings SHALL be implemented.
- Result / confidence: FAIL / CONFIRMED within the stated mode
- Risk: Missing external-sender warnings make impersonation emails harder for users to recognize.
- Business context: Synthetic commercial collaboration tenant; tenant-wide scope. Live business context must be reviewed.
- Resource: Tenant configuration (aggregate); stable key `tenant-configuration`
- Severity / priority: MEDIUM / P2
- Priority rationale: score=11; 2*impact(2) + privilege(1) + exposure(1) + scope(3) + relevance(2) - compensating(0); project rubric, not CISA severity
- Owner: Messaging engineering
- Remediation: Enable external sender identification after reviewing any transport-rule based equivalent and exclusions.
- Rollback: Restore the exact exported pre-change configuration under a separate approved change; reassess after rollback.
- Ticket: github-mock #6; remote URL: none (offline mock)
- Workflow: NEW
- Verification: Fresh ScubaGear PASS plus independent configuration read; see verification contract.
- Evidence references: `98f53889d7bb5de6fde594389bee16f752c80cde4ddf8457dd62b3dc006b3605`, `8d0334f0ea1d2da6ce3d118f5c939dd7ef4531f8b193a9cd54a176b083a3454e`, `53c6543ba3588d3bb0ef40f553920bd979deb84ee676f9ebb027c7072c7f30ee`, `8bc310db389b0cdb03fbdbcb10d7958a5d60171585387085fe471fedc577b468`, `018b50bbd73140c26cac91207e686a8bf298a6e9a72308f52e979925a97af50b`

**Outstanding decision:** Messaging engineering to validate applicability and dependencies, prepare a rollback-tested plan, and obtain change approval. No remediation execution is claimed for this finding.

### MS.TEAMS.1.1v1 - Restrict external desktop control

- Finding: `1a4fc29b089220da0baf03a2adefaec792d1d0fcf0f6d2b3ba2d0447bfcbdaa8`
- Requirement: External meeting participants SHOULD NOT be enabled to request control of shared desktops or windows.
- Source: [CISA baseline](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/baselines/teams.md#msteams11v1)
- Official NIST mapping: AC-17a
- Applicability: Commercial synthetic tenant; service enabled. Licensing is assumed, not measured.
- Assessment source: imported ScubaGear JSON contract; mode SIMULATION.
- Observed configuration: SIMULATION: Global AllowExternalParticipantGiveRequestControl=true.
- Expected configuration: External meeting participants SHOULD NOT be enabled to request control of shared desktops or windows.
- Result / confidence: FAIL / CONFIRMED within the stated mode
- Risk: External participants taking desktop control can act through a meeting host session.
- Business context: Synthetic commercial collaboration tenant; tenant-wide scope. Live business context must be reviewed.
- Resource: Tenant configuration (aggregate); stable key `tenant-configuration`
- Severity / priority: MEDIUM / P2
- Priority rationale: score=11; 2*impact(2) + privilege(2) + exposure(1) + scope(2) + relevance(2) - compensating(0); project rubric, not CISA severity
- Owner: Collaboration engineering
- Remediation: Disable external participant control requests in all applicable meeting policies; test a pilot meeting.
- Rollback: Restore the exact exported pre-change configuration under a separate approved change; reassess after rollback.
- Ticket: github-mock #1; remote URL: none (offline mock)
- Workflow: NEW
- Verification: Fresh ScubaGear PASS plus independent configuration read; see verification contract.
- Evidence references: `98f53889d7bb5de6fde594389bee16f752c80cde4ddf8457dd62b3dc006b3605`, `8d0334f0ea1d2da6ce3d118f5c939dd7ef4531f8b193a9cd54a176b083a3454e`, `53c6543ba3588d3bb0ef40f553920bd979deb84ee676f9ebb027c7072c7f30ee`, `8bc310db389b0cdb03fbdbcb10d7958a5d60171585387085fe471fedc577b468`, `018b50bbd73140c26cac91207e686a8bf298a6e9a72308f52e979925a97af50b`

**Outstanding decision:** Collaboration engineering to validate applicability and dependencies, prepare a rollback-tested plan, and obtain change approval. No remediation execution is claimed for this finding.

### MS.TEAMS.4.1v1 - Disable channel email integration

- Finding: `ac7b2984e4750e9777dcdfe91aec07a054ead1cd4c96e5567f77bf467f981fdb`
- Requirement: Teams email integration SHALL be disabled.
- Source: [CISA baseline](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/baselines/teams.md#msteams41v1)
- Official NIST mapping: SI-8, SC-7(10)(a), AC-4
- Applicability: Commercial synthetic tenant; service enabled. Licensing is assumed, not measured.
- Assessment source: imported ScubaGear JSON contract; mode SIMULATION.
- Observed configuration: SIMULATION: Global AllowEmailIntoChannel=False
- Expected configuration: Teams email integration SHALL be disabled.
- Result / confidence: PASS / CONFIRMED within the stated mode
- Risk: Channel email integration can route sensitive collaboration content through external email gateways.
- Business context: Synthetic commercial collaboration tenant; tenant-wide scope. Live business context must be reviewed.
- Resource: Tenant configuration (aggregate); stable key `tenant-configuration`
- Severity / priority: MEDIUM / P2
- Priority rationale: score=11; 2*impact(2) + privilege(1) + exposure(1) + scope(3) + relevance(2) - compensating(0); project rubric, not CISA severity
- Owner: Collaboration engineering
- Remediation: Set-CsTeamsClientConfiguration -Identity Global -AllowEmailIntoChannel $false
- Rollback: Restore the exact exported pre-change configuration under a separate approved change; reassess after rollback.
- Ticket: github-mock #5; remote URL: none (offline mock)
- Workflow: CLOSED
- Verification: Fresh ScubaGear PASS plus independent configuration read; see verification contract.
- Evidence references: `98f53889d7bb5de6fde594389bee16f752c80cde4ddf8457dd62b3dc006b3605`, `8d0334f0ea1d2da6ce3d118f5c939dd7ef4531f8b193a9cd54a176b083a3454e`, `53c6543ba3588d3bb0ef40f553920bd979deb84ee676f9ebb027c7072c7f30ee`, `8bc310db389b0cdb03fbdbcb10d7958a5d60171585387085fe471fedc577b468`, `018b50bbd73140c26cac91207e686a8bf298a6e9a72308f52e979925a97af50b`

**Before / change / after / verification:**

```json
{
  "plan": {
    "approved_at": "2026-09-19T02:30:40.072377+00:00",
    "approver": "lab-change-approver",
    "body": {
      "after": false,
      "baseline_assessment_id": "simulation-recovered-ba956e259ed0",
      "before": true,
      "before_evidence": {
        "path": "evidence/dcaf55990c74e9362a5a42e0b7648671bb9f6d4b703ad102a65e1cb23eb79108.json",
        "sha256": "dcaf55990c74e9362a5a42e0b7648671bb9f6d4b703ad102a65e1cb23eb79108"
      },
      "control_id": "MS.TEAMS.4.1v1",
      "expected_effect": "Users cannot email Teams channel addresses.",
      "impact": "Channel email ingestion and integrations depending on it stop tenant-wide.",
      "live_permissions": "Teams Administrator for change; Global Reader for assessment. No permissions used in simulation.",
      "mode": "SIMULATION",
      "preconditions": [
        "Commercial cloud",
        "Teams enabled",
        "Approved maintenance window",
        "Inventory channel email automation"
      ],
      "property": "AllowEmailIntoChannel",
      "proposed_at": "2026-09-19T02:30:40.072199+00:00",
      "proposer": "lab-engineer",
      "resource_id": "tenant-configuration",
      "rollback": "Set-CsTeamsClientConfiguration -Identity Global -AllowEmailIntoChannel $true",
      "tenant_id": "synthetic-commercial-tenant",
      "verification": "New ScubaGear assessment and separate Get-CsTeamsClientConfiguration read"
    },
    "executed_at": "2026-09-19T02:30:40.072920+00:00",
    "executor": "lab-executor",
    "hash": "d2090d805ad724b37ef0603d9943b45e3e56e3e051e5dc7ecc35b55204e0631e",
    "reason": "Demonstration approval only; no tenant changes",
    "receipt": {
      "path": "evidence/676768ce2c814a0b9ebe2588b52d836eb06747414925d80a7d9a9e168781f6da.json",
      "sha256": "676768ce2c814a0b9ebe2588b52d836eb06747414925d80a7d9a9e168781f6da"
    },
    "state": "EXECUTED"
  },
  "closure": {
    "after": {
      "path": "evidence/95e48458f3ef05e3842fb73ad82d2419ea668325e72724277c613487b78500df.json",
      "sha256": "95e48458f3ef05e3842fb73ad82d2419ea668325e72724277c613487b78500df"
    },
    "assessment_id": "simulation-reassessment-16a6ce1917ec",
    "before": {
      "path": "evidence/dcaf55990c74e9362a5a42e0b7648671bb9f6d4b703ad102a65e1cb23eb79108.json",
      "sha256": "dcaf55990c74e9362a5a42e0b7648671bb9f6d4b703ad102a65e1cb23eb79108"
    },
    "before_assessment_id": "simulation-recovered-ba956e259ed0",
    "execution": {
      "path": "evidence/676768ce2c814a0b9ebe2588b52d836eb06747414925d80a7d9a9e168781f6da.json",
      "sha256": "676768ce2c814a0b9ebe2588b52d836eb06747414925d80a7d9a9e168781f6da"
    },
    "mode": "SIMULATION",
    "reassessment": {
      "path": "evidence/018b50bbd73140c26cac91207e686a8bf298a6e9a72308f52e979925a97af50b.json",
      "sha256": "018b50bbd73140c26cac91207e686a8bf298a6e9a72308f52e979925a97af50b"
    },
    "verification_source": "independent-lab-reader",
    "verified_at": "2026-09-19T02:30:40.145612+00:00"
  }
}
```

## Failure and lifecycle evidence

The included demo exercises an HTTP 403 for Teams. Inspect this run's audit events for actual collection failures. No missing result is treated as passing. Complete scans must explicitly report PASS before verification can proceed. See `demo-result.json` when running the demo, and `audit-events.json`.

## Integrity and trust limits

Evidence files are content-addressed; audit events form a hash chain and SQL triggers prevent normal UPDATE/DELETE. This is tamper-evident for accidental edits, not an externally anchored immutable log. A local administrator can forge or replace the database and evidence. Approver/collector names are simulated identities, not authenticated authorization. Use a protected service identity, real RBAC and WORM storage before operational deployment.

# Safe remediation and rollback

`propose != execute`; `execute != verify`; `verify != close without evidence`.

The only automated change is a local SIMULATION mutation for **MS.TEAMS.4.1v1**. Live Microsoft 365 writes are not implemented. The exact tenant-wide live command below is documentation for an authorized engineer, not a command executed during this project.

## Demonstrated plan

| Field | Plan |
|---|---|
| Finding | Commercial Teams Global configuration permits channel email |
| Proposed change | AllowEmailIntoChannel: true -> false |
| Preconditions | Teams enabled; commercial cloud; confirm tenant identity; inventory email-to-channel integrations; schedule approved change window |
| Permissions in a real tenant | Approved Teams administration identity for the write; separate least-privileged read identity for reassessment |
| Licensing | Teams service enabled; no additional advanced license claimed for this setting; verify actual entitlements |
| Expected effect | Channel email ingestion is disabled |
| Business impact | Users and integrations that email channels stop working; communicate and test alternative workflows |
| Before evidence | Exact local state captured by hash before proposal; real runbook would export Global configuration |
| Approval | Named simulated approver differs from proposer; approves exact SHA-256 plan hash, reason and time |
| Execution | Default DRY RUN; requires explicit execution option and unchanged pre-state |
| Rollback | Restore exact captured boolean under separately approved change; reassess after rollback |
| Verification | Fresh ScubaGear-compatible reassessment plus separate process reading the actual local state |

Approve within 24 hours and execute before a later assessment supersedes the proposal. Preconditions are deterministic; partial failure or drift stops progress. After a crash between file mutation and receipt persistence, the changed pre-state blocks blind replay. Investigate the retained state and reconcile manually; the project does not automatically undo an unknown outcome.

## Live runbook (not executed)

Microsoft documents one effective Global Teams client configuration. Under explicit tenant authorization:

1. Confirm the connected tenant through your approved Teams session process and written change record.
2. Export `Get-CsTeamsClientConfiguration -Identity Global` to protected storage and record the exact AllowEmailIntoChannel value.
3. Review channel mail workflows and notify owners. In GCC/GCC High/DoD the pinned baseline treats this control as inapplicable; do not apply the commercial demo blindly.
4. Preview `Set-CsTeamsClientConfiguration -Identity Global -AllowEmailIntoChannel $false -WhatIf`.
5. Obtain an authenticated organizational approval for the exact tenant, property, scope, before/after and impact.
6. Execute the same setting change under that approval and record the receipt. Do not close the finding.
7. In a separate read session, query Global again. Rerun ScubaGear for Teams and validate complete evidence and propagation. Keep both artifacts.
8. If rollback is approved and the captured prior value was true, run `Set-CsTeamsClientConfiguration -Identity Global -AllowEmailIntoChannel $true`; if the captured value was false, restore false. Reread and reassess. Do not use a guessed default.

Sources: [Microsoft setter](https://learn.microsoft.com/en-us/powershell/module/microsoftteams/set-csteamsclientconfiguration?view=teams-ps), [Microsoft reader](https://learn.microsoft.com/en-us/powershell/module/microsoftteams/get-csteamsclientconfiguration?view=teams-ps), [CISA baseline](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/baselines/teams.md#4-teams-email-integration).

## Other findings

The catalog provides specific remediation guidance and restore-before-state rollback guidance for every scoped control. They remain proposed manual plans until an owner assesses dependencies. No tenant-wide authentication, mailbox or sharing settings are modified by the simulator. Pilot Conditional Access policies with emergency access testing; inventory SMTP AUTH dependencies before disabling; review collaboration requirements before narrowing SharePoint/OneDrive sharing.

## Dispositions

NEW -> TRIAGED -> APPROVED -> REMEDIATION_IN_PROGRESS -> AWAITING_VERIFICATION -> VERIFIED -> CLOSED. Dedicated functions own approval/execution/verification, so generic transitions cannot jump to those states. RISK_ACCEPTED, NOT_APPLICABLE, FALSE_POSITIVE and BLOCKED are triaged dispositions requiring a reason and evidence artifact; they remain tracked and cannot masquerade as remediated closure. They can return to TRIAGED. A successful HTTP response or process exit never bypasses the verification gate.

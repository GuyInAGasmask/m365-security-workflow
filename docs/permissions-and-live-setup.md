# Authorized live setup

Run assessments and remediation actions only in Microsoft 365 tenants you own or are explicitly authorized to administer.

LIVE import and read-only ScubaGear invocation are provided. They were not run against a tenant in this project. LIVE remediation and LIVE verified closure are deliberately rejected until an organization-authenticated change and evidence collector exists. Simulation does not establish tenant experience.

## Read-only assessment prerequisites

On a controlled Windows host, use Windows PowerShell 5.1 Desktop. Install **ScubaGear 1.8.0** and run its `Initialize-SCuBA` dependency setup; review its pinned dependency ranges first. OPA is installed by that setup. Do not indiscriminately upgrade service modules beyond the release's tested constraints. Download the baseline/report/config artifacts with the same release.

| Product in project scope | Interactive user role documented by CISA | Noninteractive documented minimum |
|---|---|---|
| Entra ID | Global Reader | Graph application permissions below |
| Exchange Online | Global Reader, or Exchange Administrator | Exchange.ManageAsApp plus Global Reader |
| Teams | Global Reader, or Teams Administrator | Global Reader |
| SharePoint / OneDrive | Global Reader, or SharePoint Administrator | SharePoint API Sites.FullControl.All |

For interactive Graph consent, CISA lists Directory.Read.All, Policy.Read.All, PrivilegedAccess.Read.AzureADGroup, PrivilegedEligibilitySchedule.Read.AzureADGroup, RoleManagement.Read.Directory, RoleManagementPolicy.Read.AzureADGroup and User.Read.All. The same Entra permissions appear in its app-only table. Group membership/eligibility/role-policy permissions support privileged-access checks; directory and user read support identity inventory; policy read supports authentication/authorization configuration. ScubaGear assesses a product's full baseline, so the wrapper cannot promise it requests only permissions for this project's 12 downstream controls.

SharePoint's app-only **Sites.FullControl.All** is a write-capable permission required by the underlying admin API according to CISA, even though ScubaGear does not exercise writes. Prefer a separately reviewed interactive read-only setup for the initial lab when that privilege is unacceptable. Do not silently grant it. Defender and Power Platform are excluded; Power Platform would require extra registration and permissions. No additional Graph scope is required by this Python project, which imports files rather than directly collecting Graph configuration.

Sources: [interactive permissions](https://github.com/cisagov/ScubaGear/blob/v1.8.0/docs/prerequisites/interactive.md), [noninteractive permissions](https://github.com/cisagov/ScubaGear/blob/v1.8.0/docs/prerequisites/noninteractive.md).

## Authentication and running

Use a least-privileged dedicated assessment identity. Obtain admin consent through the organization's approved process. Interactive authentication is the default. App-only authentication requires all three of AppID, CertificateThumbprint and Organization; certificates are in Cert:\CurrentUser\My for the documented workflow. Keep private keys in the certificate store and tokens out of console transcripts. The `.env.example` contains variable names only; it is a checklist, not a shell script. No dotenv loader is used.

Review the ScubaGear YAML, including cloud, organization, policies, exclusions and omissions. Preview the wrapper:

```powershell
.\scripts\invoke_scubagear.ps1 -ConfigFile .\approved.yaml `
  -OutputDirectory .\live-results -AuthorizedTenant `
  -AuthorizationReference CHANGE-123 -WhatIf
```

After the assessment owner approves that concrete scope, the same command without `-WhatIf` performs a read-only assessment. The wrapper is source-reviewed, but Windows PowerShell/ScubaGear execution was not available for testing here. It is not an authorization service and cannot verify legal ownership of the tenant. AuthorizationReference is an operator assertion recorded externally, not a secret.

Copy `samples/environment.json` to a private live profile and replace every synthetic assumption. Set mode LIVE, authorized true only with actual authorization, tenant ID and exact report TimestampZulu, actual tool/baseline versions, scope, licenses, permissions and limitations. Record per-product collection errors in `service_errors`, e.g. `{"teams":403}`. Do not relabel a synthetic file as LIVE. Keep all original ScubaGear HTML, CSV and configuration artifacts in restricted storage; this importer preserves the selected combined JSON and the profile.

```bash
m365sec --store work/live import ./live-results/ScubaReports_timestamp --profile ./private-live-profile.json
m365sec --store work/live report --output ./private-live-reports
```

The importer accepts exactly one combined ScubaResults file in a directory; unsupported versions and malformed records cannot establish PASS. Full original tenant data remains sensitive even when it contains no credentials. Never commit live results or share the demo archive after adding live evidence to it.

## GitHub Issues

Use a private, authorized sandbox repository. A fine-grained token needs repository **Issues: read and write**, scoped only to that repository. Set GITHUB_TOKEN and GITHUB_REPOSITORY in secure environment storage. First inspect `ticket_body()` output locally. The CLI requires `--provider github --publish` before any outbound writes. This was not invoked during delivery. Do not mix mock and real ticket providers in the same store.

There is no need to install a GitHub connector to run the local code, and no real ticketing account was accessed. Use one store and one writer per target repository; distributed clients in separate stores require an external lock. Ambiguous POST outcomes retain pending intent and block another POST until reconciliation; recovery steps are in `ticketing.md`.

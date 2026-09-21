# Current SCuBA research and compatibility decision

Research date: 2026-09-19. All runtime assessment demonstrations in this project are SIMULATION ONLY.

## Released software versus development documentation

The official GitHub releases API returned **v1.8.0**, published **2026-05-07**, as the latest non-prerelease. The checked main commit was `e06238f35860ccecaaec2dd5eeb7fc8742452bd4` (2026-09-16). Main's README describes v2.0.0 behavior, Security Suite, Power BI and `Install-ScubaDependencies`; those are not silently assumed to be v1.8.0 features. This project pins the released v1.8.0 contract and includes the actual release metadata and official file hashes in `docs/research/`.

**Official sources:** [CISA repository](https://github.com/cisagov/ScubaGear), [v1.8.0 release](https://github.com/cisagov/ScubaGear/releases/tag/v1.8.0), [versioned module manifest](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/ScubaGear.psd1), [main README](https://github.com/cisagov/ScubaGear/blob/main/README.md). The [CISA project landing page](https://www.cisa.gov/resources-tools/services/secure-cloud-business-applications-scuba-project) returned HTTP 403 in this environment; research therefore used CISA's own repository and versioned documentation, not third-party summaries.

## Verified official behavior

| Topic | Official v1.8.0 behavior | Implementation decision |
|---|---|---|
| Assessment engine | PowerShell collects configuration; OPA/Rego evaluates policies | Do not reproduce CISA's assessment engine; consume its combined JSON |
| Products | `aad`, `defender`, `exo`, `powerplatform`, `sharepoint`, `teams`; default omits Power Platform | Select 12 checks across aad, exo, teams and sharepoint; OneDrive is within SharePoint |
| Runtime | Windows PowerShell Desktop 5.1; module dependencies and OPA | Python lifecycle runs cross-platform; Windows wrapper is provided but not executed here |
| Installation | `Install-Module ScubaGear -RequiredVersion 1.8.0`; release dependencies use `Initialize-SCuBA` | Do not use the newer main-branch installation command |
| Outputs | Timestamped folder; HTML summary/individual reports; combined `ScubaResults_{UUID}.json`; results CSV; failing SHALL ActionPlan CSV | Preserve combined JSON as canonical source; CSV is insufficient for provenance |
| KeepIndividualJSON | Keeps provider output separately and suppresses the combined JSON | Do not pass this switch; separate-output format is intentionally unsupported |
| Authentication | Interactive delegated login; noninteractive certificate thumbprint with app ID and organization | No username/password or client-secret authentication is invented |
| Baseline identity | Legacy `Raw.baseline_version` plus revisions in IDs (`v1`, `v2`, etc.) | Record both bundle tag and per-control revision; do not call every selected control “v1” |
| NIST mapping | SP 800-53 Rev. 5 mappings constrained to FedRAMP High | Copy official mapping labels, never claim this establishes NIST compliance |
| Licensing | Tested with E3/G3 and E5/G5; some controls require Entra P2 or Defender plans | License assumptions in fixtures are explicitly unverified |
| Cloud limitations | DoD endpoints documented as untested; product-specific sovereign-cloud differences | Demo is commercial only; Teams email control is documented inapplicable for government regions |

References: [parameters](https://github.com/cisagov/ScubaGear/blob/v1.8.0/docs/configuration/parameters.md), [dependencies](https://github.com/cisagov/ScubaGear/blob/v1.8.0/docs/prerequisites/dependencies.md), [reports](https://github.com/cisagov/ScubaGear/blob/v1.8.0/docs/execution/reports.md), [JSON schema](https://github.com/cisagov/ScubaGear/blob/v1.8.0/docs/misc/tooloutputschema.md), [mappings](https://github.com/cisagov/ScubaGear/blob/v1.8.0/docs/misc/mappings.md), [assumptions](https://github.com/cisagov/ScubaGear/blob/v1.8.0/docs/misc/assumptions.md).

## Sample report findings that influenced implementation

The README's sample JSON link points at a different filename from the actual release tree. The actual inspected file is [ScubaResults_fa5589b7-d528-4f80.json](https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/Sample-Reports/ScubaResults_fa5589b7-d528-4f80.json). It is UTF-8 with a BOM and uses `Results[product][group].Controls[]`, with keys such as `Control ID`, `Result`, `OriginalResult`, `Details`, and `Criticality`. A contract test parses the unchanged official sample.

The sample does not contain every requirement listed in a baseline document. For example, EXO unified audit MS.EXO.17.1v1 appears in the baseline text but is absent from this sample; scope therefore uses the represented EXO external sender warning control MS.EXO.7.1v1. Missing controls are always unavailable, never inferred as passed.

CISA's Teams Rego explicitly returns Pass for MS.TEAMS.4.1v1 in GCC/GCC High/DoD because it is inapplicable. This project preserves the source result and reports NOT_APPLICABLE when the corresponding raw assigned-plan evidence establishes that exception. Generic `N/A` still means NOT_TESTED because the official schema says it commonly denotes a manual check.

## Interpretation boundaries

**Official:** control statements, IDs, mapping labels, authentication requirements, report structure, product scope and Teams control logic.

**Design decisions:** normalized states; Warning -> FAIL of a SHOULD recommendation; aggregate finding fingerprints; severity and priority rubric; approval state machine; 24-hour evidence/approval freshness; full scoped coverage before closure; GitHub issue marker; process lock; synthetic verification collector.

**Recommendation:** production deployment should add organizational RBAC, signed collector provenance, external audit anchoring, durable job orchestration, and staged tenant validation. None is claimed to exist in this portfolio implementation.

## Microsoft and GitHub cross-checks

[Set-CsTeamsClientConfiguration](https://learn.microsoft.com/en-us/powershell/module/microsoftteams/set-csteamsclientconfiguration?view=teams-ps) documents the boolean AllowEmailIntoChannel parameter, organization-wide effect and WhatIf support. [Get-CsTeamsClientConfiguration](https://learn.microsoft.com/en-us/powershell/module/microsoftteams/get-csteamsclientconfiguration?view=teams-ps) retrieves effective configuration; Global is its supported identity. The project uses these as a manual live runbook and models their effect only in a local fixture.

[Microsoft Graph throttling guidance](https://learn.microsoft.com/en-us/graph/throttling) documents HTTP 429 and Retry-After. The workflow client bounds retries and defers when the requested delay exceeds its per-run budget; it does not override ScubaGear's own internal API retry behavior.

[GitHub issue endpoints](https://docs.github.com/en/rest/issues/issues?apiVersion=2022-11-28) provide list/create/update operations. [GitHub REST practices](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api) inform serial requests and rate-limit handling. The adapter is mock-tested; no real issue was published and no ServiceNow integration exists.

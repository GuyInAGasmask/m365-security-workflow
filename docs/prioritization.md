# Transparent prioritization

CISA's `Criticality` is requirement strength (SHALL/SHOULD and variants), not CVSS or an official vulnerability severity. Technical severities in `controls.json` are project decisions based on the described effect. Privileged authentication weaknesses are HIGH; collaboration usability/security boundaries and some detective controls are MEDIUM. No control is rated Critical by default.

Business priority is independent:

`score = 2*impact + privilege + exposure + scope + relevance - compensating_controls`

| Factor | Range | Interpretation |
|---|---|---|
| Impact | 1-3 | Local disruption to tenant compromise/data exposure |
| Privilege | 1-3 | Ordinary collaboration to privileged administration |
| Exposure | 0-2 | Inactive/isolated to directly externally exposed |
| Scope | 1-3 | Single resource to broad tenant scope |
| Relevance | 0-2 | Inapplicable/unused to active business use |
| Compensating controls | 0-3 | None to independently evidenced mitigation |

P1 is 14 or more; P2 is 10-13; P3 is below 10. The demo uses active tenant-wide synthetic services, relevance 2, exposure 1 and no compensating-control credit. Every finding stores the factors and resulting explanation. Values are static reviewed configuration; no LLM decides severity or priority.

Before live prioritization, replace the catalog's synthetic factors and business context with reviewed organization-specific values. This first release does not expose a context-edit CLI. For a disabled feature, relevance/exposure can be zero with evidence; technical severity may remain HIGH while organizational priority falls. Risk acceptance is a documented workflow disposition, never a PASS or verified remediation. Do not lower priority based on unverified compensating controls.

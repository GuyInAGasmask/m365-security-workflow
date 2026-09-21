import json
from collections import Counter
from pathlib import Path
from dataclasses import asdict
from .models import Stage, now
from .parser import CONTROLS
from .security import safe, redact


def metrics(store):
    a=store.latest()
    if not a:
        raise ValueError('Import an assessment first')
    states=Counter(o['status'] for o in a['observations'])
    fs=store.findings()
    return dict(controls_in_scope=len(a['observations']),assessed=states['PASS']+states['FAIL'],passed=states['PASS'],failed=states['FAIL'],unable_to_assess=sum(v for k,v in states.items() if k not in ('PASS','FAIL','NOT_APPLICABLE')),not_applicable=states['NOT_APPLICABLE'],remediated=sum(f.plan.get('state')=='EXECUTED' for f in fs),verified_closed=sum(f.closure_status==Stage.CLOSED for f in fs),outstanding=sum(f.closure_status!=Stage.CLOSED for f in fs))


def report(store, output):
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    a=store.latest();m=metrics(store);fs=store.findings()
    profile=json.loads(store.read_evidence(a['profile']))
    label='ASSESSMENT MODE: '+a['mode']
    rows=['| Control | Service | Latest result | Severity | Priority | Ticket | Workflow |','|---|---|---|---|---|---|---|']
    bycontrol={f.control_id:f for f in fs}
    for o in a['observations']:
        f=bycontrol.get(o['control_id']);s=CONTROLS.get(o['control_id'],{})
        rows.append(f"| {o['control_id']} | {o['service']} | {o['status']} | {s.get('severity','Unrated')} | {f.priority if f else '-'} | {f.ticket_provider+' #'+f.ticket_id if f else '-'} | {f.closure_status if f else '-'} |")
    text=[f'# Technical security assessment\n\n{label}\n\nGenerated {now()}\n',
          '## Executive summary\n',
          f"The latest scoped assessment has {m['passed']} PASS, {m['failed']} FAIL and {m['unable_to_assess']} unavailable results. {m['verified_closed']} historical finding has verified closure; {m['outstanding']} remain open. These are synthetic configuration observations, not a measurement of a real organization. No Microsoft tenant was assessed or changed, and all demonstrated tickets are local GitHub Issues mocks.\n" if a['mode']=='SIMULATION' else 'Imported authorized tenant evidence. Live remediation and closure are not implemented.\n',
          '## Scope and limitations\n',
          f"Environment: `{safe(a['tenant_id'])}`; assessment `{a['id']}` at {a['time']}. Tool contract: ScubaGear {profile['scubagear_version']}; legacy baseline marker {profile['baseline_version']}; individual control revisions retained. Services: {', '.join(profile['enabled_services'])}. Exclusions: {', '.join(profile['excluded_services'])}.\n",
          '\n'.join('- '+safe(v) for k in ('api_limitations','licensing_limitations','assessment_limitations') for v in profile[k]),
          '\n## Methodology\n\nPreserve report bytes and profile with SHA-256 references; parse nested product/group/control JSON; normalize exact result states; assign stable fingerprints; retain historical findings; synchronize issues; bind change approval to an exact plan; require fresh reassessment and a separate configuration read before verified closure. No LLM assigns control state.\n',
          '## Latest control coverage\n\n'+'\n'.join(rows),
          '\n## Detailed tracked findings\n']
    for f in sorted(fs,key=lambda f:(f.priority,f.control_id)):
        s=CONTROLS[f.control_id]
        text += [f'### {f.control_id} - {f.title}\n',
          f"- Finding: `{f.finding_id}`\n- Requirement: {s['requirement']}\n- Source: [CISA baseline]({s['source']})\n- Official NIST mapping: {s['nist_mapping']}\n- Applicability: {s['applicability']}\n- Assessment source: imported ScubaGear JSON contract; mode {f.mode}.\n- Observed configuration: {safe(f.observed_configuration)}\n- Expected configuration: {s['requirement']}\n- Result / confidence: {f.status} / {f.confidence} within the stated mode\n- Risk: {f.technical_impact}\n- Business context: {f.business_context}\n- Resource: {f.affected_resource}; stable key `{f.resource_id}`\n- Severity / priority: {f.severity} / {f.priority}\n- Priority rationale: {f.priority_reason}\n- Owner: {f.owner}\n- Remediation: {safe(f.remediation)}\n- Rollback: {safe(f.rollback)}\n- Ticket: {f.ticket_provider} #{f.ticket_id}; remote URL: {f.ticket_url or 'none (offline mock)'}\n- Workflow: {f.closure_status}\n- Verification: {f.verification_method}\n- Evidence references: "+', '.join('`'+e['raw']['sha256']+'`' for e in f.evidence)+'\n']
        if f.closure_evidence:
            text.append('**Before / change / after / verification:**\n\n```json\n'+json.dumps({'plan':f.plan,'closure':f.closure_evidence},indent=2)+'\n```\n')
        else:
            text.append(f'**Outstanding decision:** {f.owner} to validate applicability and dependencies, prepare a rollback-tested plan, and obtain change approval. No remediation execution is claimed for this finding.\n')
    events=store.audit()
    text += ['## Failure and lifecycle evidence\n\nThe included demo exercises an HTTP 403 for Teams. Inspect this run\'s audit events for actual collection failures. No missing result is treated as passing. Complete scans must explicitly report PASS before verification can proceed. See `demo-result.json` when running the demo, and `audit-events.json`.\n',
             '## Integrity and trust limits\n\nEvidence files are content-addressed; audit events form a hash chain and SQL triggers prevent normal UPDATE/DELETE. This is tamper-evident for accidental edits, not an externally anchored immutable log. A local administrator can forge or replace the database and evidence. Approver/collector names are simulated identities, not authenticated authorization. Use a protected service identity, real RBAC and WORM storage before operational deployment.\n']
    (out/'technical-assessment.md').write_text(redact('\n'.join(text)))
    normalized=[redact(asdict(f)) for f in fs]
    (out/'normalized-findings.json').write_text(json.dumps(normalized,indent=2))
    (out/'latest-assessment.json').write_text(json.dumps(redact(a),indent=2))
    (out/'metrics.json').write_text(json.dumps(m,indent=2))
    (out/'audit-events.json').write_text(json.dumps(redact(events),indent=2))
    failed_titles=[CONTROLS[o['control_id']]['title'] for o in a['observations'] if o['status']=='FAIL' and o['control_id'] in CONTROLS]
    top='; '.join(failed_titles[:4]) or 'No explicit failed controls in this scoped assessment'
    changes='; '.join(f.title for f in fs if f.closure_status==Stage.CLOSED) or 'No verified closure recorded'
    disclaimer=('All measurements, approvals, configuration changes and independent reads are simulated. No Microsoft tenant was accessed. Demonstrated ticketing is an offline GitHub Issues mock.' if a['mode']=='SIMULATION' else 'Imported authorized tenant evidence. This project does not execute live remediation or independently verify live closure.')
    brief=f'''# Management brief

{label}

## Security posture
Latest coverage: {m['passed']} passed, {m['failed']} failed, {m['unable_to_assess']} unable to assess. This is a scoped configuration review, not a full assurance opinion.

## What we found
{top}. Severity and priority follow a transparent project rubric, not an official CISA severity score.

## What changed
Verified closure: {changes}. Execution receipts alone do not establish remediation.

## What remains
{m['outstanding']} tracked findings remain open. Service owners must review dependencies, confirm applicability and authorize changes. Incomplete checks remain distinct from passing controls.

## Business impact
The outstanding scenarios can affect authentication assurance, external data exposure and investigation visibility. Changes may interrupt sign-in or collaboration workflows and need pilot testing.

## Decisions needed
Assign accountable service owners; authorize a nonproduction assessment; verify licensing and permissions; approve pilot remediation plans with rollback. Synthetic data does not justify a license purchase.

## Key metrics
| Metric | Count |
|---|---:|
| Controls in scope / assessed | {m['controls_in_scope']} / {m['assessed']} |
| Passed / failed | {m['passed']} / {m['failed']} |
| Unable to assess / not applicable | {m['unable_to_assess']} / {m['not_applicable']} |
| Remediation executed | {m['remediated']} |
| Verified closed / outstanding | {m['verified_closed']} / {m['outstanding']} |

{disclaimer}

Evidence: normalized-findings.json, latest-assessment.json and audit-events.json. ServiceNow was not used.
'''
    (out/'management-brief.md').write_text(brief)
    return m

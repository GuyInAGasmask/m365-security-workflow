"""Explicit fixture generation; never presented as execution of ScubaGear."""
import copy
import json
import subprocess
import sys
from pathlib import Path
from .models import Environment, now, canonical, digest
from .workflow import ingest, transition
from .remediation import propose, approve, execute, CONTROL, PROPERTY
from .verification import verify
from .ticketing import sync_tickets, LocalTickets
from .http import Client, Response, ApiError


def snapshot(template, profile, label, errors=None, lab=None):
    raw, p = copy.deepcopy(template),copy.deepcopy(profile)
    t = now()
    raw['MetaData']['TimestampZulu']=t
    raw['MetaData']['ReportUUID']='simulation-'+label+'-'+digest(t)[:12]
    p['assessment_time']=t
    p['service_errors']=errors or {}
    if errors:
        for s in list(raw['Results']):
            if s.lower() in errors:
                del raw['Results'][s]
    if lab is not None:
        config=json.loads(Path(lab).read_text())
        # This single synthetic rule exercises the lifecycle, not an assessment engine.
        for group in raw['Results'].get('Teams',[]):
            for row in group['Controls']:
                if row['Control ID']==CONTROL:
                    state='Pass' if config.get(PROPERTY) is False else 'Fail'
                    row.update(Result=state,OriginalResult=state,Details=f'SIMULATION: Global {PROPERTY}={config[PROPERTY]}',OriginalDetails='Independent simulator state read')
        raw['Raw']['client_configuration']=[{'Identity':'Global',PROPERTY:config[PROPERTY]}]
    return canonical(raw).encode(),Environment(**p)


def collect(lab, assessment_id, output, collector='simulation-verifier'):
    # Separate read-only process: does not import execution receipts or trust their status.
    state=json.loads(Path(lab).read_text())
    if state.get('mode')!='SIMULATION' or type(state.get(PROPERTY)) is not bool:
        raise ValueError('Invalid simulator configuration')
    proof=dict(mode='SIMULATION',tenant_id=state['tenant_id'],control_id=CONTROL,resource_id='tenant-configuration',source='independent-lab-reader',collector=collector,assessment_id=assessment_id,captured_at=now(),configuration={PROPERTY:state[PROPERTY]},http_status=200,complete=True)
    Path(output).write_text(canonical(proof))
    return proof


def demo(store, samples):
    if store.latest():
        raise ValueError('Demo requires an empty store; use another --store directory')
    samples=Path(samples)
    template=json.loads((samples/'raw/initial.json').read_text())
    profile=json.loads((samples/'environment.json').read_text())
    lab=store.root/'lab-state.json'
    lab.write_bytes((samples/'lab-state.json').read_bytes())
    first=ingest(store,*snapshot(template,profile,'detection'))
    target=next(f for f in store.findings() if f.control_id==CONTROL)
    transition(store,target.finding_id,'TRIAGED','lab-triager')
    tickets1=sync_tickets(store,LocalTickets())
    second=ingest(store,*snapshot(template,profile,'repeat'))
    tickets2=sync_tickets(store,LocalTickets())
    first_count=len(store.findings())
    # Actual mocked HTTP failure passed to the same collector error mapping as imports.
    try:
        Client(sender=lambda *a:Response(403,None,{})).request('GET','https://graph.microsoft.com/mock')
    except ApiError as e:
        failure_code=e.status
    failed=ingest(store,*snapshot(template,profile,'403',errors={'teams':failure_code}))
    after_failure=store.get(target.finding_id)
    assert after_failure.status=='PERMISSION_DENIED' and after_failure.closure_status!='CLOSED'
    ingest(store,*snapshot(template,profile,'recovered'))
    plan=propose(store,target.finding_id,lab,'lab-engineer')
    approve(store,target.finding_id,plan['hash'],'lab-change-approver','Demonstration approval only; no tenant changes')
    preview=execute(store,target.finding_id,lab,'lab-executor',dry_run=True)
    result=execute(store,target.finding_id,lab,'lab-executor',dry_run=False)
    after=ingest(store,*snapshot(template,profile,'reassessment',lab=lab))
    proof_path=store.root/'independent-read.json'
    subprocess.run([sys.executable,'-m','m365_security.cli','collect-lab',str(lab),'--assessment-id',after['id'],'--output',str(proof_path)],check=True,capture_output=True)
    verify(store,target.finding_id,proof_path.read_bytes(),'lab-verification-reviewer')
    transition(store,target.finding_id,'CLOSED','lab-closure-reviewer')
    sync_tickets(store,LocalTickets())
    summary=dict(mode='SIMULATION',finding_id=target.finding_id,control_id=CONTROL,
                 initial_assessment=first['id'],repeat_assessment=second['id'],failure_assessment=failed['id'],final_assessment=after['id'],
                 findings_first=first_count,findings_after_repeat=len(tickets2),tickets_created_first=sum(x['created'] for x in tickets1),tickets_created_repeat=sum(x['created'] for x in tickets2),
                 failure=dict(http_status=failure_code,complete=failed['complete'],target_status=after_failure.status,target_workflow=after_failure.closure_status),
                 dry_run=preview,execution=result,final_state=store.get(target.finding_id).closure_status,
                 lifecycle=[e['action'] for e in store.audit() if e['finding_id']==target.finding_id])
    (store.root/'demo-result.json').write_text(json.dumps(summary,indent=2))
    return summary

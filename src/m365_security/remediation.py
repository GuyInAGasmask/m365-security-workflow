"""Deliberately narrow simulator. This module has no Microsoft API client."""
import json
import os
from pathlib import Path
from datetime import timedelta
from .models import Stage, Status, canonical, digest, now, timestamp

CONTROL = 'MS.TEAMS.4.1v1'
PROPERTY = 'AllowEmailIntoChannel'


def read_lab(path, tenant):
    value = json.loads(Path(path).read_text())
    if value.get('mode') != 'SIMULATION' or value.get('tenant_id') != tenant or type(value.get(PROPERTY)) is not bool:
        raise ValueError('Invalid or wrong-tenant lab state')
    return value


def propose(store, fid, lab_path, actor):
    with store.transaction():
        f = store.get(fid)
        if f.mode != 'SIMULATION' or f.control_id != CONTROL or f.closure_status != Stage.TRIAGED or f.status != Status.FAIL:
            raise ValueError('Only a triaged simulated Teams email FAIL can use this executor')
        current = read_lab(lab_path,f.tenant_id)
        if current[PROPERTY] is not True:
            raise ValueError('Lab state does not match the detected failure; reassess')
        before = store.put_evidence(canonical(current).encode())
        plan = dict(control_id=f.control_id,tenant_id=f.tenant_id,mode=f.mode,resource_id=f.resource_id,
                    property=PROPERTY,before=True,after=False,before_evidence=before,
                    baseline_assessment_id=f.assessment_id,proposed_at=now(),proposer=actor,
                    preconditions=['Commercial cloud','Teams enabled','Approved maintenance window','Inventory channel email automation'],
                    live_permissions='Teams Administrator for change; Global Reader for assessment. No permissions used in simulation.',
                    expected_effect='Users cannot email Teams channel addresses.',
                    impact='Channel email ingestion and integrations depending on it stop tenant-wide.',
                    rollback='Set-CsTeamsClientConfiguration -Identity Global -AllowEmailIntoChannel $true',
                    verification='New ScubaGear assessment and separate Get-CsTeamsClientConfiguration read')
        f.plan = {'body':plan,'hash':digest(plan),'state':'PROPOSED'}
        store.save(f)
        store.event('REMEDIATION_PROPOSED',fid,f.assessment_id,before,actor)
        return f.plan


def approve(store, fid, plan_hash, actor, reason):
    with store.transaction():
        f = store.get(fid)
        if f.closure_status != Stage.TRIAGED or not f.plan or f.plan['state'] != 'PROPOSED':
            raise ValueError('Proposal required')
        if not actor or not reason or actor == f.plan['body']['proposer']:
            raise ValueError('Distinct named approver and change reason required')
        if plan_hash != digest(f.plan['body']) or plan_hash != f.plan['hash']:
            raise ValueError('Approval must bind to the exact plan hash')
        f.plan.update(state='APPROVED',approver=actor,approved_at=now(),reason=reason)
        f.closure_status = Stage.APPROVED
        store.save(f)
        store.event('REMEDIATION_APPROVED',fid,f.assessment_id,{'plan_hash':plan_hash},actor)
        return f.plan


def execute(store, fid, lab_path, actor, dry_run=True):
    with store.transaction():
        f = store.get(fid)
        p = f.plan
        if not p or digest(p['body']) != p['hash']:
            raise ValueError('Missing or modified plan')
        if f.mode != 'SIMULATION' or f.control_id != CONTROL:
            raise ValueError('LIVE remediation is intentionally not implemented')
        if p.get('state') == 'EXECUTED':
            return {'result':'ALREADY_EXECUTED','executed_at':p['executed_at']}
        if p.get('state') != 'APPROVED' or f.closure_status != Stage.APPROVED:
            raise ValueError('Explicit approval required')
        if actor == p['approver'] or not actor:
            raise ValueError('Executor must differ from approver')
        if timestamp(now()) - timestamp(p['approved_at']) > timedelta(hours=24):
            raise ValueError('Approval expired; propose again')
        if store.latest()['id'] != p['body']['baseline_assessment_id']:
            raise ValueError('Assessment changed since proposal; re-triage')
        store.read_evidence(p['body']['before_evidence'])
        current = read_lab(lab_path,f.tenant_id)
        if current[PROPERTY] is not p['body']['before']:
            raise ValueError('Pre-change drift detected; change blocked')
        if dry_run:
            store.event('DRY_RUN',fid,f.assessment_id,{'plan_hash':p['hash']},actor)
            return {'result':'DRY_RUN','property':PROPERTY,'before':True,'after':False,'mode':'SIMULATION'}
        f.closure_status = Stage.REMEDIATION_IN_PROGRESS
        store.event('REMEDIATION_IN_PROGRESS',fid,f.assessment_id,{'plan_hash':p['hash']},actor)
        current[PROPERTY] = False
        current['last_change_at'] = now()
        tmp = Path(lab_path).with_suffix('.pending')
        tmp.write_text(canonical(current))
        os.replace(tmp,lab_path)
        # Receipt is proof of simulator execution, NEVER proof of verification.
        receipt = store.put_evidence(canonical(dict(mode='SIMULATION',source='lab-executor',plan_hash=p['hash'],executed_at=current['last_change_at'])).encode())
        p.update(state='EXECUTED',executor=actor,executed_at=current['last_change_at'],receipt=receipt)
        f.plan = p
        f.closure_status = Stage.AWAITING_VERIFICATION
        store.save(f)
        store.event('REMEDIATION_EXECUTED',fid,f.assessment_id,receipt,actor)
        return {'result':'EXECUTED','mode':'SIMULATION','verification':'NOT_PERFORMED'}

from datetime import timedelta
import json
from .models import Environment, Stage, Status, canonical, digest, now, timestamp
from .parser import parse
from .remediation import CONTROL, PROPERTY


def validate_bundle(store, f, independent_ref):
    if f.mode != 'SIMULATION':
        raise ValueError('Live closure requires an organization-authenticated collector; not implemented')
    if f.control_id != CONTROL or f.plan.get('state') != 'EXECUTED':
        raise ValueError('Supported executed plan required')
    if digest(f.plan['body']) != f.plan['hash']:
        raise ValueError('Plan integrity failure')
    a = store.latest()
    if not a or a['id'] == f.plan['body']['baseline_assessment_id'] or a['id'] != f.assessment_id:
        raise ValueError('Fresh latest reassessment required')
    # Re-parse immutable bytes; cached normalized state alone cannot close anything.
    raw = store.read_evidence(a['raw'])
    profile = Environment(**json.loads(store.read_evidence(a['profile'])))
    meta, obs, complete, issues = parse(raw,profile)
    if not complete or issues or not a['complete']:
        raise ValueError('Incomplete reassessment cannot verify closure')
    match = [o for o in obs if o.control_id == f.control_id and o.resource_id == f.resource_id]
    if len(match) != 1 or match[0].status != Status.PASS or match[0].source_result != 'Pass':
        raise ValueError('Explicit unannotated PASS required')
    executed = timestamp(f.plan['executed_at'])
    assessed = timestamp(meta['TimestampZulu'])
    if assessed <= executed:
        raise ValueError('Reassessment predates execution')
    proof = json.loads(store.read_evidence(independent_ref))
    checks = dict(mode=f.mode,tenant_id=f.tenant_id,control_id=f.control_id,resource_id=f.resource_id,
                  source='independent-lab-reader',assessment_id=a['id'])
    if any(proof.get(k) != v for k,v in checks.items()):
        raise ValueError('Verification source/tenant/mode/control/resource/assessment mismatch')
    if proof.get('collector') in (f.plan['executor'], f.plan['approver'], '') or not proof.get('collector'):
        raise ValueError('Distinct verification collector required')
    if proof.get('configuration',{}).get(PROPERTY) is not False:
        raise ValueError('Independent configuration does not match expected boolean false')
    if proof.get('http_status') != 200 or proof.get('complete') is not True:
        raise ValueError('Incomplete independent read')
    captured = timestamp(proof['captured_at'])
    current = timestamp(now())
    if captured < assessed or captured <= executed or captured > current or assessed > current:
        raise ValueError('Invalid verification evidence order')
    if current - captured > timedelta(hours=24) or current - assessed > timedelta(hours=24):
        raise ValueError('Stale verification evidence')
    store.read_evidence(f.plan['body']['before_evidence'])
    store.read_evidence(f.plan['receipt'])
    store.audit()
    return dict(before=f.plan['body']['before_evidence'],after=independent_ref,
                execution=f.plan['receipt'],reassessment=a['raw'],assessment_id=a['id'],
                before_assessment_id=f.plan['body']['baseline_assessment_id'],verified_at=now(),
                mode=f.mode,verification_source=proof['source'])


def verify(store, fid, independent_bytes, actor):
    with store.transaction():
        f = store.get(fid)
        if f.closure_status != Stage.AWAITING_VERIFICATION:
            raise ValueError('Finding is not awaiting verification')
        ref = store.put_evidence(independent_bytes)
        f.closure_evidence = validate_bundle(store,f,ref)
        f.closure_status = Stage.VERIFIED
        store.save(f)
        store.event('VERIFIED',fid,f.assessment_id,f.closure_evidence,actor)
        return f


def validate_closure(store, f):
    if not f.closure_evidence or f.closure_status != Stage.VERIFIED:
        raise ValueError('Verified evidence required')
    validate_bundle(store,f,f.closure_evidence['after'])

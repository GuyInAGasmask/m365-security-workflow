from dataclasses import asdict
import json
from .models import Environment, Finding, Status, Stage, fingerprint, canonical, digest, now, timestamp
from .parser import parse, CONTROLS


def priority(spec):
    score = 2*spec['impact'] + spec['privilege'] + spec['exposure'] + spec['scope'] + spec['relevance'] - spec['compensating_controls']
    label = 'P1' if score >= 14 else 'P2' if score >= 10 else 'P3'
    reason = f"score={score}; 2*impact({spec['impact']}) + privilege({spec['privilege']}) + exposure({spec['exposure']}) + scope({spec['scope']}) + relevance({spec['relevance']}) - compensating({spec['compensating_controls']}); project rubric, not CISA severity"
    return label,reason


def ingest(store, raw, env: Environment):
    meta, obs, complete, issues = parse(raw,env)
    ref = store.put_evidence(raw)
    profile_ref = store.put_evidence(canonical(asdict(env)).encode())
    aid = meta.get('ReportUUID') if isinstance(meta,dict) else None
    if not isinstance(aid,str) or not aid:
        aid = 'invalid-'+ref['sha256'][:24]
    with store.transaction():
        existing_env = store.db.execute('SELECT data FROM environment').fetchone()
        identity = {'tenant_id':env.tenant_id.lower(),'mode':env.mode,'scope':sorted(env.scope)}
        if existing_env and json.loads(existing_env['data']) != identity:
            raise ValueError('Use a separate store for another tenant, mode, or scope')
        store.db.execute('INSERT OR IGNORE INTO environment VALUES(1,?)',(canonical(identity),))
        existing = store.db.execute('SELECT data FROM assessments WHERE id=?',(aid,)).fetchone()
        if existing:
            old = json.loads(existing['data'])
            if old['raw'] != ref or old['profile'] != profile_ref:
                raise ValueError('Assessment ID reused with different evidence')
            return old
        latest = store.latest()
        if latest and timestamp(env.assessment_time) <= timestamp(latest['time']):
            raise ValueError('Out-of-order assessment; use an archive store')
        assessment = dict(id=aid,time=env.assessment_time,mode=env.mode,tenant_id=env.tenant_id,
                          complete=complete,issues=issues,observations=[asdict(o) for o in obs],raw=ref,profile=profile_ref)
        store.db.execute('INSERT INTO assessments VALUES(?,?,?)',(aid,env.assessment_time,canonical(assessment)))
        for o in obs:
            fid = fingerprint(o.control_id,env.tenant_id,o.resource_id)
            row = store.db.execute('SELECT data FROM findings WHERE id=?',(fid,)).fetchone()
            evidence = dict(assessment_id=aid,observed_at=env.assessment_time,raw=ref,status=o.status,control_id=o.control_id)
            if row:
                f = Finding(**json.loads(row['data']))
                f.status, f.confidence, f.last_seen, f.assessment_id = o.status,o.confidence,env.assessment_time,aid
                f.observed_configuration = o.details
                f.evidence.append(evidence)
                if o.status == Status.FAIL and f.closure_status in (Stage.CLOSED,Stage.VERIFIED):
                    f.closure_status, f.closure_evidence, f.plan = Stage.NEW,{},{}
                    store.event('REOPENED',fid,aid,evidence)
                elif o.status != Status.PASS and f.closure_status == Stage.VERIFIED:
                    f.closure_status, f.closure_evidence = Stage.AWAITING_VERIFICATION,{}
                store.save(f)
                store.event('REASSESSED',fid,aid,evidence,result=o.status)
            elif o.status == Status.FAIL:
                s = CONTROLS[o.control_id]
                pr,reason = priority(s)
                f = Finding(fid,fid,env.tenant_id,env.mode,o.control_id,s['title'],o.service,s['baseline_version'],s['severity'],o.status,env.assessment_time,env.assessment_time,aid,'Tenant configuration (aggregate)',o.resource_id,[evidence],s['requirement'],o.details,'Synthetic commercial collaboration tenant; tenant-wide scope. Live business context must be reviewed.',s['risk'],s['owner'],pr,reason,s['remediation'],s['rollback'],'Fresh ScubaGear PASS plus independent configuration read; see verification contract.',o.confidence)
                store.save(f)
                store.event('DETECTED',fid,aid,evidence,result=o.status)
        store.event('ASSESSMENT_IMPORTED',assessment_id=aid,evidence=ref,result='COMPLETE' if complete else 'INCOMPLETE')
    return assessment


def transition(store, fid, target, actor, reason='', evidence=None):
    target = Stage(target)
    if not actor.strip():
        raise ValueError('Actor required')
    with store.transaction():
        f = store.get(fid)
        allowed = {Stage.NEW:{Stage.TRIAGED},Stage.TRIAGED:{Stage.BLOCKED,Stage.RISK_ACCEPTED,Stage.NOT_APPLICABLE,Stage.FALSE_POSITIVE},Stage.BLOCKED:{Stage.TRIAGED},Stage.RISK_ACCEPTED:{Stage.TRIAGED},Stage.NOT_APPLICABLE:{Stage.TRIAGED},Stage.FALSE_POSITIVE:{Stage.TRIAGED},Stage.VERIFIED:{Stage.CLOSED}}
        if target not in allowed.get(Stage(f.closure_status),set()):
            raise ValueError('Transition requires the dedicated proposal/approval/execution/verification command')
        if target in (Stage.RISK_ACCEPTED,Stage.NOT_APPLICABLE,Stage.FALSE_POSITIVE,Stage.BLOCKED) and (not reason or not evidence):
            raise ValueError('Disposition requires reason and evidence reference')
        if evidence:
            store.read_evidence(evidence)
        if target == Stage.CLOSED:
            from .verification import validate_closure
            validate_closure(store,f)
        f.closure_status = target
        store.save(f)
        store.event(target,fid,f.assessment_id,evidence or f.closure_evidence,actor,result=reason or 'OK')
    return f

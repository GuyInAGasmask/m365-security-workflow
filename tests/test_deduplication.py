import json
import pytest
from m365_security.workflow import ingest
from m365_security.simulation import snapshot
from m365_security.ticketing import sync_tickets, LocalTickets
from m365_security.models import Environment


def test_three_assessments_one_ticket_each(store,inputs):
    counts=[]
    for i in range(3):
        ingest(store,*snapshot(*inputs,str(i)))
        counts.append(sum(r['created'] for r in sync_tickets(store,LocalTickets())))
    assert counts==[7,0,0]
    assert len(store.findings())==7
    assert all(len(f.evidence)==3 for f in store.findings())
    assert store.db.execute('SELECT count(*) FROM tickets').fetchone()[0]==7


def test_identical_import_no_side_effect(store,inputs):
    raw,env=snapshot(*inputs,'same')
    first=ingest(store,raw,env);events=len(store.audit())
    assert ingest(store,raw,env)==first and len(store.audit())==events
    changed=json.loads(raw);changed['Raw']['changed']=True
    with pytest.raises(ValueError):ingest(store,json.dumps(changed).encode(),env)


def test_incomplete_absence_does_not_close(store,inputs,loaded):
    ingest(store,*snapshot(*inputs,'absent',errors={'teams':403}))
    f=store.get(loaded.finding_id)
    assert f.status=='PERMISSION_DENIED' and f.closure_status=='NEW'
    assert len(f.evidence)==2


def test_stale_assessment_rejected(store,inputs):
    first=snapshot(*inputs,'one');ingest(store,*first)
    second=snapshot(*inputs,'two');ingest(store,*second)
    d=json.loads(first[0]);d['MetaData']['ReportUUID']='stale-unique'
    with pytest.raises(ValueError):ingest(store,json.dumps(d).encode(),first[1])


def test_modes_cannot_mix(store,inputs,loaded):
    raw,env=snapshot(*inputs,'live');env.mode='LIVE';env.authorized=True
    with pytest.raises(ValueError):ingest(store,raw,env)


def test_live_profile_requires_authorization(inputs):
    p=inputs[1];p['mode']='LIVE'
    with pytest.raises(ValueError):Environment(**p)

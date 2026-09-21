import copy
import json
import pytest
from m365_security.models import canonical
from m365_security.workflow import ingest,transition
from m365_security.simulation import snapshot,collect,demo
from m365_security.remediation import propose,approve,execute
from m365_security.verification import verify
from conftest import ROOT


def after(store,inputs,executed,tmp_path):
    fid,lab=executed
    a=ingest(store,*snapshot(*inputs,'after',lab=lab))
    proof=collect(lab,a['id'],tmp_path/'proof.json','separate-reader')
    return fid,proof


def test_verified_closure(store,inputs,executed,tmp_path):
    fid,proof=after(store,inputs,executed,tmp_path)
    assert store.get(fid).closure_status=='AWAITING_VERIFICATION'
    verify(store,fid,canonical(proof).encode(),'reviewer')
    assert store.get(fid).closure_status=='VERIFIED'
    transition(store,fid,'CLOSED','reviewer')
    assert store.get(fid).closure_status=='CLOSED'

@pytest.mark.parametrize('key,value',[
('mode','LIVE'),('tenant_id','wrong'),('control_id','MS.AAD.1.1v1'),('resource_id','other'),
('source','lab-executor'),('collector','executor'),('assessment_id','old'),('complete',False),('http_status',403),
('captured_at','2020-01-01T00:00:00Z'),('captured_at','2099-01-01T00:00:00Z'),('configuration',{'AllowEmailIntoChannel':True}),('configuration',{'AllowEmailIntoChannel':'false'}),('configuration',{})])
def test_reject_bad_independent_evidence(store,inputs,executed,tmp_path,key,value):
    fid,proof=after(store,inputs,executed,tmp_path);proof[key]=value
    with pytest.raises(ValueError):verify(store,fid,canonical(proof).encode(),'reviewer')
    assert store.get(fid).closure_status=='AWAITING_VERIFICATION'


def test_execution_success_cannot_verify(store,executed):
    fid,lab=executed
    with pytest.raises(ValueError):verify(store,fid,b'{"success":true}','reviewer')
    with pytest.raises(ValueError):transition(store,fid,'CLOSED','reviewer')


def test_incomplete_after_execution_cannot_verify(store,inputs,executed,tmp_path):
    fid,lab=executed;a=ingest(store,*snapshot(*inputs,'incomplete',errors={'exo':500},lab=lab))
    proof=collect(lab,a['id'],tmp_path/'p.json','reader')
    with pytest.raises(ValueError):verify(store,fid,canonical(proof).encode(),'reviewer')


def test_tampering_blocks_closure(store,inputs,executed,tmp_path):
    fid,proof=after(store,inputs,executed,tmp_path)
    verify(store,fid,canonical(proof).encode(),'reviewer')
    f=store.get(fid);p=store.root/f.closure_evidence['after']['path'];p.write_text('{}')
    with pytest.raises(ValueError):transition(store,fid,'CLOSED','reviewer')


def test_failure_between_verify_and_close(store,inputs,executed,tmp_path):
    fid,proof=after(store,inputs,executed,tmp_path);verify(store,fid,canonical(proof).encode(),'reviewer')
    ingest(store,*snapshot(*inputs,'failed',errors={'teams':403}))
    with pytest.raises(ValueError):transition(store,fid,'CLOSED','reviewer')


def test_regression_reopens_existing_finding(store,inputs,executed,tmp_path):
    fid,proof=after(store,inputs,executed,tmp_path);verify(store,fid,canonical(proof).encode(),'reviewer');transition(store,fid,'CLOSED','reviewer')
    ingest(store,*snapshot(*inputs,'regression'))
    assert store.get(fid).closure_status=='NEW' and not store.get(fid).closure_evidence
    assert len(store.findings())==7


def test_unapproved_execution_and_hash_binding(store,loaded,tmp_path):
    with pytest.raises(ValueError):execute(store,loaded.finding_id,'unused','executor',False)
    lab=tmp_path/'lab.json';lab.write_bytes((ROOT/'samples/lab-state.json').read_bytes())
    transition(store,loaded.finding_id,'TRIAGED','triager');p=propose(store,loaded.finding_id,lab,'engineer')
    with pytest.raises(ValueError):approve(store,loaded.finding_id,'wrong','approver','reason')
    with pytest.raises(ValueError):approve(store,loaded.finding_id,p['hash'],'engineer','reason')
    with pytest.raises(ValueError):execute(store,loaded.finding_id,lab,'executor',False)
    approve(store,loaded.finding_id,p['hash'],'approver','reason')
    before=lab.read_bytes();result=execute(store,loaded.finding_id,lab,'executor')
    assert result['result']=='DRY_RUN' and lab.read_bytes()==before


def test_execution_idempotent(store,executed):
    fid,lab=executed;before=lab.read_bytes()
    assert execute(store,fid,lab,'executor',False)['result']=='ALREADY_EXECUTED'
    assert lab.read_bytes()==before


def test_full_demo(store):
    result=demo(store,ROOT/'samples')
    assert result['final_state']=='CLOSED' and result['tickets_created_repeat']==0
    assert result['failure']['target_status']=='PERMISSION_DENIED'


def test_prechange_drift_is_blocked(store,loaded,tmp_path):
    lab=tmp_path/'lab.json';lab.write_bytes((ROOT/'samples/lab-state.json').read_bytes())
    transition(store,loaded.finding_id,'TRIAGED','triager')
    p=propose(store,loaded.finding_id,lab,'engineer');approve(store,loaded.finding_id,p['hash'],'approver','reason')
    d=json.loads(lab.read_text());d['AllowEmailIntoChannel']=False;lab.write_text(json.dumps(d))
    with pytest.raises(ValueError):execute(store,loaded.finding_id,lab,'executor',False)
    assert store.get(loaded.finding_id).plan['state']=='APPROVED'


def test_modified_plan_rejected_at_verification(store,inputs,executed,tmp_path):
    fid,proof=after(store,inputs,executed,tmp_path);f=store.get(fid)
    f.plan['body']['after']=True;store.save(f)
    with pytest.raises(ValueError):verify(store,fid,canonical(proof).encode(),'reviewer')

import copy
import json
import pytest
from m365_security.models import Environment, Status, fingerprint
from m365_security.parser import parse, MAPPING
from conftest import ROOT


def getrow(doc,cid='MS.TEAMS.4.1v1'):
    return next(row for groups in doc['Results'].values() for g in groups for row in g['Controls'] if row['Control ID']==cid)


def test_valid_bom_and_evidence_preserved(inputs):
    d,p=inputs
    _,obs,complete,_=parse(b'\xef\xbb\xbf'+json.dumps(d).encode(),Environment(**p))
    assert complete and len(obs)==12
    o=next(o for o in obs if o.control_id=='MS.TEAMS.4.1v1')
    assert o.evidence==getrow(d) and o.status==Status.FAIL


def test_actual_official_sample_contract():
    path=ROOT/'docs/research/upstream-v1.8.0/PowerShell/ScubaGear/Sample-Reports/ScubaResults_fa5589b7-d528-4f80.json'
    raw=path.read_bytes();d=json.loads(raw.decode('utf-8-sig'))
    p=json.loads((ROOT/'samples/environment.json').read_text())
    p.update(tenant_id=d['MetaData']['TenantId'],assessment_time=d['MetaData']['TimestampZulu'])
    _,obs,_,issues=parse(raw,Environment(**p))
    assert not issues and len(obs)==12
    assert all(o.evidence.get('Control ID')==o.control_id for o in obs)

@pytest.mark.parametrize('source,expected',list(MAPPING.items())+[('Not applicable',Status.INSUFFICIENT_DATA)])
def test_exact_result_mapping(inputs,source,expected):
    d,p=inputs;r=getrow(d);r.update(Result=source,OriginalResult=source)
    _,obs,_,_=parse(json.dumps(d).encode(),Environment(**p))
    assert next(o.status for o in obs if o.control_id==r['Control ID'])==expected

@pytest.mark.parametrize('missing',['Result','Details','Requirement','Criticality'])
def test_missing_fields_are_unavailable(inputs,missing):
    d,p=inputs;del getrow(d)[missing]
    _,obs,complete,_=parse(json.dumps(d).encode(),Environment(**p))
    assert not complete
    assert next(o for o in obs if o.control_id=='MS.TEAMS.4.1v1').status==Status.INSUFFICIENT_DATA

@pytest.mark.parametrize('raw',[b'{',b'[]',b'null',b'\xff',b'{"MetaData":null}'])
def test_malformed_never_passes(inputs,raw):
    _,obs,complete,_=parse(raw,Environment(**inputs[1]))
    assert not complete and all(o.status==Status.ERROR for o in obs)


def test_unsupported_control(inputs):
    d,p=inputs;p['scope'].append('MS.UNSUPPORTED.1.1v1')
    _,obs,complete,_=parse(json.dumps(d).encode(),Environment(**p))
    assert not complete and obs[-1].status==Status.UNSUPPORTED


def test_duplicate_and_conflicting_pass_rejected(inputs):
    d,p=inputs;r=getrow(d);r.update(Result='Pass',OriginalResult='Fail')
    _,obs,complete,_=parse(json.dumps(d).encode(),Environment(**p))
    assert not complete and next(o for o in obs if o.control_id==r['Control ID']).status==Status.INSUFFICIENT_DATA
    d['Results']['Teams'][0]['Controls'].append(copy.deepcopy(r))
    _,obs,complete,_=parse(json.dumps(d).encode(),Environment(**p))
    assert not complete and next(o for o in obs if o.control_id==r['Control ID']).status==Status.ERROR


def test_fingerprint_stability_and_isolation():
    assert fingerprint('MS.TEAMS.4.1v1','TENANT','tenant-configuration')==fingerprint('MS.TEAMS.4.1v1','tenant','tenant-configuration')
    assert fingerprint('a','b|c','d')!=fingerprint('a|b','c','d')
    assert fingerprint('a','tenant1','r')!=fingerprint('a','tenant2','r')

@pytest.mark.parametrize('field,value',[('ToolVersion','99.0'),('TenantId','another-tenant'),('TimestampZulu','invalid')])
def test_metadata_mismatch(inputs,field,value):
    d,p=inputs;d['MetaData'][field]=value
    _,obs,complete,_=parse(json.dumps(d).encode(),Environment(**p))
    assert not complete and not any(o.status in (Status.PASS,Status.FAIL) for o in obs)


def test_documented_teams_government_exception(inputs):
    d,p=inputs;r=getrow(d);r.update(Result='Pass',OriginalResult='Pass')
    d['Raw']['teams_tenant_info']=[{'AssignedPlan':['TEAMS_GCCHIGH']}]
    _,obs,_,_=parse(json.dumps(d).encode(),Environment(**p))
    assert next(o for o in obs if o.control_id=='MS.TEAMS.4.1v1').status==Status.NOT_APPLICABLE

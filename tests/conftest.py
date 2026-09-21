import json
from pathlib import Path
import pytest
from m365_security.store import Store
from m365_security.simulation import snapshot
from m365_security.workflow import ingest, transition
from m365_security.remediation import CONTROL, propose, approve, execute

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def store(tmp_path):
    s=Store(tmp_path/'store')
    yield s
    s.db.close()

@pytest.fixture
def inputs():
    return (json.loads((ROOT/'samples/raw/initial.json').read_text()),json.loads((ROOT/'samples/environment.json').read_text()))

@pytest.fixture
def loaded(store,inputs):
    ingest(store,*snapshot(*inputs,'initial'))
    return next(f for f in store.findings() if f.control_id==CONTROL)

@pytest.fixture
def executed(store,inputs,loaded,tmp_path):
    lab=tmp_path/'lab.json';lab.write_bytes((ROOT/'samples/lab-state.json').read_bytes())
    transition(store,loaded.finding_id,'TRIAGED','triager')
    plan=propose(store,loaded.finding_id,lab,'engineer')
    approve(store,loaded.finding_id,plan['hash'],'approver','test lab change')
    execute(store,loaded.finding_id,lab,'executor',dry_run=False)
    return loaded.finding_id,lab

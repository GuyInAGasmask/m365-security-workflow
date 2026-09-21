import json
import sqlite3
import pytest
from m365_security.reporting import report
from m365_security.simulation import demo
from m365_security.cli import process_lock
from conftest import ROOT


def test_audit_append_only(store,loaded):
    assert store.audit()
    with pytest.raises(sqlite3.IntegrityError):store.db.execute('DELETE FROM events')
    with pytest.raises(sqlite3.IntegrityError):store.db.execute("UPDATE events SET hash='bad'")


def test_report_metrics_reconcile(store,tmp_path):
    demo(store,ROOT/'samples');m=report(store,tmp_path/'reports')
    assert m==dict(controls_in_scope=12,assessed=12,passed=6,failed=6,unable_to_assess=0,not_applicable=0,remediated=1,verified_closed=1,outstanding=6)
    assert 'ASSESSMENT MODE: SIMULATION' in (tmp_path/'reports/technical-assessment.md').read_text()
    assert len(json.loads((tmp_path/'reports/normalized-findings.json').read_text()))==7


def test_process_lock_prevents_concurrent_writers(tmp_path):
    with process_lock(tmp_path):
        with pytest.raises(ValueError):
            with process_lock(tmp_path):pass
    assert not (tmp_path/'writer.lock').exists()


def test_export_redacts_sensitive_observations(store,loaded,tmp_path):
    loaded.observed_configuration='client_secret=example-secret access_token=example-token'
    store.save(loaded)
    report(store,tmp_path/'report')
    for name in ['normalized-findings.json','technical-assessment.md']:
        text=(tmp_path/'report'/name).read_text()
        assert 'example-secret' not in text and 'example-token' not in text

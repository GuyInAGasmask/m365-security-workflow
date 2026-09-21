#!/usr/bin/env python3
"""Export only a SIMULATION store as portable evidence for portfolio review."""
import argparse
import json
import shutil
from pathlib import Path
from m365_security.store import Store
from m365_security.models import digest
from m365_security.security import redact

p=argparse.ArgumentParser();p.add_argument('--store',required=True);p.add_argument('--output',default='reports');a=p.parse_args()
s=Store(a.store)
try:
    if not s.latest() or s.latest()['mode']!='SIMULATION':
        raise SystemExit('This public snapshot helper only exports SIMULATION stores')
    out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    s.audit()
    assessments=[json.loads(r['data']) for r in s.db.execute('SELECT data FROM assessments ORDER BY time')]
    issues=[dict(provider=r['provider'],fingerprint=r['fingerprint'],**json.loads(r['data'])) for r in s.db.execute('SELECT * FROM tickets ORDER BY fingerprint')]
    for name,data in [('assessment-history.json',assessments),('issues.json',issues)]:
        (out/name).write_text(json.dumps(redact(data),indent=2))
    for artifact in s.evidence.glob('*.json'):
        if digest(artifact.read_bytes())!=artifact.stem:
            raise SystemExit('Evidence hash mismatch')
    shutil.copytree(s.evidence,out/'evidence',dirs_exist_ok=True)
    shutil.copy(s.root/'demo-result.json',out/'demo-result.json')
    print(json.dumps({'assessments':len(assessments),'issues':len(issues),'evidence_artifacts':len(list(s.evidence.glob('*.json')))}))
finally:
    s.db.close()

import json
import sqlite3
from pathlib import Path
from contextlib import contextmanager
from .models import canonical, digest, now, Finding

class Store:
    def __init__(self, directory):
        self.root = Path(directory)
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.evidence = self.root/'evidence'
        self.evidence.mkdir(exist_ok=True, mode=0o700)
        self.db = sqlite3.connect(self.root/'workflow.sqlite', timeout=30, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS environment (id INTEGER PRIMARY KEY CHECK(id=1), data TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS assessments (id TEXT PRIMARY KEY, time TEXT NOT NULL, data TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS findings (id TEXT PRIMARY KEY, data TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS tickets (fingerprint TEXT PRIMARY KEY, provider TEXT, data TEXT);
        CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT NOT NULL, previous TEXT NOT NULL, hash TEXT NOT NULL);
        CREATE TRIGGER IF NOT EXISTS no_event_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'append-only'); END;
        CREATE TRIGGER IF NOT EXISTS no_event_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'append-only'); END;
        ''')

    @contextmanager
    def transaction(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def put_evidence(self, raw):
        sha = digest(raw)
        p = self.evidence/(sha+'.json')
        if p.exists():
            if digest(p.read_bytes()) != sha:
                raise ValueError('Evidence tampering detected')
        else:
            with p.open('xb') as f:
                f.write(raw)
            p.chmod(0o600)
        return {'sha256':sha, 'path':'evidence/'+p.name}

    def read_evidence(self, ref):
        sha = ref['sha256']
        if len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha):
            raise ValueError('Invalid evidence reference')
        b = (self.evidence/(sha+'.json')).read_bytes()
        if digest(b) != sha:
            raise ValueError('Evidence integrity failure')
        return b

    def event(self, action, finding_id='', assessment_id='', evidence=None, actor='pipeline', result='OK'):
        previous = self.db.execute('SELECT hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        prev = previous['hash'] if previous else '0'*64
        data = dict(actor=actor, action=action, timestamp=now(), finding_id=finding_id,
                    assessment_id=assessment_id, evidence_reference=evidence or {}, result=result)
        h = digest({'previous':prev, 'event':data})
        self.db.execute('INSERT INTO events(data,previous,hash) VALUES(?,?,?)',(canonical(data),prev,h))

    def audit(self):
        previous = '0'*64
        events = []
        for row in self.db.execute('SELECT * FROM events ORDER BY seq'):
            data = json.loads(row['data'])
            if row['previous'] != previous or row['hash'] != digest({'previous':previous,'event':data}):
                raise ValueError('Audit chain broken')
            previous = row['hash']
            events.append(dict(sequence=row['seq'],**data,previous_hash=row['previous'],hash=previous))
        return events

    def findings(self):
        return [Finding(**json.loads(r['data'])) for r in self.db.execute('SELECT data FROM findings ORDER BY id')]

    def get(self, fid):
        r = self.db.execute('SELECT data FROM findings WHERE id=?',(fid,)).fetchone()
        if r is None:
            raise ValueError('Finding not found; use full fingerprint')
        return Finding(**json.loads(r['data']))

    def save(self, finding):
        self.db.execute('INSERT INTO findings VALUES(?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data',
                        (finding.finding_id,canonical(finding.to_dict())))

    def latest(self):
        r = self.db.execute('SELECT data FROM assessments ORDER BY time DESC, rowid DESC LIMIT 1').fetchone()
        return json.loads(r['data']) if r else None

    def assessment(self, aid):
        r = self.db.execute('SELECT data FROM assessments WHERE id=?',(aid,)).fetchone()
        if r is None:
            raise ValueError('Assessment not found')
        return json.loads(r['data'])

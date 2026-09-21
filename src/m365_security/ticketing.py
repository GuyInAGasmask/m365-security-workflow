import json
import re
from .models import canonical, Stage
from .http import Client, ApiError
from .security import safe


def ticket_body(f):
    # Strict allowlist. No raw details, resource names, tenant IDs, or arbitrary API bodies.
    fields = {
        'Finding ID':f.finding_id,'SCuBA control ID':f.control_id,'Service':f.service,
        'Severity':f.severity,'Priority':f.priority,'Affected resource':f.affected_resource,
        'Detection date':f.first_seen,'Expected state':f.expected_configuration,
        'Observed state':f.status,'Security consequence':f.technical_impact,
        'Recommended remediation':f.remediation,'Rollback considerations':f.rollback,
        'Verification procedure':f.verification_method,'Assessment ID':f.assessment_id,
        'Workflow state':f.closure_status,
        'Evidence':'; '.join(x['raw']['sha256'] for x in f.evidence[-3:]),
        'Evidence access':'Authorized reviewer must open the private evidence store; raw tenant output is not published.',
    }
    return f'ASSESSMENT MODE: {f.mode}\n\n<!-- m365sec:{f.fingerprint} -->\n\n'+'\n'.join(f'**{k}:** {safe(v)}  ' for k,v in fields.items())


class LocalTickets:
    """Offline mock of issue upsert. Does not claim an actual GitHub ticket exists."""
    name = 'github-mock'
    def sync(self, store, f):
        old = store.db.execute('SELECT data FROM tickets WHERE fingerprint=?',(f.fingerprint,)).fetchone()
        item = json.loads(old['data']) if old else {'number':store.db.execute('SELECT count(*) FROM tickets').fetchone()[0]+1}
        item.update(body=ticket_body(f),title=f'[SIMULATION] {f.control_id} {f.title}',state='closed' if f.closure_status==Stage.CLOSED else 'open',html_url='')
        store.db.execute('INSERT INTO tickets VALUES(?,?,?) ON CONFLICT(fingerprint) DO UPDATE SET data=excluded.data',(f.fingerprint,self.name,canonical(item)))
        return item, not bool(old)


class GitHubIssues:
    name = 'github'
    def __init__(self,repository,token,client=None):
        if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repository) or not token:
            raise ValueError('Explicit owner/repo and token required')
        self.base = 'https://api.github.com/repos/'+repository
        self.headers = {'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Content-Type':'application/json'}
        self.client = client or Client()

    def find(self, fingerprint):
        matches=[]
        for page in range(1,101):
            r=self.client.request('GET',f'{self.base}/issues?state=all&per_page=100&page={page}',self.headers)
            if not isinstance(r.data,list):
                raise ApiError('malformed-issues-list')
            matches += [x for x in r.data if 'pull_request' not in x and f'<!-- m365sec:{fingerprint} -->' in (x.get('body') or '')]
            if len(r.data)<100:
                break
        else:
            raise ApiError('pagination-limit')
        if len(matches)>1:
            raise ApiError('duplicate-remote-fingerprints')
        return matches[0] if matches else None

    def sync(self,store,f):
        old=self.find(f.fingerprint) # Reconcile open AND closed issues; reopen recurrence.
        pending=store.db.execute('SELECT data FROM tickets WHERE fingerprint=?',(f.fingerprint,)).fetchone()
        prior=json.loads(pending['data']) if pending else {}
        payload={'title':f'[{f.mode}] {f.control_id} {f.title}', 'body':ticket_body(f), 'state':'closed' if f.closure_status==Stage.CLOSED else 'open'}
        if old:
            r=self.client.request('PATCH',f"{self.base}/issues/{old['number']}",self.headers,payload)
            created=False
        else:
            if prior.get('pending_create'):
                raise ApiError('unresolved-create; reconcile remotely before retry')
            # Durable intent BEFORE POST; transaction is committed even if the request outcome is unknown.
            store.db.execute('INSERT INTO tickets VALUES(?,?,?) ON CONFLICT(fingerprint) DO UPDATE SET data=excluded.data',
                             (f.fingerprint,self.name,canonical({'pending_create':True})))
            create_payload={k:v for k,v in payload.items() if k!='state'}
            r=self.client.request('POST',self.base+'/issues',self.headers,create_payload)
            created=True
        if not isinstance(r.data,dict) or type(r.data.get('number')) is not int:
            raise ApiError('malformed-issue',ambiguous=created)
        item=r.data
        if created and payload['state']=='closed':
            item=self.client.request('PATCH',f"{self.base}/issues/{item['number']}",self.headers,{'state':'closed'}).data
        store.db.execute('INSERT INTO tickets VALUES(?,?,?) ON CONFLICT(fingerprint) DO UPDATE SET data=excluded.data',(f.fingerprint,self.name,canonical(item)))
        return item,created


def sync_tickets(store, provider):
    # Single writer required for remote synchronization; see CLI's process lock.
    results=[]
    for f in store.findings():
        if f.ticket_provider and f.ticket_provider != provider.name:
            raise ValueError('Use separate store for a different ticket provider')
        item,created=provider.sync(store,f)
        with store.transaction():
            f.ticket_provider=provider.name
            f.ticket_id=str(item['number'])
            f.ticket_url=item.get('html_url','')
            store.save(f)
            store.event('TICKET_CREATED' if created else 'TICKET_UPDATED',f.finding_id,f.assessment_id,{'provider':provider.name,'ticket_id':f.ticket_id},result=item.get('state','open'))
        results.append({'finding_id':f.finding_id,'ticket_id':f.ticket_id,'created':created,'state':item.get('state','open')})
    return results

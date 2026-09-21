import json
import pytest
from m365_security.ticketing import GitHubIssues,LocalTickets,sync_tickets,ticket_body
from m365_security.http import Client,Response,ApiError
from m365_security.security import safe

class FakeGitHub:
    def __init__(self):self.issues=[];self.calls=[];self.ambiguous=False
    def __call__(self,method,url,headers,payload):
        self.calls.append(method)
        if method=='GET':return Response(200,list(self.issues),{})
        if method=='POST':
            item=dict(number=len(self.issues)+1,state='open',html_url='https://github.com/example/lab/issues/1',**payload)
            if self.ambiguous:raise ApiError('timeout',ambiguous=True)
            self.issues.append(item);return Response(201,item,{})
        item=self.issues[int(url.rsplit('/',1)[1])-1];item.update(payload);return Response(200,item,{})


def test_remote_adapter_idempotent_mocked(store,loaded):
    fake=FakeGitHub();adapter=GitHubIssues('example/lab','test-credential-not-real',Client(fake,lambda x:None))
    sync_tickets(store,adapter);sync_tickets(store,adapter)
    assert fake.calls.count('POST')==7 and fake.calls.count('PATCH')==7
    assert len(fake.issues)==7


def test_ambiguous_create_cannot_duplicate(store,loaded):
    fake=FakeGitHub();fake.ambiguous=True
    adapter=GitHubIssues('example/lab','test',Client(fake,lambda x:None))
    with pytest.raises(ApiError):adapter.sync(store,loaded)
    with pytest.raises(ApiError):adapter.sync(store,loaded)
    assert fake.calls.count('POST')==1


def test_remote_pagination_and_duplicate_detection():
    target='abc';pages=[]
    def sender(method,url,*args):
        pages.append(url)
        return Response(200,[{'number':n,'body':'unrelated'} for n in range(100)] if url.endswith('&page=1') else [{'number':101,'body':'<!-- m365sec:abc -->'}],{})
    a=GitHubIssues('example/lab','test',Client(sender))
    assert a.find(target)['number']==101 and len(pages)==2
    a.client=Client(lambda *a:Response(200,[{'body':'<!-- m365sec:abc -->'},{'body':'<!-- m365sec:abc -->'}],{}))
    with pytest.raises(ApiError):a.find(target)


def test_ticket_excludes_raw_sensitive_fields(loaded):
    loaded.observed_configuration='password=not-a-real-password person@example.invalid Bearer test-token'
    loaded.evidence[0]['private']='should never be published'
    text=ticket_body(loaded)
    assert 'not-a-real-password' not in text and 'person@example.invalid' not in text and 'test-token' not in text
    assert 'should never be published' not in text
    assert loaded.fingerprint in text and loaded.evidence[0]['raw']['sha256'] in text


def test_redaction_defense():
    s=safe('Bearer abc access_token=abc refresh_token=xyz client_secret=shh password=bad person@example.com <script>bad</script>')
    assert 'abc' not in s and 'xyz' not in s and 'shh' not in s and 'person@' not in s and '<script>' not in s


def test_remote_closed_issue_reopened_without_new_post(store,loaded):
    fake=FakeGitHub();adapter=GitHubIssues('example/lab','test',Client(fake))
    adapter.sync(store,loaded);fake.issues[0]['state']='closed'
    item,created=adapter.sync(store,loaded)
    assert item['state']=='open' and not created and fake.calls.count('POST')==1


def test_quoted_secret_export_redacted():
    from m365_security.security import redact
    assert 'sample-sensitive-value' not in redact('{"client_secret": "sample-sensitive-value"}')

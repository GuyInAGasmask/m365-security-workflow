import pytest
from datetime import datetime,timezone,timedelta
from email.utils import format_datetime
from m365_security.http import Client, Response, ApiError
from m365_security.parser import error_status
from m365_security.simulation import snapshot
from m365_security.workflow import ingest

@pytest.mark.parametrize('code,expected',[(401,'NOT_TESTED'),(403,'PERMISSION_DENIED'),(429,'ERROR'),(500,'ERROR'),('timeout','ERROR'),('missing_property','INSUFFICIENT_DATA'),('unsupported','UNSUPPORTED')])
def test_failures_never_pass_or_close(store,inputs,loaded,code,expected):
    a=ingest(store,*snapshot(*inputs,str(code),errors={'teams':code}))
    f=store.get(loaded.finding_id)
    assert not a['complete'] and f.status==expected and f.closure_status!='CLOSED'
    assert all(o['status'] not in ('PASS','FAIL') for o in a['observations'] if o['service']=='TEAMS')
    assert any(o['status']=='PASS' for o in a['observations'] if o['service']=='EXO')

@pytest.mark.parametrize('status',[401,403])
def test_auth_failures_no_retry(status):
    calls=[]
    def sender(*args):calls.append(args);return Response(status,None,{})
    with pytest.raises(ApiError):Client(sender,sleep=lambda x:None).request('GET','https://example.invalid')
    assert len(calls)==1


def test_retry_after_respected():
    responses=iter([Response(429,None,{'Retry-After':'3'}),Response(200,{'ok':True},{})]);delays=[]
    r=Client(lambda *a:next(responses),delays.append).request('GET','https://example.invalid')
    assert r.status==200 and delays==[3]


def test_http_date_retry_after():
    date=format_datetime(datetime.now(timezone.utc)+timedelta(seconds=10),usegmt=True)
    responses=iter([Response(429,None,{'Retry-After':date}),Response(200,[],{})]);delays=[]
    Client(lambda *a:next(responses),delays.append).request('GET','https://example.invalid')
    assert 8<=delays[0]<=10


def test_excessive_retry_after_defers_without_early_retry():
    delays=[]
    with pytest.raises(ApiError):Client(lambda *a:Response(429,None,{'Retry-After':'500'}),delays.append).request('GET','https://example.invalid')
    assert not delays

@pytest.mark.parametrize('kind',[500,'timeout'])
def test_bounded_retries(kind):
    calls=[];delays=[]
    def sender(*args):
        calls.append(args)
        if kind=='timeout':raise ApiError('timeout')
        return Response(500,None,{})
    with pytest.raises(ApiError):Client(sender,delays.append).request('GET','https://example.invalid')
    assert len(calls)==4 and delays==[1,2,4]


def test_post_never_retried():
    calls=[]
    def sender(*args):calls.append(args);return Response(500,None,{})
    with pytest.raises(ApiError):Client(sender,lambda x:None).request('POST','https://example.invalid')
    assert len(calls)==1

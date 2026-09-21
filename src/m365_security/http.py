"""Bounded HTTP; unsafe POST retries intentionally excluded."""
import json
import time
import urllib.request
import urllib.error
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

@dataclass
class Response:
    status: int
    data: object
    headers: dict

class ApiError(RuntimeError):
    def __init__(self, status, ambiguous=False):
        self.status, self.ambiguous = status, ambiguous
        super().__init__(f'API request failed ({status}); response body withheld')

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def transport(method,url,headers,payload):
    request = urllib.request.Request(url,data=json.dumps(payload).encode() if payload is not None else None,headers=headers,method=method)
    try:
        with urllib.request.build_opener(NoRedirect).open(request,timeout=20) as r:
            return Response(r.status,json.loads(r.read() or b'null'),dict(r.headers))
    except urllib.error.HTTPError as e:
        return Response(e.code,None,dict(e.headers))
    except (TimeoutError,urllib.error.URLError):
        raise ApiError('timeout',ambiguous=method=='POST') from None
    except (ValueError,UnicodeDecodeError):
        raise ApiError('malformed',ambiguous=method=='POST') from None


class Client:
    def __init__(self, sender=transport, sleep=time.sleep, attempts=4, max_delay=60):
        self.sender,self.sleep,self.attempts,self.max_delay=sender,sleep,attempts,max_delay

    def request(self,method,url,headers=None,payload=None):
        for attempt in range(self.attempts):
            try:
                r = self.sender(method,url,headers or {},payload)
            except ApiError as e:
                if method not in ('GET','PATCH') or e.status != 'timeout' or attempt == self.attempts-1:
                    raise
                self.sleep(min(2**attempt,self.max_delay));continue
            if 200 <= r.status < 300:
                return r
            retryable = r.status == 429 or r.status >= 500
            h = {k.lower():v for k,v in r.headers.items()}
            if r.status == 403 and 'retry-after' in h:
                retryable = True  # GitHub secondary rate limit, not Graph permission denial.
            if not retryable or method not in ('GET','PATCH') or attempt == self.attempts-1:
                raise ApiError(r.status,ambiguous=method=='POST' and retryable)
            delay = 2**attempt
            if 'retry-after' in h:
                try:
                    delay = max(0,float(h['retry-after']))
                except ValueError:
                    try:
                        delay = max(0,(parsedate_to_datetime(h['retry-after'])-datetime.now(timezone.utc)).total_seconds())
                    except (ValueError,TypeError):
                        raise ApiError('invalid-retry-after') from None
            if delay > self.max_delay:
                # Do not retry earlier than server requested. Defer to another run.
                raise ApiError('retry-deferred')
            self.sleep(delay)
        raise ApiError('retry-exhausted')

import argparse
import json
import os
from pathlib import Path
from contextlib import contextmanager
from .models import Environment
from .store import Store
from .workflow import ingest, transition
from .remediation import propose, approve, execute
from .verification import verify
from .ticketing import LocalTickets, GitHubIssues, sync_tickets
from .simulation import demo, collect
from .reporting import report
from .security import redact, safe

@contextmanager
def process_lock(directory):
    p=Path(directory);p.mkdir(parents=True,exist_ok=True)
    lock=p/'writer.lock'
    try:
        fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    except FileExistsError:
        raise ValueError('Store is locked. Only remove writer.lock after confirming the previous process stopped.') from None
    try:
        os.write(fd,str(os.getpid()).encode());os.close(fd)
        yield
    finally:
        lock.unlink(missing_ok=True)


def main(argv=None):
    p=argparse.ArgumentParser(description='Evidence-driven SCuBA workflow. Simulation first.')
    p.add_argument('--store',default='work/demo')
    sub=p.add_subparsers(dest='command',required=True)
    q=sub.add_parser('demo');q.add_argument('--samples',default='samples')
    q=sub.add_parser('import');q.add_argument('path');q.add_argument('--profile',required=True)
    sub.add_parser('findings');sub.add_parser('audit')
    q=sub.add_parser('sync-tickets');q.add_argument('--provider',choices=['mock','github'],default='mock');q.add_argument('--publish',action='store_true',help='Explicit authorization to write reviewed, sanitized issue content to configured repository')
    q=sub.add_parser('transition');q.add_argument('finding_id');q.add_argument('stage');q.add_argument('--actor',required=True);q.add_argument('--reason',default='');q.add_argument('--evidence')
    q=sub.add_parser('propose');q.add_argument('finding_id');q.add_argument('--lab',required=True);q.add_argument('--actor',required=True)
    q=sub.add_parser('approve');q.add_argument('finding_id');q.add_argument('--plan-hash',required=True);q.add_argument('--actor',required=True);q.add_argument('--reason',required=True)
    q=sub.add_parser('remediate');q.add_argument('finding_id');q.add_argument('--lab',required=True);q.add_argument('--actor',required=True);q.add_argument('--execute',action='store_true',help='Without this switch, preview only')
    q=sub.add_parser('collect-lab');q.add_argument('lab');q.add_argument('--assessment-id',required=True);q.add_argument('--output',required=True)
    q=sub.add_parser('verify');q.add_argument('finding_id');q.add_argument('--evidence',required=True);q.add_argument('--actor',required=True)
    for cmd in ['report','brief']:
        q=sub.add_parser(cmd);q.add_argument('--output',default='reports')
    args=p.parse_args(argv)
    try:
        if args.command=='collect-lab':
            result=collect(args.lab,args.assessment_id,args.output)
        else:
            with process_lock(args.store):
                s=Store(args.store)
                try:
                    if args.command=='demo':result=demo(s,args.samples)
                    elif args.command=='import':
                        path=Path(args.path)
                        if path.is_dir():
                            files=list(path.glob('ScubaResults_*.json'))
                            if len(files)!=1:raise ValueError('Directory must contain exactly one combined ScubaResults JSON')
                            path=files[0]
                        result=ingest(s,path.read_bytes(),Environment(**json.loads(Path(args.profile).read_text())))
                    elif args.command=='findings':result=[f.to_dict() for f in s.findings()]
                    elif args.command=='audit':result=s.audit()
                    elif args.command=='sync-tickets':
                        if args.provider=='github' and not args.publish:raise ValueError('Review issue export first; --publish is required for remote writes')
                        provider=GitHubIssues(os.environ.get('GITHUB_REPOSITORY',''),os.environ.get('GITHUB_TOKEN','')) if args.provider=='github' else LocalTickets()
                        result=sync_tickets(s,provider)
                    elif args.command=='transition':
                        evidence=s.put_evidence(Path(args.evidence).read_bytes()) if args.evidence else None
                        result=transition(s,args.finding_id,args.stage,args.actor,args.reason,evidence).to_dict()
                    elif args.command=='propose':result=propose(s,args.finding_id,args.lab,args.actor)
                    elif args.command=='approve':result=approve(s,args.finding_id,args.plan_hash,args.actor,args.reason)
                    elif args.command=='remediate':result=execute(s,args.finding_id,args.lab,args.actor,dry_run=not args.execute)
                    elif args.command=='verify':result=verify(s,args.finding_id,Path(args.evidence).read_bytes(),args.actor).to_dict()
                    elif args.command in ('report','brief'):result=report(s,args.output)
                finally:
                    s.db.close()
        print(json.dumps(redact(result),indent=2))
        return 0
    except (ValueError,OSError,RuntimeError,TypeError,KeyError) as exc:
        # Do not print arbitrary exception contents (may contain credentials/tenant data).
        print(json.dumps({'error':type(exc).__name__,'message':safe(str(exc)) if isinstance(exc,(ValueError,RuntimeError)) else 'Invalid input or file operation; check profile fields and paths. No success is implied.'}))
        return 2

if __name__=='__main__':
    raise SystemExit(main())

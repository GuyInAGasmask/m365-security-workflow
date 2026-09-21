"""Adapter for combined ScubaResults JSON from pinned ScubaGear 1.8.0."""
import json
from pathlib import Path
from .models import Environment, Observation, Status, timestamp

CONTROLS = json.loads(Path(__file__).with_name('controls.json').read_text())
MAPPING = {
    'Pass': Status.PASS, 'Fail': Status.FAIL, 'Warning': Status.FAIL,
    'N/A': Status.NOT_TESTED, 'Omitted': Status.NOT_TESTED,
    'Incorrect Result': Status.INSUFFICIENT_DATA,
    'Error - Test results missing': Status.ERROR, 'Error': Status.ERROR,
}

def error_status(code):
    if str(code) == '403':
        return Status.PERMISSION_DENIED
    if str(code) == '401':
        return Status.NOT_TESTED
    if str(code) == 'missing_property':
        return Status.INSUFFICIENT_DATA
    if str(code) == 'unsupported':
        return Status.UNSUPPORTED
    return Status.ERROR

def parse(raw: bytes, env: Environment):
    issues = []
    records = {}
    meta = {}
    fatal = None
    try:
        doc = json.loads(raw.decode('utf-8-sig'))
        meta = doc['MetaData']
        if meta['TenantId'].lower() != env.tenant_id.lower():
            raise ValueError('Tenant mismatch')
        if meta['Tool'] != 'ScubaGear' or meta['ToolVersion'] != '1.8.0' or env.scubagear_version != '1.8.0':
            raise ValueError('Unsupported tool version')
        if env.mode == 'LIVE' and doc.get('Simulation'):
            raise ValueError('Synthetic evidence cannot enter LIVE mode')
        timestamp(meta['TimestampZulu'])
        if timestamp(meta['TimestampZulu']) != timestamp(env.assessment_time):
            raise ValueError('Profile and report timestamp mismatch')
        if not isinstance(meta['ReportUUID'], str) or not meta['ReportUUID']:
            raise ValueError('Missing report UUID')
        if not isinstance(doc['Results'], dict) or not isinstance(doc['Raw'], dict):
            raise ValueError('Combined Results and Raw objects required')
        if str(doc['Raw'].get('baseline_version')) != env.baseline_version:
            raise ValueError('Baseline version mismatch')
        for service, groups in doc['Results'].items():
            if not isinstance(groups, list):
                issues.append(f'Malformed groups: {service}')
                continue
            for group in groups:
                if not isinstance(group, dict) or not isinstance(group.get('Controls'), list):
                    issues.append(f'Malformed control group: {service}')
                    continue
                for row in group['Controls']:
                    if not isinstance(row, dict) or not isinstance(row.get('Control ID'), str):
                        issues.append('Malformed control row')
                        continue
                    cid = row['Control ID']
                    if cid not in env.scope:
                        continue  # Valid full reports have more controls than our selected scope.
                    if cid in records:
                        records[cid] = (service, None)
                        issues.append(f'Duplicate control: {cid}')
                    else:
                        records[cid] = (service, row)
    except (KeyError, TypeError, ValueError, UnicodeDecodeError) as exc:
        fatal = type(exc).__name__ + ': invalid or mismatched report metadata/schema'
        issues.append(fatal)
    observations = []
    for cid in env.scope:
        spec = CONTROLS.get(cid)
        service = spec['service'] if spec else 'UNKNOWN'
        evidence = {}
        details = 'Control absent from report; no conclusion inferred'
        result = ''
        status = Status.INSUFFICIENT_DATA
        if spec is None:
            status, details = Status.UNSUPPORTED, 'Control not in pinned project catalog'
        elif fatal:
            status, details = Status.ERROR, fatal
        elif service.lower() in env.service_errors:
            err = env.service_errors[service.lower()]
            status, details = error_status(err), 'Collector failure: ' + str(err)
        elif cid in records:
            actual_service, row = records[cid]
            if row is None or actual_service.upper() != service:
                status, details = Status.ERROR, 'Duplicate control or wrong product'
            elif not all(isinstance(row.get(k), str) and row[k].strip() for k in ('Result','Details','Requirement','Criticality')):
                status, details = Status.INSUFFICIENT_DATA, 'Required control fields missing'
            else:
                evidence = row
                result, details = row['Result'], row['Details']
                status = MAPPING.get(result, Status.INSUFFICIENT_DATA)
                # Contradictory annotations may never authorize closure.
                original = row.get('OriginalResult', result)
                if status == Status.PASS and original != 'Pass':
                    status = Status.INSUFFICIENT_DATA
        if cid == 'MS.TEAMS.4.1v1' and status == Status.PASS:
            configs = doc.get('Raw',{}).get('teams_tenant_info',[])
            plans = [plan for config in configs if isinstance(config,dict) for plan in config.get('AssignedPlan',[]) if isinstance(plan,str)] if isinstance(configs,list) else []
            if any(any(region in plan for region in ('GCC','DOD')) for plan in plans):
                status = Status.NOT_APPLICABLE  # Explicit applicability in pinned Teams Rego rule.
        confidence = 'CONFIRMED' if status in (Status.PASS,Status.FAIL) else 'UNVERIFIED'
        observations.append(Observation(cid, service, status, result, details, evidence, confidence=confidence))
    complete = not issues and all(o.status in (Status.PASS,Status.FAIL,Status.NOT_APPLICABLE) for o in observations)
    return meta, observations, complete, issues

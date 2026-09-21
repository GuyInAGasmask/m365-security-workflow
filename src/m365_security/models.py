from dataclasses import dataclass, field, asdict
from enum import StrEnum
from datetime import datetime, timezone
import hashlib
import json

class Status(StrEnum):
    PASS = 'PASS'
    FAIL = 'FAIL'
    NOT_APPLICABLE = 'NOT_APPLICABLE'
    NOT_TESTED = 'NOT_TESTED'
    INSUFFICIENT_DATA = 'INSUFFICIENT_DATA'
    PERMISSION_DENIED = 'PERMISSION_DENIED'
    UNSUPPORTED = 'UNSUPPORTED'
    ERROR = 'ERROR'

class Stage(StrEnum):
    NEW = 'NEW'
    TRIAGED = 'TRIAGED'
    APPROVED = 'APPROVED'
    REMEDIATION_IN_PROGRESS = 'REMEDIATION_IN_PROGRESS'
    AWAITING_VERIFICATION = 'AWAITING_VERIFICATION'
    VERIFIED = 'VERIFIED'
    CLOSED = 'CLOSED'
    RISK_ACCEPTED = 'RISK_ACCEPTED'
    NOT_APPLICABLE = 'NOT_APPLICABLE'
    FALSE_POSITIVE = 'FALSE_POSITIVE'
    BLOCKED = 'BLOCKED'

def now():
    return datetime.now(timezone.utc).isoformat()

def timestamp(value):
    d = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if d.tzinfo is None:
        raise ValueError('Timestamp requires timezone')
    return d

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)

def digest(value):
    return hashlib.sha256(value if isinstance(value, bytes) else canonical(value).encode()).hexdigest()

def fingerprint(control, tenant, resource):
    # JSON tuple avoids separator collisions; no time or assessment ID.
    return digest([control.upper(), tenant.lower(), resource])

@dataclass
class Environment:
    tenant_id: str
    mode: str
    assessment_time: str
    licenses: list[str]
    enabled_services: list[str]
    scubagear_version: str
    baseline_version: str
    authentication_method: str
    available_permissions: list[str]
    unavailable_permissions: list[str]
    excluded_services: list[str]
    api_limitations: list[str]
    licensing_limitations: list[str]
    assessment_limitations: list[str]
    scope: list[str]
    authorized: bool = False
    cloud: str = 'commercial'
    service_errors: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.mode not in ('SIMULATION', 'LIVE'):
            raise ValueError('Explicit SIMULATION or LIVE mode required')
        if self.mode == 'LIVE' and self.authorized is not True:
            raise ValueError('LIVE requires documented tenant authorization')
        if not self.tenant_id or not self.scope or len(set(self.scope)) != len(self.scope):
            raise ValueError('Tenant and unique nonempty scope required')
        timestamp(self.assessment_time)

@dataclass
class Observation:
    control_id: str
    service: str
    status: Status
    source_result: str
    details: str
    evidence: dict
    resource_id: str = 'tenant-configuration'
    confidence: str = 'UNVERIFIED'

@dataclass
class Finding:
    finding_id: str
    fingerprint: str
    tenant_id: str
    mode: str
    control_id: str
    title: str
    service: str
    baseline_version: str
    severity: str
    status: str
    first_seen: str
    last_seen: str
    assessment_id: str
    affected_resource: str
    resource_id: str
    evidence: list[dict]
    expected_configuration: str
    observed_configuration: str
    business_context: str
    technical_impact: str
    owner: str
    priority: str
    priority_reason: str
    remediation: str
    rollback: str
    verification_method: str
    confidence: str
    ticket_provider: str = ''
    ticket_id: str = ''
    ticket_url: str = ''
    closure_status: str = Stage.NEW
    closure_evidence: dict = field(default_factory=dict)
    plan: dict = field(default_factory=dict)

    def __post_init__(self):
        Status(self.status)
        Stage(self.closure_status)
        if self.confidence not in ('CONFIRMED', 'PARTIAL', 'UNVERIFIED'):
            raise ValueError('Invalid confidence')

    def to_dict(self):
        return asdict(self)

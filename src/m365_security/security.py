"""Defense in depth for exports. Raw evidence is private, never copied into tickets."""
import re
from html import unescape

SECRET = re.compile(r'(?i)(bearer\s+\S+|(?:access_token|refresh_token|client_secret|password|authorization)[\"\']?\s*[:=]\s*[\"\']?[^\s,\"\'}]+|gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)')

def safe(value):
    text = re.sub(r'<[^>]*>', '', unescape(str(value)))
    text = SECRET.sub('[REDACTED]', text)
    text = re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', '[ADDRESS]', text)
    return text.replace('|','/').replace('\r',' ').replace('\n',' ')[:1600]


def redact(value):
    """Export-only sanitization; original raw evidence remains in private storage."""
    if isinstance(value,dict):
        return {k:('[REDACTED]' if re.sub(r'[^a-z]','',k.lower()) in {'password','accesstoken','refreshtoken','clientsecret','authorization','privatekey'} else redact(v)) for k,v in value.items()}
    if isinstance(value,list):
        return [redact(v) for v in value]
    if isinstance(value,str):
        return SECRET.sub('[REDACTED]',value)
    return value

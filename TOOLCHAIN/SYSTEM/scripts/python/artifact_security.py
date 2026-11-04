"""Detached Ed25519 owner authorization. Private keys NEVER enter agent processes.
Trust requires an owner-controlled, read-only launcher/environment and external public
key. Hashes authenticate bytes; they do not prove listening, truth or reviewer skill.
"""
import base64, hashlib, json, os, re, stat, subprocess, tempfile
from pathlib import Path

TRUST_ROOT=Path('/etc/time-and-ledger')

def protected_file(path):
    """Root-provisioned trust, not a caller-selectable environment variable.
    Run the verifier as a non-root agent; mutable worker copies are NOT trust roots.
    """
    if os.name!='posix' or os.geteuid()==0:raise ValueError('Owner verification requires a non-root isolated agent')
    path=Path(path)
    for p in (path,*path.parents):
        st=p.lstat()
        if stat.S_ISLNK(st.st_mode) or st.st_uid!=0 or st.st_mode & 0o022:raise ValueError('Trust path must be root-owned, nonsymlink and not agent-writable')
    if not path.is_file():raise ValueError('Root-provisioned owner trust file is missing')
    return path

def trusted_public_key():return protected_file(TRUST_ROOT/'owner-public.pem')
def current_state_head():
    from manual_chat import mode,MODE,head_bytes
    if mode()==MODE:return head_bytes()
    return protected_file(TRUST_ROOT/'OWNER_STATE_HEAD.json').read_bytes()

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()

def verify_owner(proof, expected, project_root):
    if not isinstance(proof,dict) or set(proof)!={'payload','signature'}:
        raise ValueError('Detached owner signature required; agent role labels are not authorization')
    payload=proof['payload']
    if not isinstance(payload,dict) or set(payload)!=set(expected)|{'nonce'} or any(payload.get(k)!=v for k,v in expected.items()):
        raise ValueError('Owner authorization scope/artifact/source mismatch')
    if not isinstance(payload.get('nonce'),str) or not re.fullmatch(r'[a-f0-9]{64}',payload['nonce']):
        raise ValueError('Owner-generated 256-bit authorization nonce required')
    key=trusted_public_key();root=Path(project_root).resolve()
    if key.resolve().is_relative_to(root):raise ValueError('Owner trust anchor must be outside the agent project')
    try:signature=base64.b64decode(proof['signature'],validate=True)
    except (ValueError,TypeError) as exc:raise ValueError('Invalid detached signature encoding') from exc
    if len(signature)!=64:raise ValueError('Ed25519 signature required')
    with tempfile.TemporaryDirectory(prefix='owner-verify-') as td:
        message=Path(td)/'message';sig=Path(td)/'signature'
        message.write_bytes(canonical(payload));sig.write_bytes(signature)
        openssl=protected_file(Path('/usr/bin/openssl'))
        proc=subprocess.run([str(openssl),'pkeyutl','-verify','-pubin','-inkey',str(key),'-rawin','-in',str(message),'-sigfile',str(sig)],capture_output=True,env={'PATH':'/usr/bin:/bin','LANG':'C','OPENSSL_CONF':'/dev/null'})
        if proc.returncode:raise ValueError('Owner signature verification failed')
    return hashlib.sha256(key.read_bytes()).hexdigest()


def authorize_owner(proof,expected,project_root,*,current_consent_mode):
    """Explicit manual mode is a separate trust model; never a signature fallback."""
    if current_consent_mode not in ('dispatch','evidence'):
        raise ValueError('Explicit current-consent verification mode required')
    from current_consent import CONTRACT,verify
    if isinstance(proof,dict) and proof.get('schema')==CONTRACT:
        return verify(proof,expected,project_root,current_consent_mode)
    from manual_chat import mode,MODE
    selected=mode()
    if isinstance(proof,dict)and proof.get('mode')==MODE:
        if selected!=MODE:raise ValueError('Manual record is not a detached owner signature; explicitly select manual mode')
        from manual_chat import verify
        return verify(proof,expected,project_root)
    return verify_owner(proof,expected,project_root)


def authorization_kind(identity):
    if isinstance(identity,str) and identity.startswith('current-chat:'):return 'CURRENT_CHAT_RECORDED_UNAUTHENTICATED'
    return 'MANUAL_CHAT_RECORDED_UNAUTHENTICATED' if isinstance(identity,str)and identity.startswith('manual-chat:') else 'OWNER_SIGNATURE_VERIFIED'


def authorized_kind(kind):
    if kind in ('OWNER_SIGNATURE_VERIFIED','CURRENT_CHAT_RECORDED_UNAUTHENTICATED'):return True
    if kind=='MANUAL_CHAT_RECORDED_UNAUTHENTICATED':
        from manual_chat import load_session
        load_session();return True
    return False

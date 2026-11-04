"""Shared bounded checkpoint credential screen. No redaction or universal secret detection."""
import json,re
from pathlib import Path
PRIVATE=re.compile(r"^(?:\.env(?:\..*)?|.*\.(?:env(?:\..*)?|key|pem|p12|pfx)|credentials\.json|service[-_]account\.json|id_rsa|id_ed25519|\.npmrc|\.pypirc)$",re.I)
CREDENTIAL_KEYS=frozenset(('apikey','authorization','proxyauthorization','xapikey','xgoogapikey','password','passwd','accesstoken','refreshtoken','idtoken','clientsecret','secret','secretkey','secretaccesskey','awssecretaccesskey','privatekey','cookie','setcookie','credential','credentials'))
def private(rel):return any(PRIVATE.fullmatch(p) for p in Path(rel).parts)
def screen_json(value,rel):
 if isinstance(value,dict):
  for key,v in value.items():
   normalized=re.sub(r'[^a-z0-9]','',str(key).lower())
   if normalized in CREDENTIAL_KEYS:raise ValueError('Credential field in checkpoint input: '+rel)
   screen_json(v,rel)
 elif isinstance(value,list):
  for v in value:screen_json(v,rel)
def screen_bytes(rel,raw):
 if private(rel):raise ValueError('Unsafe operational checkpoint input: '+rel)
 if Path(rel).suffix.lower()=='.json':screen_json(json.loads(raw),rel)

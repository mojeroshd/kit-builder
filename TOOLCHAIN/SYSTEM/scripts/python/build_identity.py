"""Source/profile lineage. Unknown latest maintenance identity is never claimed current.
Channel receipt is user-controlled continuity, not global discovery or authentication.
"""
from pathlib import Path
import json,os

def root_from(base=None):
 p=Path(base or __file__).resolve()
 for d in [p,*p.parents]:
  if (d/'SYSTEM/front_build.py').is_file():return d
 return None

def status(root=None,expected=None):
 root=Path(root) if root else root_from();stamp=root/'BUILD_IDENTITY.json' if root else None
 d=json.loads(stamp.read_text()) if stamp and stamp.is_file() else {}
 channel=Path(os.environ.get('LEDGER_CHANNEL_DIR',str((root.parent if root else Path.cwd())/'TimeLedger_CHANNEL')))/'LAST_MAINTENANCE_BUILD.json'
 latest=expected or (json.loads(channel.read_text()).get('canonical_source_sha256') if channel.is_file() else None)
 actual=d.get('canonical_source_sha256')
 dirty=[]
 return {'status':'BUILD_IDENTITY_UNAVAILABLE' if not actual else 'MISMATCH' if dirty or latest and actual!=latest else 'MATCH' if latest else 'LATEST_MAINTENANCE_UNKNOWN', 'canonical_source_sha256':actual,'expected_canonical_source_sha256':latest,'profile':d.get('profile','canonical-maintenance'),'locally_changed_package_paths':dirty,'note':'No automatic cross-environment discovery; carry latest maintenance identity in channel/checkpoint or --expected-source. Unknown is not current; mismatch stops production startup, never checkpoint restore.'}

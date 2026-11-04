"""Explicit synthetic Text Lock evidence for offline consumer tests, never production grants."""
import json,hashlib
from pathlib import Path
import script_locks

def locked_script(path,text):
 path=Path(path);path.write_text('## BEAT 1 - SYNTHETIC UNIT FIXTURE\n### CHUNK 1\n#### TRANSCRIPT\n'+text+'\n')
 import importlib.util
 parser=Path(script_locks.__file__).parent/'production/parse.py'
 if not parser.exists():parser=Path(script_locks.__file__).parent/'parse.py'
 spec=importlib.util.spec_from_file_location('synthetic_lock_parser',parser);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 spoken=P.spoken_fingerprint(P.read_script(path));content=script_locks.content_sha(path)
 audit={'scope':'checkpoint-B-text-audit','result':'PASS','reviewer_id':'SYNTHETIC_REVIEWER','producer_id':'SYNTHETIC_PRODUCER',
        'limitations':['Offline synthetic code fixture; no actual independent editorial acceptance'],'publication_authorized':False,'spoken_sha256':spoken,'script_content_sha256':content}
 ap=path.parent/'synthetic-text-audit.json';ap.write_text(json.dumps(audit))
 state={'state':'TEXT_LOCKED','spoken_sha256':spoken,'script_content_sha256':content,'audit':{'file':ap.name,'sha256':hashlib.sha256(ap.read_bytes()).hexdigest()}}
 path.with_suffix('.text-lock.json').write_text(json.dumps(state));return spoken

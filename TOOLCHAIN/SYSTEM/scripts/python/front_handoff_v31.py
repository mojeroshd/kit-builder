"""Read-only verifier for the nine-member v3.1 Studio handoff."""
import hashlib, io, json, math, re, wave, zipfile
from pathlib import Path
from handoff_contract import validate

CONTRACT = Path(__file__).resolve().parents[2] / 'contracts' / 'handoff-v3'
V31 = CONTRACT.parent / 'handoff-v3.1'
V2 = CONTRACT.parent / 'handoff-v2'
SCHEMA = 'timeledger.studio-handoff.v3.1'
MEMBERS = {'manifest.json', 'script/locked-script.md', 'audio/narration.wav', 'timing/timing.json', 'timing/shots.json', 'directing_inputs.json', 'GAPS.json', 'timing/words.json', 'evidence/quotes.json'}
BINDINGS = {'script_sha256': 'script/locked-script.md', 'master_sha256': 'audio/narration.wav', 'timing_sha256': 'timing/timing.json', 'shots_sha256': 'timing/shots.json', 'directing_inputs_sha256': 'directing_inputs.json', 'words_sha256': 'timing/words.json', 'quotes_sha256': 'evidence/quotes.json'}

def require(condition, message):
    if not condition: raise ValueError(message)

def sha(raw): return hashlib.sha256(raw).hexdigest()

def decode(raw):
    def pairs(items):
        result = {}
        for k,v in items:
            if k in result: raise ValueError('Duplicate JSON key: ' + k)
            result[k]=v
        return result
    def invalid(_): raise ValueError('Nonfinite JSON number')
    try: return json.loads(raw.decode('utf-8'), object_pairs_hook=pairs, parse_constant=invalid)
    except (UnicodeError, json.JSONDecodeError) as exc: raise ValueError('Invalid JSON') from exc

def verify_bundle(archive):
    path=Path(archive)
    require(path.is_file() and not path.is_symlink(), 'Unsafe/missing ZIP')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)), 'Duplicate ZIP member')
        require(set(names)==MEMBERS, 'ZIP membership mismatch')
        for info in z.infolist():
            name=info.filename
            require(not name.startswith('/') and '\\' not in name and '\x00' not in name and all(p not in ('','.','..') for p in name.split('/')), 'Unsafe ZIP path')
            require((info.external_attr >> 16) & 0o170000 != 0o120000 and not (info.flag_bits & 1), 'Unsafe ZIP entry')
            require(info.file_size <= 600_000_000, 'Oversized ZIP member')
        raw={name:z.read(name) for name in names}
    docs={name:decode(raw[name]) for name in ('manifest.json','timing/shots.json','timing/timing.json','GAPS.json','directing_inputs.json','timing/words.json','evidence/quotes.json')}
    manifest=docs['manifest.json']
    require(isinstance(manifest,dict) and isinstance(manifest.get('files'),dict) and set(manifest['files'])==MEMBERS-{'manifest.json'}, 'Manifest member coverage mismatch')
    for member,schema in [('manifest.json','manifest'),('timing/shots.json','shots'),('timing/timing.json','timing'),('GAPS.json','gaps'),('directing_inputs.json','directing-inputs')]:
        validate(docs[member], decode(((V31 if schema == 'manifest' else CONTRACT)/(schema+'.schema.json')).read_bytes()))
    validate(docs['timing/words.json'], decode((V2/'words.schema.json').read_bytes()))
    quotes=docs['evidence/quotes.json']
    require(type(quotes) is dict and set(quotes)=={'schema','ledger','shots'} and quotes['schema']=='timeledger.studio-handoff.v3.1.quotes' and type(quotes['shots']) is list, 'Invalid quotations document')
    validate(quotes['ledger'], decode((V2/'ledger.schema.json').read_bytes()))
    m=docs['manifest.json']; shots=docs['timing/shots.json']['shots']; timing=docs['timing/timing.json']; side=docs['directing_inputs.json']; gaps=docs['GAPS.json']['gaps']
    for name,row in m['files'].items():
        require(re.fullmatch('[0-9a-f]{64}',row['sha256']) is not None and row['sha256']==sha(raw[name]) and row['bytes']==len(raw[name]), 'Payload hash/size mismatch: '+name)
    for key,name in BINDINGS.items():
        require(re.fullmatch('[0-9a-f]{64}',m['bindings'][key]) is not None and m['bindings'][key]==sha(raw[name]), 'Manifest binding mismatch: '+key)
    require(side['bindings']=={key:m['bindings'][key] for key in side['bindings']}, 'Sidecar binding mismatch')
    require(m['gaps']==gaps, 'Gap list mismatch')
    require(m['expected']=={'files':len(names),'shots':len(shots),'gaps':len(gaps)}, 'Expected count mismatch')
    require(len(side['shots'])==len(shots) and len(timing['spans'])==len(shots), 'Shot count mismatch')
    ids=set(); end=0
    for shot,other,span in zip(shots,side['shots'],timing['spans']):
        require(shot['shot_id'] not in ids, 'Duplicate shot ID');ids.add(shot['shot_id'])
        require(re.fullmatch('[a-z][a-z0-9_]*',shot['visual_intent']) is not None and shot['visual_intent']!='none', 'Missing visual intent')
        require(other=={k:shot[k] for k in ('shot_id','narration','visual_intent')}, 'Sidecar shot mismatch')
        require(span=={k:shot[k] for k in ('shot_id','start_frame','end_frame')}, 'Timing shot mismatch')
        require(shot['start_frame']==end and shot['end_frame']>end, 'Noncontiguous or empty shot');end=shot['end_frame']
    try:
        text=raw['script/locked-script.md'].decode('utf-8')
        require(bool(text.strip()), 'Empty locked script')
        with wave.open(io.BytesIO(raw['audio/narration.wav']),'rb') as audio:
            require(audio.getcomptype()=='NONE' and audio.getframerate()>0 and audio.getnframes()>0, 'Invalid master WAV')
            frames=audio.getnframes(); width=audio.getsampwidth()*audio.getnchannels()
            require(len(audio.readframes(frames))==frames*width, 'Truncated master WAV')
            duration=frames/audio.getframerate()
    except (UnicodeError, wave.Error, EOFError) as exc: raise ValueError('Invalid script or PCM WAV') from exc
    require(math.isfinite(timing['fps']) and abs(duration-end/timing['fps']) <= 1/timing['fps']+1e-9, 'WAV and timing duration mismatch')
    words=docs['timing/words.json']
    require(set(words)=={'words','alignment_status','estimated','measured_exact_boundaries','exact_word_boundaries_verified','timing_acceptance','accepted_precision_limits'}, 'Word status fields mismatch')
    require(type(words['alignment_status']) is str and type(words['estimated']) is bool and type(words['measured_exact_boundaries']) is bool and type(words['exact_word_boundaries_verified']) is bool and words['timing_acceptance']=='CONFIRMED' and type(words['accepted_precision_limits']) is list and all(type(x) is str for x in words['accepted_precision_limits']), 'Invalid word acceptance status')
    last=-1
    for word in words['words']:
        a,b=word['start'],word['end']
        require(a <= duration, 'Excluded post-audio word')
        require(bool(word['word']) and a < b <= duration+1/timing['fps'] and a >= last, 'Invalid/non-monotonic word timestamp')
        require(word.get('shot_id') is None or word['shot_id'] in ids, 'Word references unknown shot')
        last=a
    from handoff_v31_evidence import project
    expected, missing = project(quotes['ledger'], [x['shot_id'] for x in shots])
    require(quotes['shots']==expected, 'Quote does not match ledger or shot mappings')
    require(all(g in gaps for g in missing), 'Missing quotation gap')
    return {'schema':SCHEMA,'status':'EXPORTED_WITH_GAPS' if gaps else 'EXPORTED','files':len(names),'shots':len(shots),'gap_count':len(gaps),'directing_inputs':{'status':'PASS'},'zip_sha256':sha(path.read_bytes())}

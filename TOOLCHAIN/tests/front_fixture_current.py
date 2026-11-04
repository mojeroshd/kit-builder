"""Current synthetic duration/B-audit fixture; never episode evidence."""
import json
from pathlib import Path
import adaptive_duration as D, script_locks as L
from unittest.mock import patch

def bind_duration_lock(script):
 P=D.parser();s=P.read_script(script);assert not s.errors,s.errors
 rows=[{'beat_id':b['id'],'spoken_words':sum(P.count_words(c['text']) for c in b['chunks']),'question':'SYNTHETIC question','new_understanding':'SYNTHETIC causal change','loss_if_removed':'SYNTHETIC causal loss','nonoverlap_hold_seconds':0,'hold_purpose':''} for b in s.beats]
 total=sum(x['spoken_words'] for x in rows)/138*60
 d={'schema':D.SCHEMA,'policy':D.POLICY,'script_content_sha256':L.content_sha(script),'spoken_sha256':P.spoken_fingerprint(s),'audience_promise':'SYNTHETIC only','causal_answer':'SYNTHETIC only','evidence_boundary':'SYNTHETIC only','runtime_reason':'SYNTHETIC only','scope_split_decision':'SYNTHETIC only','limitations':'SYNTHETIC only','position':'shorter' if total<540 else 'longer' if total>600 else 'reference','pacing':{'wpm_min':138,'wpm_max':138,'basis':'SYNTHETIC only','time_stretch':False,'padding':False},'sections':rows,'ending_seconds':0,'ending_purpose':'','editorial_checks':{k:'SYNTHETIC only' for k in ['compression_loss','redundancy_removed','visual_vs_spoken']}}
 D.plan_path(script).write_text(json.dumps(d));v=D.validate(script)
 audit={'scope':'checkpoint-B-text-audit','result':'PASS','producer_id':'SYNTHETIC-PRODUCER','reviewer_id':'SYNTHETIC-REVIEWER','limitations':'Fixture only, no actual review','publication_authorized':False,'spoken_sha256':d['spoken_sha256'],'script_content_sha256':L.content_sha(script),'duration_plan_sha256':v['plan_sha256']}
 p=Path(script).parent/'synthetic.audit.json';p.write_text(json.dumps(audit))
 with patch('research_stage.require_for_script',return_value={'scope':'SYNTHETIC ISOLATED UNIT ONLY'}):L.text_lock(script,d['spoken_sha256'],audit=p.name)

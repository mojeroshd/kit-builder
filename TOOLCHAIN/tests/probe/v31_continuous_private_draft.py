"""Socket-blocked synthetic v3.1 gate-1-to-private-draft probe; never real approvals or provider calls."""
import sys,copy,json,zipfile,hashlib,subprocess,os
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parents[3];sys.path[:0]=[str(R/'TOOLCHAIN'),str(R/'TOOLCHAIN/tests'),str(R/'TOOLCHAIN/SYSTEM/scripts/python')]
import test_auto_audio_route as F,front_common as C,front_text as T,front_safety as S,front_quantities as Q,v31_topic as V,v31_gate_receipts as G,v31_content_audio as A,v31_listening as L
f=F.AutomaticRoute('runTest');f.setUp(); root=f.root
guard=f.base/'network-guard';guard.mkdir();(guard/'sitecustomize.py').write_text("import socket\ndef deny(*a,**k): raise RuntimeError('SYNTHETIC: sockets disabled')\nsocket.socket.connect=deny\nsocket.socket.connect_ex=deny\nsocket.create_connection=deny\nsocket.getaddrinfo=deny\n");os.environ['PYTHONPATH']=str(guard)+os.pathsep+os.environ.get('PYTHONPATH','')
try:
 probe=subprocess.run([sys.executable,'-B','-c',"import socket; socket.create_connection(('example.org',443))"],capture_output=True,text=True)
 assert probe.returncode and 'SYNTHETIC: sockets disabled' in probe.stderr, 'Child-process network guard did not activate'
 c=C.project(root);c['front_gate_model']='v31';C.atomic(root/'PROJECT.json',C.encode(c))
 for n,v in [('topic.txt','Synthetic test topic'),('brief.txt','Synthetic research brief'),('limits.txt','Synthetic scope and limitations')]: (root/n).write_text(v)
 p=V.prepare(root,'topic.txt','brief.txt','limits.txt');r=V.accept(root,p['packet_sha256'],'approve','TEST-ONLY:synthetic-topic');S.consent(root,'approve','TEST-ONLY:synthetic-topic',0)
 cfg=f.fixture.research_config();V.research_plan(root,r['receipt_sha256'],cfg);V.comments_plan(root,r['receipt_sha256'],cfg,'abcdefghijk')
 import v31_topic_check as TC
 topics=root/'topics.csv';topics.write_text('topic,query,match\nSynthetic,Synthetic topic,Synthetic\n');TC.plan(root,r['receipt_sha256'],cfg,topics,root/'topic-check-output')
 draft=T.draft; lock=T.lock; original_answer=f.fixture.answer; original_pack=f.fixture.current_pack
 def prepare(root,path):
  spec=C.load(path);rows=[q for b in spec['beats'] for chunk in b['chunks'] for q in chunk]
  (root/'DRAFT_SCRIPT_v2.md').write_text('\n'.join(q['text']+' [cause_chain]' for q in rows)+'\n');out=draft(root,path);G.prepare_shot_review(root);return out
 def do_lock(root):G.verify_shot_packet(root);out=lock(root);G.record_shot_review(root);return out
 def answer(*a,**kw):
  path=original_answer(*a,**kw);data=C.load(path);data['owner_message']='approve';C.atomic(path,C.encode(data));return path
 def pack(data,path):
  for i in (2,3):
   extra=copy.deepcopy(data['claims'][0]);extra['claim_id']='C'+str(i);extra['claim']='Synthetic '+('additional' if i==2 else 'further')+' supported assertion';data['claims'].append(extra)
  return original_pack(data,path)
 def ledger(first):
  claims=[first]
  for i in (2,3):
   extra=copy.deepcopy(first);extra['claim_id']='C'+str(i);extra['text']='Synthetic '+('additional' if i==2 else 'further')+' supported assertion';claims.append(extra)
  return Q.create_ledger(root,f.fixture.file('three-claims.json',{'schema':'timeledger.claim-ledger.v2','claims':claims}))
 with patch.object(T,'draft',side_effect=prepare),patch.object(T,'lock',side_effect=do_lock),patch.object(f.fixture,'answer',side_effect=answer),patch.object(f.fixture,'current_pack',side_effect=pack),patch.object(f.fixture,'ledger',side_effect=ledger):f.ready()
 f.calls=[];text=G.require_shot_receipt(root);S.consent(root,text['owner_message'],text['intent_ref'],0);A.run(root,1,send=f.transport)
 p=L.prepare(root);r=L.confirm(root,p['packet_sha256'],'approve','TEST-ONLY:synthetic-listening');bundle=L.export(root,r['receipt_sha256'],f.base/'handoff')
 with zipfile.ZipFile(bundle['archive']) as z:
  ledger=json.loads(z.read('evidence/quotes.json'))['ledger'];shots=json.loads(z.read('timing/shots.json'))['shots'];fps=json.loads(z.read('timing/timing.json'))['fps']
 import importlib.util
 spec=importlib.util.spec_from_file_location('pub',R/'scripts/publication_step.py');pub=importlib.util.module_from_spec(spec);spec.loader.exec_module(pub)
 with zipfile.ZipFile(bundle['archive']) as z:narration=pub.locked_narration(z.read('script/locked-script.md'),shots)
 subtitle=('1\n00:00:00,000 --> 00:00:02,000\n'+narration+'\n').encode();sub=f.base/'fixture.srt';sub.write_bytes(subtitle);sd=hashlib.sha256(subtitle).hexdigest();sums=f.base/'sums.txt';sums.write_text(sd+'  fixture.srt\n');sh=hashlib.sha256(sums.read_bytes()).hexdigest()
 (f.base/'ledger.json').write_bytes(C.encode(ledger)); ids=[x['claim_id'] for x in ledger['claims']]; assert len(ids)>=3
 authored={'recommendation':1,'angles':[{'angle':'Synthetic '+str(i),'title':'Synthetic title '+str(i),'prompt':'Synthetic concept '+str(i)+'; 16:9, no photoreal identifiable real people, no fake documents','claim_ids':[ids[i-1]]} for i in (1,2,3)],'description_parts':[{'text':'Synthetic description','claim_ids':[ids[0]]}],'sources':['https://example.org/synthetic'],'image_credits':['Synthetic credit'],'chapters':[{'shot_id':shots[i]['shot_id'],'title':'Synthetic chapter '+str(i),'claim_ids':[ids[0]]} for i in (0,2,4)],'tags':['synthetic'],'pinned_question':{'text':'Synthetic question?','claim_ids':[ids[0]]}}
 (f.base/'authored.json').write_bytes(C.encode(authored))
 command=[sys.executable,'-B',str(R/'scripts/publication_step.py'),'--handoff',bundle['archive'],'--ledger',str(f.base/'ledger.json'),'--authored-json',str(f.base/'authored.json'),'--srt',str(sub),'--srt-sha256',sd,'--studio-release','SYNTHETIC','--studio-checksums',str(sums),'--checksums-sha256',sh,'--fixture','--out',str(f.base/'private-draft')]
 x=subprocess.run(command,capture_output=True,text=True);print('PRIVATE FIXTURE STATUS',x.returncode,x.stdout.strip(),x.stderr.strip());assert x.returncode==0
 print('SUCCESS: ONE SYNTHETIC PROJECT TOPIC -> RESEARCH PLANS -> BOUND PACK -> TEXT -> MOCK AUDIO -> LISTENING -> PRIVATE FIXTURE; sockets blocked; no actual provider calls')
finally:f.doCleanups()

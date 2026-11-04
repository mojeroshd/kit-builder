import json,sys,pathlib,re
root=pathlib.Path('/data/K_U3_EP2'); p=root/'EPISODE_2'; sys.path.insert(0,str(root/'TOOLCHAIN/SYSTEM/scripts/python'))
import front_text as T,front_common as C
beats=[]; recipes={}; rows=[]
for line in (p/'research/DRAFT_SOURCE.txt').read_text().splitlines():
 if line.startswith('## '): beats.append({'title':line[3:],'chunks':[[]]}); continue
 if not line.strip():continue
 ids,recipe,text=line.split('|',2); sid=f'S{len(rows)+1:03d}'; n=T.parser().count_words(text)
 s={'sentence_id':sid,'text':text,'kind':'question' if text.endswith('?') else 'factual','claim_ids':ids.split(','),'logic':'context','visual_words':list(range(0,n,10)),'attribution':False}; beats[-1]['chunks'][0].append(s);rows.append(s);recipes[sid]=recipe
rows[0]['logic']='hook'; rows[-1]['logic']='payoff'; rows[8]['logic']='but';rows[30]['logic']='therefore'
# Choose the closest natural question or chapter transition around 75-second intervals.
elapsed=0; last=0; hooks=[]
for i,s in enumerate(rows[1:],1):
 elapsed+=T.parser().count_words(rows[i-1]['text'])/138*60
 if elapsed-last>=70 and (s['kind']=='question' or recipes[s['sentence_id']]=='chapter_title') and elapsed-last<=90:
  s['logic']='rehook';last=elapsed;hooks.append((s['sentence_id'],round(elapsed)))
 if elapsed-last>=78 and s['logic']=='context':
  s['logic']='rehook';last=elapsed;hooks.append((s['sentence_id'],round(elapsed)))
if rows[-1]['logic']=='rehook':
 rows[-1]['logic']='payoff'; rows[-4]['logic']='rehook'
e={'strongest_hook_claim_id':'C03','promise_sentence':next(s['sentence_id'] for s in rows if s['text'].startswith('Follow the record')),'promise':'Follow the evidence for who paid, who could receive revenue, and what the public bore, within source limits.','causal_answer':'A patent-rights arrangement, a contested property transfer, and wartime government action: evidence does not establish all downstream costs.','loops':[{'open':'S006','close':rows[-1]['sentence_id']}], 'spine':{'who_paid':{'sentence_id':'S001','limitation':'Stock and cash together; not net profit.'},'who_profited':{'sentence_id':next(s['sentence_id'] for s in rows if s['text'].startswith('The arrangement allocated')),'limitation':'Contract allocation; actual revenue and profit unknown.'},'who_bore_cost':{'sentence_id':next(s['sentence_id'] for s in rows if s['text'].startswith('The Rubber Survey Committee')),'limitation':'Committee noted sacrifice; this deal’s causal share is unknown.'}}}
spec={'revision':'EP2_R1','title':'Standard Oil and IG Farben: patents, cartel agreements and wartime scrutiny','producer_id':'kitbuilder_ai','beats':beats,'editorial':e,'speech_metadata':{'voice':'Charon','style':'Investigative, conversational','delivery_notes':'Natural investigative narration; emphasize evidentiary limits.'}}
raw, rendered, changes=T.render(spec,C.project(p)['run_key']);result=T.assess(p,C.project(p),spec,raw,rendered)
print('words',result['word_count'],'seconds',round(result['estimated_seconds']), 'sentences',len(rows),'hooks',hooks,'errors',result['errors'],'warnings',result['warnings'][:30], 'warning_count',len(result['warnings']))
(p/'research/DRAFT_SPEC.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n');(p/'research/VISUAL_INTENT.json').write_text(json.dumps({'schema':'episode2.visual-intent.v1','note':'Visual intents only, not narration or render commands.','recipes':recipes},indent=2)+'\n')
out=['# Episode 2 — Draft script','',f"**Estimated length:** {result['word_count']} words; {result['estimated_seconds']/60:.1f} minutes at 138 words per minute. Actual narration timing may differ.",'','**Status:** Draft for owner review. Recipe labels are visual intent for Studio, not spoken narration.','']
for b in beats:
 out+=['## '+b['title'],'']
 for s in b['chunks'][0]:out += [s['text']+' ['+recipes[s['sentence_id']]+']','']
out+=['## Evidence and limits (not narration)','',"The script uses supported claims C01–C10 from the bound claims ledger. U01 remains UNVERIFIED and is not used. The owner-approved research brief’s do-not-claim list remains in force.",'','Sources: [District court opinion](https://law.justia.com/cases/federal/district-courts/FSupp/64/656/1952891); [appeals court opinion](https://law.justia.com/cases/federal/appellate-courts/F2/163/917/1498383); [Rubber Survey Committee report](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_400-5ba5c11666f8237a0d7818f949cd87a7/html/GOVPUB-PR32_400-5ba5c11666f8237a0d7818f949cd87a7.htm).']
(p/'DRAFT_SCRIPT.md').write_text('\n'.join(out)+'\n')

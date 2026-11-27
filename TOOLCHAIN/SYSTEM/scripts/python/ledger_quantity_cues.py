"""Compiler-owned literal labels derived solely from SUPPORTED ledger sentences.
No timing writes, no invented values, no acoustic verification, no review findings.
"""
from pathlib import Path
from decimal import Decimal
import hashlib,html,json,re
import csv_io
from quantity_identity import numbers,occurrences
from audioflow.spoken import compare_tokens

class QuantityCueBlocked(ValueError):
 def __init__(self,message,suggested_fixes):
  super().__init__(message);self.suggested_fixes=suggested_fixes

def add(project,host,products,plan,prepared,timing,words,tokens):
 candidates=sorted(Path(project).glob('*Claim_Ledger*_R3.csv'))
 if len(candidates)!=1:raise ValueError('One explicit R3 claim ledger required for automatic missing quantity cues')
 ledger=candidates[0];raw=ledger.read_bytes();rows=list(csv_io.dict_reader(raw.decode('utf-8-sig').splitlines()));ledger_sha=hashlib.sha256(raw).hexdigest();generated=[]
 by={x['shot_id']:x for x in timing['spans']};fps=timing['fps']
 for key,row in plan['windows'].items():
  covered={c['span_id']:set() for c in row['quantity_cues']}
  for c in row['quantity_cues']:covered[c['span_id']].update(numbers(c['display']))
  labels=[]
  for sid in row['span_ids']:
   shot=by[sid];seen=covered.setdefault(sid,set())
   for q in occurrences(shot['narration']):
    pair=(q['value'],q['kind'])
    if pair in seen:continue
    matching=[r for r in rows if r['evidence_status']=='SUPPORTED' and r.get('narration_sentence') and r['narration_sentence'] in shot['narration'] and q['text'] in r['narration_sentence'] and pair in numbers(r['narration_sentence'])]
    if not matching:raise ValueError(sid+': no SUPPORTED claim-ledger sentence for '+q['text']+'; author source evidence, do not invent a cue')
    source=matching[0];need=[x[0] for x in compare_tokens(q['text'])];heard=[]
    for wi,w in enumerate(words):
     if shot['start_seconds']<=w['start']<shot['end_seconds']:
      heard.extend((tok,wi) for tok,_,_,_ in compare_tokens(w['word']))
    # Exact spoken-token match only. Owner timestamps are never interpolated.
    hits=[i for i in range(len(heard)-len(need)+1) if [x[0] for x in heard[i:i+len(need)]]==need]
    if not hits:
     # Owner timestamps may write 26 for spoken twenty-sixth, or 1929 for nineteen twenty-nine.
     # Compare the SAME canonical quantity contract, never infer a new time.
     owner_words=[(i,w) for i,w in enumerate(words) if shot['start_seconds']<=w['start']<shot['end_seconds']]
     matches=[]
     for start_at in range(len(owner_words)):
      for length in range(1,min(10,len(owner_words)-start_at)+1):
       text=' '.join(w['word'] for _,w in owner_words[start_at:start_at+length])
       quantities=numbers(text)
       if quantities==[pair]:matches.append(owner_words[start_at][0]);break
     if not matches:raise ValueError(sid+': missing exact owner-word quantity anchor for ledger value '+q['text'])
     wi=matches[0];hits=None
    else:wi=heard[hits[0]][1]
    w=words[wi];start=round(w['start']*fps)-shot['start_frame'];offset=tokens['cue_offset_frames']['typical'];first=start+offset;settled=first+tokens['durations_frames']['reveal_opacity'];end=row['local_duration_frames']
    if settled+tokens['durations_frames']['min_settled_hold']>end:
     from scene_compiler import suggested_fixes
     # Previous-only merging cannot extend the ending of a late cue: never suggest it as a fix.
     fixes=[f for f in suggested_fixes(timing,sid,'Late sourced quantity needs unchanged settled hold') if f.get('adjacent')=='next']
     raise QuantityCueBlocked(sid+': sourced quantity '+q['text']+' has '+str(end-settled)+' settled frames; '+str(tokens['durations_frames']['min_settled_hold'])+' required. No timing stretch or automatic merge.',fixes)
    value=format(Decimal(q['value']),'f');display=q['text'] if re.search(r'\d',q['text']) else q['text']+' ('+value+')'
    if len(display)>tokens['geometry_px']['max_label_chars']:raise ValueError(sid+': sourced quantity label exceeds unchanged label limit')
    cid='ledger-'+str(len(generated)+1);cue={'id':cid,'span_id':sid,'spoken_quote':source['narration_sentence'],'display':display,'first_frame':first,'settled_frame':settled,'read_end_frame':end,'spoken_anchor_seconds':w['start'],'anchor_status':'UNVERIFIED','cue_offset_frames':offset,'compiler':'ledger.scene-compiler.v2','cue_word_index':wi,'cue_word':w['word'],'claim_ledger':{'file':ledger.name,'sha256':ledger_sha,'claim_id':source['claim_id'],'sentence_sha256':hashlib.sha256(source['narration_sentence'].encode()).hexdigest()}}
    row['quantity_cues'].append(cue);seen.add(pair)
    # Same finite canonical ProductionCue, literal SVG label in the free upper margin.
    y=145+len(labels)*70
    if y>285:raise ValueError(sid+': more than three additional labels; explicitly design a shared visual window')
    labels.append('<ProductionCue windowKey="'+key+'" cueId="'+cid+'" svg lead={props.lead}><text x={960} y={'+str(y)+'} fontSize={40} fontFamily="Inter" textAnchor="middle" fill="#F2F0E9">'+html.escape(display,quote=False)+'</text></ProductionCue>')
    rec={'shot_id':sid,'composition_key':key,'template':'ledger_quantity_cue','cue_word_index':wi,'spoken_word_start':w['start'],'cue_offset_frames':offset,'cue_frame':first,'source':cue['claim_ledger'],'display':display};prepared['records'].append(rec);generated.append(rec)
  if labels:
   name='src/scenes/'+key+'.tsx';source=products[name].decode();source=source.replace('</svg>',''.join(labels)+'</svg>');products[name]=source.encode()
 if generated:products['src/data/ledger-quantity-cues.json']=(json.dumps({'schema':'ledger.claim-ledger-quantity-cues.v1','ledger':{'file':ledger.name,'sha256':ledger_sha},'review_required':'G026; generated proposal, NOT approved','cues':generated},indent=2)+'\n').encode()
 return generated

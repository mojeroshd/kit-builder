"""Silent comprehension declarations and existing-media review scope, NOT an understanding oracle."""
POLICY='ledger.silent-comprehension.v1'
def meaningful(v):
 return isinstance(v,str) and len(v.strip())>=12 and not any(x in v.upper() for x in ('REPLACE_','PLACEHOLDER','TODO'))
def pair(a,b):
 if a is None and b is None:return False
 if (a,b)!=(POLICY,POLICY):raise ValueError('Silent comprehension policy missing/mismatched; no silent downgrade')
 return True
def adopted(c,b):return pair(c.get('silent_comprehension_policy'),b.get('visuals',{}).get('silent_comprehension_policy'))
def vocabulary(rows):
 if not isinstance(rows,list) or not rows:raise ValueError('Silent story needs a nonempty concept-to-form vocabulary')
 seen=set()
 for row in rows:
  if not isinstance(row,dict):raise ValueError('Invalid concept vocabulary row')
  concept=row.get('concept')
  if not isinstance(concept,str) or not concept.strip() or concept in seen:raise ValueError('Missing/duplicate concept in visual vocabulary')
  if any(not meaningful(row.get(k)) for k in ('form','distinction')):raise ValueError('Concept needs meaningful form and distinction, not color alone')
  seen.add(concept)
 return seen
def treatment(c,b):
 if not adopted(c,b):return
 import visual_direction as V
 if not V.adopted(c,b):raise ValueError('Silent comprehension requires the story-motion contract')
 d=b.get('visuals',{}).get('silent_story',{})
 if not isinstance(d,dict) or not meaningful(d.get('silent_thesis')):raise ValueError('Silent story treatment needs an episode takeaway understandable without narration')
 vocabulary(d.get('vocabulary'))
def host(meta,plan):
 active=pair(meta.get('silent_comprehension_policy'),plan.get('silent_comprehension_policy'))
 if active:vocabulary(plan.get('concept_vocabulary'))
 return active
def window(key,row,concepts):
 d=row.get('story_motion',{}).get('silent_story',{})
 if not isinstance(d,dict) or not meaningful(d.get('claim')) or d['claim']!=row.get('expected_inference'):raise ValueError(key+': silent claim must match the existing expected inference')
 for k in ('likely_misreading','disambiguation'):
  if not meaningful(d.get(k)):raise ValueError(key+': silent story requires '+k)
 used=d.get('concepts')
 if not isinstance(used,list) or not used or any(not isinstance(x,str) or x not in concepts for x in used) or len(used)!=len(set(used)):raise ValueError(key+': silent story concepts must resolve to the episode vocabulary')
 entities={x.get('id') for x in row.get('entities',[]) if isinstance(x,dict)}
 evidence=d.get('visible_evidence')
 if not isinstance(evidence,list) or not evidence:raise ValueError(key+': visible evidence needed; motion alone is not comprehension')
 for e in evidence:
  if not isinstance(e,dict) or e.get('entity') not in entities or not meaningful(e.get('change')):raise ValueError(key+': visible evidence must bind an existing entity and explain its meaningful change/state')
 if row.get('story_motion',{}).get('focal_entity') not in [e['entity'] for e in evidence]:raise ValueError(key+': focal entity must carry visible explanatory evidence')
 for field in ('necessary_labels','narration_only_details'):
  values=d.get(field)
  if not isinstance(values,list) or any(not isinstance(x,str) or not x.strip() for x in values):raise ValueError(key+': explicit '+field+' list required, empty allowed')
 return 'DECLARED_SILENT_TAKEAWAY_NOT_COMPREHENSION_PROOF'
def source_review(receipt,keys):
 d=receipt.get('silent_comprehension_review',{})
 if not isinstance(d,dict) or d.get('policy')!=POLICY or d.get('mode')!='source-prediction' or d.get('window_ids')!=keys or not meaningful(d.get('notes')):
  raise ValueError('Existing source review must cover silent visual reasoning for every actual window; no claim of playback from source')
def media_review(receipt,keys,scope):
 if scope not in ('opening-sample','whole-candidate'):raise ValueError('Unknown silent media review scope')
 d=receipt.get('silent_comprehension_review',{})
 if (not isinstance(d,dict) or d.get('policy')!=POLICY or d.get('mode')!='muted-playback-existing-file' or d.get('scope')!=scope or d.get('audio_disabled') is not True or d.get('not_replaced_by_caption_reading') is not True):
  raise ValueError('Existing media review needs actual muted playback, not motion counts, source inspection or reading the narration captions')
 observer=d.get('observer_id')
 if not isinstance(observer,str) or not observer.strip() or d.get('observer_kind') not in ('assistant','human-reviewer','owner'):raise ValueError('Name the actual observer and kind; never invent a cold viewer')
 if scope=='whole-candidate' and observer!=receipt.get('reviewer_id'):raise ValueError('Whole-candidate silent observations must belong to the actual existing independent reviewer')
 rows=d.get('observations')
 if not isinstance(rows,list) or not rows:raise ValueError('Actual silent-viewing observations required')
 ids=[]
 for row in rows:
  if not isinstance(row,dict) or not isinstance(row.get('window_id'),str) or not meaningful(row.get('observed_takeaway')) or row.get('unresolved_confusions')!=[]:raise ValueError('Record the observed takeaway; unresolved confusion blocks acceptance, no generic PASS')
  ids.append(row['window_id'])
 # Keys are the actual execution-covered opening windows OR all candidate windows.
 if not keys or len(set(ids))!=len(ids) or ids!=keys:
  raise ValueError('Silent media observations must exactly cover the actual execution window scope')
 return {'scope':scope,'observed_window_ids':ids,'limitations':'Observer declaration only, not automatic proof of viewer understanding or independent authentication'}


def review_requirements(scope,keys):
 """Shared packet rubric, not a passing review or a replacement validator."""
 if scope=='source':
  return {'policy':POLICY,'mode':'source-prediction','window_ids':keys,'required_fields':['notes'],'claim':'NOT_PLAYBACK'}
 if scope not in ('opening-sample','whole-candidate'):raise ValueError('Unsupported packet silent scope')
 return {'policy':POLICY,'mode':'muted-playback-existing-file','scope':scope,'audio_disabled':True,
         'not_replaced_by_caption_reading':True,'observation_window_ids':keys,
         'required_observer_fields':['observer_id','observer_kind'],
         'observation_fields':['window_id','observed_takeaway','unresolved_confusions'],
         'unresolved_confusions_must_be_empty_for_acceptance':True,
         'whole_candidate_observer_equals_reviewer':scope=='whole-candidate','review_status':'NOT_RUN'}

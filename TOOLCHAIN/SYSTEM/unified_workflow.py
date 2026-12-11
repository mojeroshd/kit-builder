"""Consolidated routing/build invariants, not execution or independent acceptance."""
from pathlib import Path
import json,hashlib,sys

def validate(out,root):
 def need(ok,msg):
  if not ok:raise ValueError(msg)
 def read(n):return (root/n).read_bytes()
 config=json.loads(read('SYSTEM/config/shared/workflow.json'))['invariants']
 for n,h in config['unchanged_approved_config_sha256'].items():need(hashlib.sha256(read(n)).hexdigest()==h,'Approved channel/safety defaults changed: '+n)
 sys.path.insert(0,str(root/'SYSTEM/scripts/python'))
 from kit import render_workflow
 w=json.loads(read('SYSTEM/config/shared/workflow.json'))
 need(w['schema']=='ledger.export-workflow.v1' and [s['id'] for s in w['stages']]==['inputs','audio','candidate','delivery','close'],'Invalid canonical stage path')
 for s in w['stages']:
  need(all(s.get(k) for k in ['objective','inputs','preflight','autonomous','human','route','fallback','completion','resume']),'Incomplete stage contract')
 need(any('--candidate-full' in x for x in w['stages'][2]['route']),'Candidate route missing')
 need(any('same' in x.lower() for x in w['stages'][3]['route']+w['stages'][3]['completion']),'Same-byte acceptance path missing')
 journal=[json.loads(l) for l in read('../docs/experience-journal.jsonl').decode().splitlines() if l.strip()]
 need(bool(journal) and len(journal)==len({e['id'] for e in journal}),'Missing/duplicate authoritative journal')
 applications=w.get('lesson_applications',[])
 need({e['id'] for e in journal}=={x for row in applications for x in row['lessons']},'Journal lessons missing executable/policy application')
 for row in applications:
  for component in row['components']:need((root/component).is_file(),'Lesson implementation missing: '+component)
 for e in journal:need(all(k in e for k in ['stage','symptom','root_cause','tested_remedy','evidence','applicability_conditions','resolution_status']),'Incomplete journal entry')
 p=json.loads(read('SYSTEM/config/shared/OWNER_PREFERENCES.json'))
 need(p['single_chat_operator']['money_budget']['max_cost_minor']==0 and p['single_chat_operator']['free_only'] is True,'USD0/free-only required')
 need(p['google_processing']['execution_authorized'] is False and p['google_processing']['publication_authorized'] is False,'Reusable processing permission forbidden')
 for role in ['AI1_Research_Agent','AI2_Pipeline_Agent']:
  def get(n):return out.get(role+'/'+n,b'')
  for n in ['START_PROMPT.md','WORKFLOW.md']:
   need(b'run.py workflow start PROJECT' in get(n) and b'kit.py start PROJECT' in get(n) and b'workflow.json' in get(n),'Entry not connected to real workflow')
  for n,source in [('workflow.json','SYSTEM/config/shared/workflow.json'),('POLICIES.md','../docs/archive/TOOLCHAIN-RULES/policies.md'),('EXPERIENCE_JOURNAL.jsonl','../docs/experience-journal.jsonl'),('kit.py','SYSTEM/scripts/python/kit.py'),('working_recipe.py','SYSTEM/scripts/python/working_recipe.py'),('WORKING_RECIPE.json','SYSTEM/config/shared/WORKING_RECIPE.json'),('WORKING_RECIPE.md','../docs/archive/TOOLCHAIN-RULES/working-recipe.md'),('execution_readiness.py','SYSTEM/scripts/python/execution_readiness.py'),('EXECUTION_READINESS.md','../docs/archive/TOOLCHAIN-RULES/execution-readiness.md'),('workflow_checks.py','SYSTEM/scripts/python/workflow_checks.py'),('locked_setup.py','SYSTEM/scripts/python/locked_setup.py'),('isolated_launcher.py','SYSTEM/scripts/python/isolated_launcher.py'),('isolated_worker.py','SYSTEM/scripts/python/isolated_worker.py'),('smoke.cjs','SYSTEM/scripts/python/smoke.cjs'),('exact-environment.json','SYSTEM/config/shared/exact-environment.json'),('runtime_env.py','SYSTEM/scripts/python/runtime_env.py'),('research_stage.py','SYSTEM/scripts/python/research_stage.py'),('runtime_reuse.py','SYSTEM/scripts/python/runtime_reuse.py'),('execution-context.json','SYSTEM/config/shared/execution-context.json')]:need(get(n)==read(source),'Missing/stale unified export: '+role+'/'+n)
  guide=get('WORKFLOW.md').decode();need(guide.endswith(render_workflow(w)),'Workflow guide stale/not generated')
  for n in ['AI1_AUTONOMY.md','RESEARCH_STORY.md','AUDIENCE_SELECTION.md','SCOPED_REVIEW.md','CHANNEL_PROFILE.json','CLEAN_START.json','CHANNEL_VOICE_POLICY.json','OWNER_PREFERENCES.json','TOOLS/research_bridge.py','TOOLS/evidence_tools.py','project_workflow.py']:
   need(bool(get(n)),'Missing substantive consumer/contract: '+role+'/'+n)
  if role=='AI2_Pipeline_Agent':
   for n in ['audioflow/cli.py','production_guard.py','publishing.py']:need(bool(get(n)),'Missing production consumer: '+n)
  for n in ['OWNER_PREFERENCES.json','CLEAN_START.json','CHANNEL_PROFILE.json']:
   need(get(n)==read('SYSTEM/config/shared/'+n),'Role configuration drift: '+n)
  need(b'journal-init' in get('kit.py') and b'append_event(root' in get('kit.py'),'Journal lifecycle not connected to executable adapter')
  ref=json.loads(get('STYLE_REFERENCE/REFERENCE.json'))
  need(hashlib.sha256(get('STYLE_BRIEF.md')).hexdigest()==ref['brief_sha256'],'Style brief missing/changed')
 return True

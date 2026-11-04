"""CI contract: unique documented primary producer for every V30.3 artifact gate."""
import ast,json
from pathlib import Path
PRODUCERS={
 'authoritative.script':('render_host','project_binding','render-host finalize'),
 'authoritative.master_audio':('render_host','project_binding','render-host finalize'),
 'owner-master-binding':('owner_master_binding','produce','render-host finalize / normal owner-audio'),
 'compiled-runtime':('render_host','compile_runtime','scene compile --finalize-runtime'),
 'script_source_review':('review_workflow','record','review record --mode owner-attested'),
 'narration_content_review':('review_workflow','record','review record --mode owner-attested'),
 'runtime_policy_check':('review_workflow','record','review record --mode owner-attested'),
 'risky_visual_review':('review_workflow','record','review record --mode owner-attested'),
 'engineering_preflight':('review_workflow','engineering','review engineering'),
 'opening_sample_acceptance':('review_workflow','record','review record --mode owner-attested'),
 'review-packet':('review_workflow','packet','review packet'),
 'routine-rebind':('routine_consent','rebind','routine-consent rebind'),
 'routine-adoption':('routine_consent','adopt','routine-consent adopt'),
 'checkpoint':('checkpoint','create','checkpoint create'),
 'runtime':('locked_setup','setup','setup --project PROJECT --fetch (owner consent required)'),
}
DEFERRED_V304={'full_candidate_av_review','owner_candidate_acceptance','full_preview_av_review','owner_preview_acceptance'}
def check(root=None,producers=None):
 root=Path(root or Path(__file__).parent);rows=producers if producers is not None else PRODUCERS
 if not rows:raise ValueError('Producer registry empty')
 for name,spec in rows.items():
  if not isinstance(spec,tuple) or len(spec)!=3:raise ValueError('Exactly one primary producer per requirement: '+name)
  module,function,command=spec;p=root/(module+'.py')
  funcs={n.name for n in ast.walk(ast.parse(p.read_text())) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
  if function not in funcs or not command.strip():raise ValueError('Undocumented/unimplemented producer: '+name)
 tree=ast.parse((root/'channel_contract.py').read_text());requirements=set()
 for n in ast.walk(tree):
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='receipt' and n.args and isinstance(n.args[0],ast.Constant):requirements.add(n.args[0].value)
 missing=requirements-set(rows)-DEFERRED_V304
 if missing:raise ValueError('Unregistered gate requirements: '+str(sorted(missing)))
 return {'status':'PASS','scope':'V30.3 artifact-producing requirements; original primitive safety predicates remain owning-producer input constraints','requirements':len(rows),'deferred_v304':sorted(DEFERRED_V304)}

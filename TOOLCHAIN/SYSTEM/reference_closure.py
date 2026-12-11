"""Profile-aware reference closure. Runtime KIT paths must resolve, not be waived.
Project outputs, installed dependencies, templates and maintenance-only branches are
explicitly typed in the report; they are not claimed to be bundled runtime files.
"""
from pathlib import PurePosixPath
import json,re,posixpath,hashlib
EXT=r'(?:md|json|jsonl|py|tsx?|[cm]?js|png|jpe?g|mp4|webm|zip|woff2|ttf|otf|wav|ya?ml|txt)'
PATH=re.compile(r'(?<![A-Za-z0-9])(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.'+EXT+r'(?![A-Za-z0-9_])')
PROJECT_PREFIX=('src/','public/','out/','audio/','OWNER_AUDIO/','AUDIO_HANDOFF/','research/','evidence/','reviews/','metadata/','.ledger/','.audioflow/','PROJECT/','CHANNEL/','node_modules/','assets/')
PROJECT_NAMES={'PROJECT.json','CHANNEL_BRIEF.json','REPORT.json','annotations.json','MANIFEST.json','motion-plan.json','LAST_MAINTENANCE_BUILD.json','STATE.json','NARRATION_SCRIPT.txt','NARRATION_EXPORT.json','NARRATION_SHOTS.json','VOICE_DIRECTION.txt','NUMBER_READINGS_REPORT.json','OFFLINE_AUTHORING.json','PROJECT_CONSENT.json','EXPERIENCE_JOURNAL.jsonl','CONTINUE_HERE.md','CONTINUATION_STATUS.json','OWNER_STATE.jsonl','OWNER_STATE_HEAD.json','ACCOUNTING_SCOPE.json','CLOSEOUT.md','narration_master.wav','timing.json','words.json','timing_report.json','groq_raw.json','sample.mp4','file.mp4','episode.mp4','brief.md','outline.md','script.md','storyboard.md'}
def inspect(files):
 contract=json.loads(files.get('TOOLCHAIN/SYSTEM/reference-nonkit.json',b'{}'))
 m=json.loads(files['TOOLCHAIN/SYSTEM/modules.json']);profile=m.get('distribution_profile','maintenance');required=[];dangling=[];typed=[]
 def require(source,target,reason):
  ok=target in files;required.append({'source':source,'target':target,'reason':reason,'exists':ok})
  if not ok:dangling.append({'source':source,'target':target,'reason':reason})
 for row in m['files']:require('TOOLCHAIN/SYSTEM/modules.json','TOOLCHAIN/'+row['source'],'registered source')
 for row in m.get('fragments',{}).values():require('TOOLCHAIN/SYSTEM/modules.json','TOOLCHAIN/'+row['source'],'policy fragment')
 for n in json.loads(files['TOOLCHAIN/SYSTEM/source-inventory.json']):
  if n=='TOOLCHAIN/REFERENCE_CLOSURE.json':continue # producer of this exact report, manifest binds after creation
  require('TOOLCHAIN/SYSTEM/source-inventory.json',n,'profile member')
 w=json.loads(files['TOOLCHAIN/SYSTEM/config/shared/workflow.json'])
 for row in w.get('lesson_applications',[]):
  for n in row['components']:require('workflow.json','TOOLCHAIN/'+n,'runtime lesson implementation')
 for n in w['invariants']['unchanged_approved_config_sha256']:require('workflow.json','TOOLCHAIN/'+n,'approved runtime configuration')
 # Resolve all canonical/export paths found in current source text. References to
 # actual episode files cannot exist in a clean starter and are typed, never fabricated.
 source_exports={}
 for row in m['files']:
  source_exports.setdefault('TOOLCHAIN/'+row['source'],[]).extend(row['targets'])
 targets=set(m['expected_targets']);aliases={t.split('/',1)[-1] for t in targets};basenames={PurePosixPath(n).name for n in files}|{PurePosixPath(n).name for n in targets}
 for n,b in sorted(files.items()):
  if '/QUALITY/' in n or '/tests/' in n or '/SYSTEM/tests/' in n or '/vendor/' in n or n.endswith(('source-inventory.json','modules.json','package-membership.json','reference-nonkit.json','BUILD_IDENTITY.json','REFERENCE_CLOSURE.json')):continue
  if not n.endswith(('.md','.txt','.json','.jsonl','.py','.ts','.tsx','.js','.cjs','.mjs')):continue
  try:text=b.decode('utf8')
  except UnicodeDecodeError:continue
  for token in sorted(set(PATH.findall(text))):
   if token in files:require(n,token,'literal package path');continue
   if 'TOOLCHAIN/'+token in files:require(n,'TOOLCHAIN/'+token,'literal canonical path');continue
   relative=posixpath.normpath(str(PurePosixPath(n).parent/token))
   if relative in files:require(n,relative,'relative source path');continue
   suffix_matches=sorted(t for t in targets if not token.startswith(('.', '/')) and '/' in token and t.endswith('/'+token))
   if suffix_matches:
    typed.append({'source':n,'reference':token,'kind':'RESOLVED_ROLE_RESOURCE_SUFFIX','targets':suffix_matches});continue
   export_relatives=[posixpath.normpath(str(PurePosixPath(t).parent/token)) for t in source_exports.get(n,[])]
   if any(t in targets for t in export_relatives):
    typed.append({'source':n,'reference':token,'kind':'RESOLVED_RELATIVE_ROLE_EXPORT','targets':[t for t in export_relatives if t in targets]});continue
   if token in aliases or ('/' not in token and token in basenames):typed.append({'source':n,'reference':token,'kind':'RESOLVED_ROLE_EXPORT_OR_UNIQUE_PACKAGE_NAME'});continue
   if token in {'TOOLCHAIN/BUILD_IDENTITY.json','TOOLCHAIN/REFERENCE_CLOSURE.json'} and n.endswith(('SYSTEM/profiles.py','SYSTEM/reference_closure.py','SYSTEM/scripts/python/build_identity.py','SYSTEM/runtime_pins.py')):
    typed.append({'source':n,'reference':token,'kind':'GENERATED_BY_PROFILE_PACKAGE_PRODUCER'});continue
   if token in {'TOOLCHAIN/PROJECT.json','TOOLCHAIN/OFFLINE_AUTHORING.json','TOOLCHAIN/OWNER_STATE.jsonl'} and n.endswith(('SYSTEM/profiles.py','SYSTEM/distribution.py','SYSTEM/reference_closure.py')):
    typed.append({'source':n,'reference':token,'kind':'FORBIDDEN_ACTIVE_PROJECT_INPUT_CHECK_NOT_RUNTIME_DEPENDENCY'});continue
   # A removed canonical tree is NEVER a project path or silent fallback.
   if token.startswith(('TOOLCHAIN/','SYSTEM/','../docs/archive/TOOLCHAIN-RULES/')):
    if profile=='production' and n.endswith(('SYSTEM/manager.py','SYSTEM/distribution.py','SYSTEM/profiles.py','SYSTEM/reference_closure.py')) and ('tests/' in token or 'QUALITY/' in token or 'STYLE_REFERENCE/' in token or token=='SYSTEM/change-map.json'):typed.append({'source':n,'reference':token,'kind':'MAINTENANCE_OR_LEGACY_PROFILE_BRANCH_NOT_DISPATCHED_IN_PRODUCTION'});continue
    dangling.append({'source':n,'target':token,'reason':'unresolved canonical reference'});continue
   if profile=='production' and any(x in token for x in ['Twilio-CEP.mp4','actual-video-contact.png','Banner.previous.jpg','NEXT_CHAT_PROMPT_FA.txt']):
    if n.endswith(('SYSTEM/profiles.py','SYSTEM/distribution.py','SYSTEM/reference_closure.py')):typed.append({'source':n,'reference':token,'kind':'PROFILE_PROJECTION_REMOVAL_CONTRACT'});continue
    dangling.append({'source':n,'target':token,'reason':'excluded legacy runtime reference'});continue
   if token.startswith(PROJECT_PREFIX) or token in PROJECT_NAMES or token.startswith(('CHECKPOINT_','GATE_','RUN-')) or '.text-lock.' in token or '.listen-lock.' in token or '.duration-' in token:
    typed.append({'source':n,'reference':token,'kind':'PROJECT_OR_INSTALLED_INPUT_OUTPUT_TEMPLATE_NOT_KIT_PATH'});continue
   if token.startswith(('tests/','QUALITY/','TEST_SUPPORT/')) or token.startswith('test_') or token.endswith('.test.ts'):
    typed.append({'source':n,'reference':token,'kind':'MAINTENANCE_ONLY_SCOPE'});continue
   # Ordinary filename examples, provider/model artifacts and generated file roles.
   # Explicit kit references in Markdown backticks/links must not use this category.
   explicit=bool(re.search(r'`'+re.escape(token)+r'`|\]\('+re.escape(token)+r'\)',text))
   if explicit and n.endswith(('.md','.txt')) and token.startswith(('STYLE_REFERENCE/','BRAND/','SKILLS/','TOOLS/')):
    dangling.append({'source':n,'target':token,'reason':'unresolved role resource'});continue
   disposition=contract.get(n,{}).get(token)
   if disposition:typed.append({'source':n,'reference':token,'kind':disposition,'not_claimed_bundled':True})
   else:dangling.append({'source':n,'target':token,'reason':'unclassified literal reference; resolve inside kit or explicitly review non-kit role'})
 return {'schema':'ledger.reference-closure.v1','status':'PASS' if not dangling else 'FAIL','profile':profile,'required_kit_references':len(required),'resolved':sum(x['exists'] for x in required),'dangling':dangling,'references':required,'typed_non_kit_references':typed,'scope':'All reviewed registry/inventory/workflow paths and literal canonical/role resources. Project outputs, installed dependencies and guarded maintenance/legacy branches are explicitly typed; a clean starter cannot contain future episode files. Dynamic first-party render imports remain guarded by the native AST scanner at consumption.'}

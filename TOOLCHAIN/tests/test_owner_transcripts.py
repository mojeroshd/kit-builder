"""Run the actual JS acquisition function body offline; imports/manifest builder stubbed.
Legacy boundary test retained; added actual acquisition/builder/schema/gate integration below.
Neither test executes whole collector metadata collection or a TypeScript build."""
import json,subprocess,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
BASE=R/'SYSTEM/runtime/research/TOOLS/youtube-content-audit-collector-v1.3.1'
class OwnerTranscripts(unittest.TestCase):
 def test_actual_acquisition_body_touches_no_network_or_info(self):
  p=BASE/'dist/transcript-sources.js'
  script=r'''const fs=require('fs'),vm=require('vm');let calls=0;
const s=fs.readFileSync(process.argv[1],'utf8'),i=s.indexOf('export async function acquireTranscript(');
const context={buildTranscriptManifest:(p,o)=>({...o,completeness_status:'missing'}),fetch:()=>{throw Error('network')},spawn:()=>{throw Error('spawn')}};
vm.createContext(context);vm.runInContext(s.slice(i).replace('export async function','async function')+';globalThis.acquire=acquireTranscript;',context);
const info=new Proxy({}, {get(){calls++;throw Error('Info transcript access forbidden')}});
context.acquire(info,{},120,'title',{preferredLanguage:'en',fallback:'any',enableYtDlp:true}).then(x=>{if(calls||x.segments.length||x.manifest.selectionReason!=='WAITING_OWNER_TRANSCRIPTS'||x.manifest.fallbackAttempts.length)throw Error('wrong route');console.log('PASS owner input, zero acquisition calls')}).catch(e=>{console.error(e);process.exit(1)})'''
  r=subprocess.run(['node','-e',script,str(p)],capture_output=True,text=True,timeout=30);self.assertEqual(r.returncode,0,r.stderr);self.assertIn('PASS',r.stdout)
 def test_src_and_runtime_owner_boundary_present(self):
  for n in ('src/transcript-sources.ts','dist/transcript-sources.js'):
   s=(BASE/n).read_text().split('export async function acquireTranscript(')[1];self.assertIn('WAITING_OWNER_TRANSCRIPTS',s);self.assertNotIn('info.getTranscript(',s);self.assertNotIn('await fetch',s);self.assertNotIn('await acquire',s)
 def test_imported_transcripts_remain_first(self):
  for n in ('src/collector.ts','dist/collector.js'):
   s=(BASE/n).read_text();self.assertLess(s.index('const preserved = await readImportedTranscript'),s.index('await acquireTranscript('))
 def test_actual_modules_validate_owner_pending_without_network(self):
  # Real delivered acquisition + builder + Zod schema + gate. No schema stub.
  import os,shutil,tempfile
  env=dict(os.environ)
  locate="console.log(require.resolve('zod/package.json',{paths:[process.cwd(),'/data','/vercel/sandbox',...(process.env.NODE_PATH||'').split(':')]}))"
  dependency=os.environ.get('LEDGER_TEST_ZOD')
  if not dependency:
   found=subprocess.run(['node','-e',locate],capture_output=True,text=True,timeout=30)
   self.assertEqual(found.returncode,0,'Offline Zod 4 required; provide LEDGER_TEST_ZOD package directory. No installation/network attempted. '+found.stderr)
   dependency=str(Path(found.stdout.strip()).parent)
  self.assertTrue((Path(dependency)/'package.json').is_file())
  with tempfile.TemporaryDirectory(prefix='TEST-ONLY-real-transcript-') as td:
   root=Path(td);(root/'package.json').write_text('{"type":"module"}')
   (root/'node_modules').mkdir();(root/'node_modules/zod').symlink_to(Path(dependency).resolve(),target_is_directory=True)
   shutil.copytree(BASE/'dist',root/'dist')
   script=r'''import {acquireTranscript} from './dist/transcript-sources.js';
import {TranscriptManifestSchema} from './dist/schemas.js';
import {buildTranscriptManifest} from './dist/transcript.js';
import {SCHEMA_VERSION} from './dist/constants.js';
import {mapCompletenessToGateStatus,isCoveredStatus,exitCodeFor} from './dist/transcript-gate.js';
import cp from 'node:child_process';import {syncBuiltinESMExports} from 'node:module';
cp.spawn=()=>{throw Error('SPAWN PROHIBITED')};syncBuiltinESMExports();
let accesses=0;globalThis.fetch=()=>{throw Error('NETWORK PROHIBITED')};
const info=new Proxy({}, {get(){accesses++;throw Error('INFO ACCESS PROHIBITED')}});
const base={schema_version:SCHEMA_VERSION,extractor_version:'TEST-ONLY',youtubei_version:'NOT-LOADED',node_version:process.version,video_id:'abcdefghijk',run_id:'TEST-ONLY',extraction_timestamp:'2026-10-25T00:00:00.000Z'};
for(const enableYtDlp of [false,true]) {
 const r=await acquireTranscript(info,base,600,'TEST ONLY',{enableYtDlp});
 const m=TranscriptManifestSchema.parse(r.manifest);
 if(accesses||r.segments.length||m.source_method!=='owner_supplied_pending'||m.selection_reason!=='WAITING_OWNER_TRANSCRIPTS'||m.segment_count!==0||m.fallback_attempts.length||m.completeness_status==='complete')throw Error('wrong pending provenance');
 const gate=mapCompletenessToGateStatus(m.completeness_status,m.source_method,m.extraction_errors.join('; '),false,m.segment_count);
 if(isCoveredStatus(gate)||exitCodeFor(true,'BLOCKED')!==3)throw Error('missing transcript counted as covered');
}
// Unrelated genuine failures keep their fallback semantics; no fake transcript.
const fail=buildTranscriptManifest(base,{languages:[],selectedLanguage:null,selectionReason:null,segments:[],durationSeconds:600,errors:['TEST ONLY unrelated failure']});
if(isCoveredStatus(mapCompletenessToGateStatus(fail.completeness_status,fail.source_method,fail.extraction_errors.join('; '),false,fail.segment_count)))throw Error('failure covered');
console.log('PASS real acquisition/builder/schema/gate; zero info access; missing remains uncovered');'''
   (root/'test.mjs').write_text(script)
   result=subprocess.run(['node',str(root/'test.mjs')],capture_output=True,text=True,timeout=30,env=env,cwd=root)
   self.assertEqual(result.returncode,0,result.stderr);self.assertIn('PASS real',result.stdout)
 def test_owner_pending_present_in_actual_schema_source_runtime_and_declaration(self):
  for n in ('src/schemas.ts','dist/schemas.js','dist/schemas.d.ts'):
   self.assertIn('"owner_supplied_pending"',(BASE/n).read_text())

if __name__=='__main__':unittest.main(verbosity=2)

"""F07/F08 behavioral regressions. Synthetic approvals, no actual media acceptance."""
import json,math,subprocess,unittest
from pathlib import Path
from test_audit_motion_repairs import Fixture
from check_motion_approval import source_baseline
from check_motion_timeline import js_round
ROOT=Path(__file__).parent
class SourceBoundaryRepairs(Fixture):
 def write_source(self,text):p=self.root/'src/presentation.ts';p.write_text(text);return p
 def test_draft_props_change_invalidates(self):
  p=self.root/'props.draft.json';p.write_text('{"quality":"draft"}');self.approved();self.assertEqual(self.gate(True)['errors'],[]);p.write_text('{"quality":"final"}');self.assertTrue(self.gate(True)['errors'])
 def test_arbitrary_root_import_change_invalidates(self):
  p=self.root/'palette.json';p.write_text('{"color":"gold"}');self.write_source("import palette from '../palette.json'; export const color=palette.color;");self.approved();self.assertEqual(self.gate(True)['errors'],[]);p.write_text('{"color":"red"}');self.assertTrue(self.gate(True)['errors'])
 def test_root_source_transitive_change_invalidates(self):
  p=self.root/'palette.json';p.write_text('{}');(self.root/'theme.ts').write_text("export {default as palette} from './palette.json';");self.write_source("export * from '../theme';");self.approved();p.write_text('{"changed":true}');self.assertTrue(self.gate(True)['errors'])
 def test_package_props_in_uncaptured_directory_blocks(self):
  (self.root/'configs').mkdir();(self.root/'configs/draft.json').write_text('{}');(self.root/'package.json').write_text('{"scripts":{"render:preview":"remotion render Main out/x.mp4 --props=configs/draft.json"}}');self.assertRaises(ValueError,source_baseline,self.root)
 def test_package_root_props_allowed(self):
  (self.root/'custom-props.json').write_text('{}');(self.root/'package.json').write_text('{"scripts":{"render:preview":"remotion render Main out/x.mp4 --props=custom-props.json"}}');self.assertIn('custom-props.json',source_baseline(self.root)['files'])
 def test_other_root_props_included(self):
  p=self.root/'alternate-props.json';p.write_text('{}');self.approved();p.write_text('{"width":640}');self.assertTrue(self.gate(True)['errors'])
 def test_generated_out_reports_do_not_change_digest(self):
  self.approved();before=source_baseline(self.root)['sha256'];(self.root/'out/report.json').write_text('{"result":"OK"}');self.assertEqual(before,source_baseline(self.root)['sha256']);self.assertEqual(self.gate(True)['errors'],[])
 def test_root_gate_and_log_reports_do_not_change_digest(self):
  self.approved();before=source_baseline(self.root)['sha256'];(self.root/'GATE_TEST.json').write_text('{}');(self.root/'render.log').write_text('log');self.assertEqual(before,source_baseline(self.root)['sha256'])
 def test_imported_generated_report_blocks(self):
  (self.root/'GATE_TEST.json').write_text('{}');self.write_source("import g from '../GATE_TEST.json'; export default g;");self.assertRaises(ValueError,source_baseline,self.root)
 def test_imported_out_module_blocks(self):
  (self.root/'out').mkdir();(self.root/'out/theme.ts').write_text('export const color="gold";');self.write_source("export * from '../out/theme';");self.assertRaises(ValueError,source_baseline,self.root)
 def test_uncaptured_shared_directory_blocks(self):
  (self.root/'shared').mkdir();(self.root/'shared/palette.json').write_text('{}');self.write_source("import p from '../shared/palette.json'; export default p;");self.assertRaises(ValueError,source_baseline,self.root)
 def test_parent_escape_blocks(self):self.write_source("export * from '../../outside';");self.assertRaises(ValueError,source_baseline,self.root)
 def test_alias_outside_boundary_blocks(self):
  (self.root/'shared').mkdir();(self.root/'shared/color.ts').write_text('export const color="gold";');(self.root/'tsconfig.json').write_text('{"compilerOptions":{"baseUrl":".","paths":{"@theme/*":["shared/*"]}}}');self.write_source("import {color} from '@theme/color'; export {color};");self.assertRaises(ValueError,source_baseline,self.root)
 def test_alias_inside_src_allowed(self):
  (self.root/'src/color.ts').write_text('export const color="gold";');(self.root/'tsconfig.json').write_text('{"compilerOptions":{"baseUrl":".","paths":{"@theme/*":["src/*"]}}}');self.write_source("import {color} from '@theme/color'; export {color};");self.assertIn('src/color.ts',source_baseline(self.root)['files'])
 def test_computed_module_blocks(self):self.write_source("const p='../out/theme'; export const color=import(p);");self.assertRaises(ValueError,source_baseline,self.root)
 def test_literal_require_outside_blocks(self):
  (self.root/'shared').mkdir();(self.root/'shared/theme.json').write_text('{}');self.write_source("const p=require('../shared/theme.json'); export default p;");self.assertRaises(ValueError,source_baseline,self.root)
 def test_side_effect_import_outside_blocks(self):
  (self.root/'shared').mkdir();(self.root/'shared/theme.ts').write_text('export {};');self.write_source("import '../shared/theme';");self.assertRaises(ValueError,source_baseline,self.root)
 def test_filesystem_loader_blocks(self):self.write_source("import fs from 'node:fs'; export const p=fs.readFileSync('../out/theme');");self.assertRaises(ValueError,source_baseline,self.root)
 def test_unknown_bare_alias_blocks(self):self.write_source("import p from 'privateTheme'; export default p;");self.assertRaises(ValueError,source_baseline,self.root)
 def test_declared_uninstalled_dependency_scoped(self):
  (self.root/'package.json').write_text('{"dependencies":{"react":"18.3.1"}}');self.write_source("import React from 'react'; export default React;");self.assertEqual(source_baseline(self.root)['import_coverage']['errors'],[])
 def test_custom_webpack_resolver_blocks(self):
  (self.root/'remotion.config.ts').write_text("const Config:any={}; Config.overrideWebpackConfig((c:any)=>c);");self.assertRaises(ValueError,source_baseline,self.root)
 def test_no_project_code_execution(self):
  p=self.root/'src/presentation.ts';p.write_text("throw new Error('THIS MUST NOT EXECUTE'); export const color='gold';");self.assertIn('src/presentation.ts',source_baseline(self.root)['files'])
 def test_missing_local_import_blocks(self):self.write_source("import p from '../missing.json'; export default p;");self.assertRaises(ValueError,source_baseline,self.root)
 def test_parse_error_blocks(self):self.write_source("import p from '../palette.json");self.assertRaises(ValueError,source_baseline,self.root)
 def test_stale_v01_binding_blocks(self):self.approved();self.plan['sample_approval']['binding_version']='0.1.0';self.assertTrue(self.gate(True)['errors'])
class RoundingResidualRepairs(unittest.TestCase):
 def test_nearest_below_half(self):self.assertEqual(js_round(math.nextafter(.5,-math.inf)),0)
 def test_exact_half(self):self.assertEqual(js_round(.5),1)
 def test_nearest_above_half(self):self.assertEqual(js_round(math.nextafter(.5,math.inf)),1)
 def test_reported_seconds_edge(self):self.assertEqual(js_round(.019999999999999997*25),0)
 def test_invalid_domain_blocks(self):
  for x in [-.5,float('nan'),float('inf'),True]:self.assertRaises(ValueError,js_round,x)
 def test_actual_runtime_oracle(self):
  # Extract and transpile unchanged helpers, without running the application.
  cases=[[0,.05,30],[.05,.1,30],[.5/30,2.5/30,30],[1.01,3.91,24],[0,6,30],[5.5,7.21,60],[.019999999999999997,2,25],[.49999999999999994,2,1]]
  for half in [.5,1.5,2.5,10.5,1000.5]:
   for frame in [math.nextafter(half,-math.inf),half,math.nextafter(half,math.inf)]:
    for fps in [1,25,30,60]:cases.append([frame/fps,(frame+2)/fps,fps])
  js="""const fs=require('fs'),vm=require('vm'),ts=require(process.argv[1]+'/tools/vendor/typescript/typescript.js');const text=fs.readFileSync(process.argv[1]+'/EPISODE_SKELETON/src/lib/timing.ts','utf8');const code=text.slice(text.indexOf('export function secondsToFrames'),text.indexOf('export function compositionDurationFrames'));const e={};vm.runInNewContext(ts.transpileModule(code,{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText,{exports:e,Math});const cases=JSON.parse(fs.readFileSync(0,'utf8'));console.log(JSON.stringify(cases.map(([s,t,f])=>({from:e.secondsToFrames(s,f),duration:e.durationFrames(s,t,f),scalar:Math.round(s*f)}))));"""
  proc=subprocess.run(['node','-e',js,str(ROOT)],input=json.dumps(cases),text=True,capture_output=True,check=True)
  oracle=json.loads(proc.stdout);actual=[{'from':js_round(s*f),'duration':max(1,js_round(t*f)-js_round(s*f)),'scalar':js_round(s*f)} for s,t,f in cases];self.assertEqual(actual,oracle)
if __name__=='__main__':unittest.main()

"""F09: declaration coverage is not first-party executable coverage. No project render."""
import json,subprocess,unittest
from test_audit_motion_repairs import Fixture
from check_motion_approval import source_baseline
class RuntimeResolutionRepairs(Fixture):
 def package(self,exports=None,ext='js',cjs=False):
  self.pkg={'name':'audit-presentation','type':'commonjs' if cjs else 'module','exports':exports if exports is not None else {'.':{'types':'./src/theme.d.ts','default':'./out/theme.js'}}}
  (self.root/'package.json').write_text(json.dumps(self.pkg));(self.root/'tsconfig.json').write_text(json.dumps({'compilerOptions':{'module':'NodeNext','moduleResolution':'NodeNext','target':'ES2020'},'include':['src/**/*']}))
  (self.root/'src/theme.d.ts').write_text('export const color: string;\n');(self.root/'out').mkdir(exist_ok=True);(self.root/'out/theme.js').write_text("export const color = '#D6B56C';\n")
  (self.root/'src/presentation.mjs').write_text("import {color} from 'audit-presentation';\nconsole.log(color);\n")
 def blocked(self):self.assertRaises(ValueError,source_baseline,self.root)
 def test_audited_runtime_change_stays_blocked(self):
  self.package();self.blocked();(self.root/'out/theme.js').write_text("export const color = '#FF0000';\n");self.blocked()
 def test_real_node_reproduction(self):
  self.package();p=self.root/'src/presentation.mjs';a=subprocess.run(['node',str(p)],check=True,capture_output=True,text=True).stdout.strip();self.blocked();(self.root/'out/theme.js').write_text("export const color = '#FF0000';\n");b=subprocess.run(['node',str(p)],check=True,capture_output=True,text=True).stdout.strip();self.assertEqual([a,b],['#D6B56C','#FF0000']);self.blocked()
 def test_runtime_inside_src_hash_and_gate(self):
  self.package({'.':{'types':'./src/theme.d.ts','default':'./src/theme.js'}});p=self.root/'src/theme.js';p.write_text("export const color='gold';");self.approved();self.assertEqual(self.gate(True)['errors'],[]);before=source_baseline(self.root)['sha256'];p.write_text("export const color='red';");self.assertNotEqual(before,source_baseline(self.root)['sha256']);self.assertTrue(self.gate(True)['errors'])
 def test_without_types_branch_blocks(self):self.package({'.':{'default':'./out/theme.js'}});self.blocked()
 def test_types_only_value_import_blocks(self):self.package({'.':{'types':'./src/theme.d.ts'}});self.blocked()
 def test_relative_declaration_only_blocks(self):
  (self.root/'src/theme.d.ts').write_text('export const color:string;');(self.root/'src/a.ts').write_text("import {color} from './theme'; export {color};");self.blocked()
 def test_explicit_import_type_not_runtime(self):
  self.package();(self.root/'src/presentation.mjs').unlink();(self.root/'src/a.ts').write_text("import type {color} from 'audit-presentation'; export type T=typeof color;");self.assertEqual(source_baseline(self.root)['import_coverage']['errors'],[])
 def test_explicit_export_type_not_runtime(self):
  self.package();(self.root/'src/presentation.mjs').unlink();(self.root/'src/a.ts').write_text("export type {color} from 'audit-presentation';");self.assertEqual(source_baseline(self.root)['import_coverage']['errors'],[])
 def test_inline_types_verbatim_side_effect_blocks(self):
  self.package();(self.root/'src/presentation.mjs').unlink();(self.root/'src/a.ts').write_text("import {type color} from 'audit-presentation'; export type T=typeof color;");self.blocked()
 def test_inline_export_types_side_effect_blocks(self):
  self.package();(self.root/'src/presentation.mjs').unlink();(self.root/'src/a.ts').write_text("export {type color} from 'audit-presentation';");self.blocked()
 def test_mixed_type_and_value_blocks(self):
  self.package();(self.root/'src/presentation.mjs').unlink();(self.root/'src/a.ts').write_text("import {type color, color as value} from 'audit-presentation'; export {value};");self.blocked()
 def test_side_effect_import_blocks(self):self.package();(self.root/'src/presentation.mjs').write_text("import 'audit-presentation';");self.blocked()
 def test_dynamic_literal_import_blocks(self):self.package();(self.root/'src/presentation.mjs').write_text("import('audit-presentation');");self.blocked()
 def test_require_conditional_runtime_blocks(self):
  self.package({'.':{'types':'./src/theme.d.ts','require':'./out/theme.cjs','import':'./src/theme.js'}});(self.root/'out/theme.cjs').write_text("module.exports={color:'gold'};");(self.root/'src/theme.js').write_text("export const color='gold';");(self.root/'src/presentation.mjs').unlink();(self.root/'src/a.cjs').write_text("const {color}=require('audit-presentation');");self.blocked()
 def test_import_checks_all_runtime_conditions(self):
  self.package({'.':{'types':'./src/theme.d.ts','import':'./src/theme.js','require':'./out/theme.cjs'}});(self.root/'out/theme.cjs').write_text("module.exports={color:'gold'};");(self.root/'src/theme.js').write_text("export const color='gold';");self.blocked()
 def test_nested_conditions_out_blocks(self):self.package({'.':{'types':'./src/theme.d.ts','node':{'import':'./out/theme.js'},'default':'./out/theme.js'}});self.blocked()
 def test_unknown_condition_out_blocks(self):self.package({'.':{'types':'./src/theme.d.ts','development':'./out/theme.js','default':'./src/theme.js'}});(self.root/'src/theme.js').write_text("export const color='gold';");self.blocked()
 def test_runtime_array_out_blocks(self):self.package({'.':{'types':'./src/theme.d.ts','default':['./out/theme.js']}});self.blocked()
 def test_runtime_target_is_declaration_blocks(self):self.package({'.':{'types':'./src/theme.d.ts','default':'./src/theme.d.ts'}});self.blocked()
 def test_missing_runtime_blocks(self):self.package({'.':{'types':'./src/theme.d.ts','default':'./src/missing.js'}});self.blocked()
 def test_subpath_out_blocks(self):
  self.package({'./theme':{'types':'./src/theme.d.ts','default':'./out/theme.js'}});(self.root/'src/presentation.mjs').write_text("import {color} from 'audit-presentation/theme';");self.blocked()
 def test_wildcard_unresolved_blocks(self):
  self.package({'./*':{'types':'./src/*.d.ts','default':'./out/*.js'}});(self.root/'src/presentation.mjs').write_text("import {color} from 'audit-presentation/theme';");self.blocked()
 def test_imports_hash_mapping_blocks_out(self):
  self.package();self.pkg['imports']={'#theme':{'types':'./src/theme.d.ts','default':'./out/theme.js'}};(self.root/'package.json').write_text(json.dumps(self.pkg));(self.root/'src/presentation.mjs').write_text("import {color} from '#theme';");self.blocked()
 def test_declaration_extensions_not_runtime(self):
  for ext in ['d.ts','d.mts','d.cts']:
   with self.subTest(ext=ext):
    (self.root/('src/theme.'+ext)).write_text('export const color:string;');(self.root/'src/a.ts').write_text("import {color} from './theme."+ext+"'; export {color};");self.blocked()
 def test_out_reports_do_not_change_digest(self):
  self.package({'.':{'types':'./src/theme.d.ts','default':'./src/theme.js'}});(self.root/'src/theme.js').write_text("export const color='gold';");before=source_baseline(self.root)['sha256'];(self.root/'out/report.json').write_text('{}');self.assertEqual(before,source_baseline(self.root)['sha256'])
 def test_policy_metadata_is_versioned(self):
  coverage=source_baseline(self.root)['import_coverage'];self.assertEqual(coverage['import_policy_version'],'0.4.0');self.assertEqual(coverage['config_policy_version'],'0.1.0-finite');self.assertEqual(coverage['canonical_render_entry'],'src/index.ts')
if __name__=='__main__':unittest.main()

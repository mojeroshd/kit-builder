const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const ts=require(path.join(__dirname,'vendor/typescript/typescript.js'));
const base=path.join(__dirname,'../EPISODE_SKELETON/src/cinema/');
const source=fs.readFileSync(base+'settledMotion.ts','utf8');
const helper=ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2018},reportDiagnostics:true});
assert(!helper.diagnostics.length);
const out={};vm.runInNewContext(helper.outputText,{exports:out});
const {finiteProgress,settledTween}=out;let checks=0;
for(let f=-10;f<90;f++){
 const p=finiteProgress(f,10,40);assert(p>=0&&p<=1);checks++;
 if(f>=40){assert.strictEqual(p,1);assert.strictEqual(settledTween(f,10,40,0.137,83.29),83.29);checks+=2;}
 if(f<=10){assert.strictEqual(p,0);checks++;}
}
for(const vals of [[10,10,10],[NaN,1,4],[Infinity,1,4]]){assert.throws(()=>finiteProgress(...vals));checks++;}
assert.throws(()=>settledTween(5,0,10,NaN,4));checks++;
let prev=0;for(let f=10;f<=40;f++){const p=finiteProgress(f,10,40);assert(p>=prev);prev=p;checks++;}
const stage=ts.transpileModule(fs.readFileSync(base+'MotionStage.tsx','utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2018,jsx:ts.JsxEmit.ReactJSX},reportDiagnostics:true});
assert(!stage.diagnostics.length);
if(process.argv[2]) fs.writeFileSync(process.argv[2],JSON.stringify({typescript_version:ts.version,helper_assertions:checks,helper_behavior:'PASS',MotionStage_TSX_syntax:'PASS',full_pinned_build:'NOT_RUN',rendered_module:'NOT_RUN',publish_ready:false},null,2));
console.log('PASS',checks,'helper assertions; TSX syntax checked with TypeScript',ts.version);

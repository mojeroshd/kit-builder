// Pure helper + TSX syntax evidence. No render, browser, install or publication gate.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const ts=require(path.join(__dirname,'vendor/typescript/typescript.js'));
const root=path.join(__dirname,'../SKILLS/explanatory-motion-kit/src/explanation');
const compile=(s,jsx=false)=>{const x=ts.transpileModule(s,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2018,...(jsx?{jsx:ts.JsxEmit.ReactJSX}:{})},reportDiagnostics:true});assert(!x.diagnostics.length);return x.outputText};
const native={};vm.runInNewContext(compile(fs.readFileSync(path.join(__dirname,'../EPISODE_SKELETON/src/cinema/settledMotion.ts'),'utf8')),{exports:native});
const helper={};vm.runInNewContext(compile(fs.readFileSync(path.join(root,'cueMath.ts'),'utf8')),{exports:helper,require:n=>{assert.strictEqual(n,'../cinema/settledMotion');return native}});
const {cueFrame,phaseOpacity,handoffAfter,validateExclusivePhases,connectorGeometry}=helper;
let checks=0;const ok=(v)=>{assert(v);checks++},eq=(a,b)=>{assert.strictEqual(a,b);checks++},bad=(f)=>{assert.throws(f);checks++};
for(const status of ['measured','reported','estimated'])eq(cueFrame({done:{frame:120,evidenceStatus:status,evidenceRef:'existing-evidence'}},'done',5),125);
for(const frame of [NaN,Infinity,-1])bad(()=>cueFrame({done:{frame,evidenceStatus:'reported',evidenceRef:'x'}},'done'));
bad(()=>cueFrame({},'missing'));bad(()=>cueFrame({done:{frame:2,evidenceStatus:'unknown',evidenceRef:'x'}},'done'));bad(()=>cueFrame({done:{frame:2,evidenceStatus:'reported',evidenceRef:''}},'done'));bad(()=>cueFrame({done:{frame:2,evidenceStatus:'reported',evidenceRef:'x'}},'done',-3));
const h=handoffAfter(120,10,4,12);eq(h.exit[0],120);eq(h.exit[1],130);eq(h.enter[0],134);eq(h.enter[1],146);
for(const a of [[-1,1,1,1],[2,0,1,1],[2,1,-1,1],[2,1,1,0],[2,NaN,1,1],[Number.MAX_VALUE,Number.MAX_VALUE,1,1]])bad(()=>handoffAfter(...a));
const states=[{enter:[0,10],exit:h.exit},{enter:h.enter}];validateExclusivePhases(states);checks++;
for(const f of Array.from({length:200},(_,i)=>i-10).reverse()) {const a=phaseOpacity(f,states[0]),b=phaseOpacity(f,states[1]);ok(a>=0&&a<=1&&b>=0&&b<=1);ok(!(a>0&&b>0));if(f>=146){eq(a,0);eq(b,1)}}
for(const f of [129.5,130,132.5,134]){eq(phaseOpacity(f,states[0]),f>=130?0:1-native.finiteProgress(f,120,130));eq(phaseOpacity(f,states[1]),0)}
bad(()=>validateExclusivePhases([{enter:[0,3]},{enter:[4,6]}]));bad(()=>validateExclusivePhases([{enter:[0,3],exit:[8,12]},{enter:[11,16]}]));bad(()=>phaseOpacity(3,{enter:[2,2]}));bad(()=>phaseOpacity(3,{enter:[0,10],exit:[5,8]}));bad(()=>phaseOpacity(NaN,states[0]));
for(const to of [{x:100,y:0},{x:0,y:100},{x:-100,y:60}])for(const p of [-1,0,.001,.5,1,2]){const g=connectorGeometry({x:0,y:0},to,p),clamp=Math.max(0,Math.min(1,p));eq(g.tip.x,0+to.x*clamp);eq(g.tip.y,0+to.y*clamp);ok(g.head.includes(`L${g.tip.x} ${g.tip.y}`));ok(g.shaft.endsWith(`L${g.tip.x} ${g.tip.y}`));}
bad(()=>connectorGeometry({x:0,y:0},{x:0,y:0},.5));bad(()=>connectorGeometry({x:0,y:0},{x:1,y:1},NaN));bad(()=>connectorGeometry({x:0,y:0},{x:1,y:1},.5,-1));
const a={x:.137,y:83.29},b={x:140.23,y:-.039};for(const p of [0,1,1,1]){const g=connectorGeometry(a,b,p);eq(g.tip.x,p===0?a.x:b.x);eq(g.tip.y,p===0?a.y:b.y)}
bad(()=>connectorGeometry({x:-1e308,y:0},{x:1e308,y:0},.5));
compile(fs.readFileSync(path.join(root,'ExplanationParts.tsx'),'utf8'),true);checks++;
const result={typescript_version:ts.version,assertions:checks,pure_helpers:'PASS',TSX_syntax:'PASS',full_target_build:'NOT_RUN',rendered_integration:'NOT_RUN',publish_ready:false};if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));

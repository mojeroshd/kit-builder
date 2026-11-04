// Local behavior tests; no upstream execution or package installation.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const ts=require('./vendor/typescript/typescript.js');
let count=0;const eq=(a,b)=>{assert.strictEqual(a,b);count++},bad=fn=>{assert.throws(fn);count++};
const load=(file,requireFn)=>{const o=ts.transpileModule(fs.readFileSync(file,'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2018},reportDiagnostics:true});eq(o.diagnostics.length,0);const exports={};vm.runInNewContext(o.outputText,{exports,require:requireFn});return exports};
const motion=load(path.join(__dirname,'../EPISODE_SKELETON/src/cinema/settledMotion.ts'));
const kit=load(path.join(__dirname,'../SKILLS/svg-flow-kit/src/focusSchedule.ts'),n=>{assert.strictEqual(n,'../cinema/settledMotion');return motion});
const {validateFocalEvents,activeFocusIds,focalProgress}=kit;
const events=Object.freeze([Object.freeze({id:'bar+amount',start:10.5,end:20.25}),Object.freeze({id:'gap+amount',start:30,end:40})]);
validateFocalEvents(events);eq(activeFocusIds(events,10.5).join(','),'bar+amount');eq(activeFocusIds(events,20.25).length,0);eq(activeFocusIds(events,25).length,0);eq(activeFocusIds(events,30).join(','),'gap+amount');eq(activeFocusIds(events,40).length,0);
const adjacent=[{id:'a',start:0,end:5},{id:'b',start:5,end:10}];validateFocalEvents(adjacent);eq(activeFocusIds(adjacent,5).join(','),'b');
const rev=[...events].reverse(),snapshot=JSON.stringify(rev);validateFocalEvents(rev);eq(JSON.stringify(rev),snapshot);eq(activeFocusIds(rev,15).join(','),'bar+amount');validateFocalEvents([]);eq(activeFocusIds([],0).length,0);
for(const invalid of [NaN,Infinity,-Infinity]){bad(()=>activeFocusIds(events,invalid));bad(()=>focalProgress(invalid,events[0]));bad(()=>validateFocalEvents([{id:'a',start:invalid,end:40}]));bad(()=>validateFocalEvents([{id:'a',start:0,end:invalid}]))}
for(const e of [{id:'',start:0,end:1},{id:' ',start:0,end:1},{id:'a',start:1,end:1},{id:'a',start:2,end:1}]){bad(()=>validateFocalEvents([e]));bad(()=>focalProgress(0,e))}
bad(()=>validateFocalEvents([{id:'a',start:0,end:10},{id:'b',start:9.999,end:20}]));bad(()=>validateFocalEvents([{id:'a',start:0,end:30},{id:'b',start:5,end:10}]));bad(()=>validateFocalEvents([{id:'a',start:0,end:1},{id:'a',start:2,end:3}]));
const carry={id:'carry',start:-10,end:0};validateFocalEvents([carry]);eq(focalProgress(-20,carry),0);eq(focalProgress(0,carry),1);eq(focalProgress(10,carry),1);
// Random-access, reverse traversal, finite endpoints; no mutable frame history.
for(let f=100;f>=-20;f-=.25){eq(focalProgress(f,events[0]),motion.finiteProgress(f,10.5,20.25));eq(focalProgress(f,events[0]),focalProgress(f,events[0]));eq(activeFocusIds(events,f).length,(f>=10.5&&f<20.25)||(f>=30&&f<40)?1:0)}
const out={assertions:count,typescript_version:ts.version,status:'PASS',limits:'Declared temporal intervals only; not semantic or actual-media focus detection',publish_ready:false};if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out));

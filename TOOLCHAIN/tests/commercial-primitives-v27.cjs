const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.resolve(__dirname,'..'),ts=require(path.join(root,'SYSTEM/runtime/production/tools/vendor/typescript/typescript.js'));
const source=fs.readFileSync(path.join(root,'SYSTEM/assets/production/profiles/authored-svg/Visual.motion.tsx'),'utf8');
const code=ts.transpileModule(source,{compilerOptions:{jsx:ts.JsxEmit.React,module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText;
let f=0;const React={createElement:(tag,props,...children)=>({tag,props:props||{},children})};const sandbox={exports:{},React,require:n=>{assert.equal(n,'remotion');return {useCurrentFrame:()=>f};}};vm.runInNewContext(code,sandbox);
const a={start:10,frames:24,x1:20,y1:100,x2:320,y2:250,stroke:'#d8b563',entity:'invoice',action:'transfer'};
for(const frame of [0,10,11,15,22,33,34,60]){f=frame;const g=sandbox.exports.FlowArrow(a),line=g.children[0].props,head=g.children[1].props.d;const xy=head.match(/[-+]?[0-9]*\.?[0-9]+(?:e[-+]?\d+)?/g).map(Number);assert(Math.abs(xy[2]-line.x2)<1e-8&&Math.abs(xy[3]-line.y2)<1e-8,'head detached from shaft');assert.equal(g.props.opacity,frame<=10?0:1);}
f=34;const settled=sandbox.exports.FlowArrow(a);f=80;assert.equal(JSON.stringify(settled),JSON.stringify(sandbox.exports.FlowArrow(a)),'arrow never settles');
const title={id:'headline-one',text:'ONE DEAL.',start:4,frames:18,x:50,y:150,width:600,height:100,fontSize:90,fill:'#fff'};
f=0;let t=sandbox.exports.TitleReveal(title);assert.equal(t.children[1].children[0].props.opacity,0);f=22;t=sandbox.exports.TitleReveal(title);assert.equal(t.children[1].children[0].props.opacity,1);assert.equal(t.children[1].children[0].props.transform,'translate(0 0)');f=90;assert.equal(JSON.stringify(t),JSON.stringify(sandbox.exports.TitleReveal(title)));
console.log('PASS: actual TSX arrow connectivity at 8 frames, hidden pre-start and settled geometry; finite masked headline settles. Synthetic functions only, not native rendering.');

/** Local-only capability contracts for shipped collector JavaScript. */
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import vm from 'node:vm';
import {createRequire} from 'node:module';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {execFileSync} from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const collector=path.join(root,'SYSTEM/runtime/research/TOOLS/youtube-content-audit-collector-v1.3.1');
const tmp=await fs.mkdtemp(path.join(os.tmpdir(),'timeledger-js-'));
const results=[];
async function test(name,fn){try{await fn();results.push({name,passed:true});}catch(error){results.push({name,passed:false,error:String(error.stack)});}}
const util=await import(pathToFileURL(path.join(collector,'dist/util.js')));
function synthetic(exports,context){return new vm.SyntheticModule(Object.keys(exports),function(){for(const [k,v]of Object.entries(exports))this.setExport(k,v);},{context});}
async function load(file,context,provided={}){
 const source=await fs.readFile(file,'utf8');const module=new vm.SourceTextModule(source,{context,identifier:file});
 await module.link(async(specifier)=>{
  if(provided[specifier])return synthetic(provided[specifier],context);
  if(specifier.startsWith('node:'))return synthetic(await import(specifier),context);
  if(specifier==='./util.js')return synthetic(util,context);
  // Unused collector dependencies are explicit test doubles, not real API implementations.
  const escaped=specifier.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
  const match=source.match(new RegExp('import\\s*\\{([^}]+)\\}\\s*from\\s*["\']'+escaped+'["\']'));
  if(!match)throw Error('Unexpected dependency: '+specifier);
  return synthetic(Object.fromEntries(match[1].split(',').map(s=>s.trim()).filter(Boolean).map(k=>[k,()=>{throw Error('Unused dependency invoked: '+k);} ])),context);
 });await module.evaluate();return module.namespace;
}
try{
 await test('retry defaults to one attempt',async()=>{let calls=0;await assert.rejects(()=>util.retry(async()=>{calls++;throw Error('HTTP 503');}));assert.equal(calls,1);});
 await test('explicit retry option is honored',async()=>{let calls=0;const value=await util.retry(async()=>{calls++;if(calls===1)throw Error('HTTP 503');return'ok';},{retries:1,baseDelayMs:0});assert.deepEqual(value,{value:'ok',retries:1});assert.equal(calls,2);});
 await test('youtube session transport is enabled',async()=>{
  let calls=0,received;const context=vm.createContext({process:{env:{YT_AUDIT_CACHE_DIR:path.join(tmp,'cache')},platform:process.platform}});
  const youtube=await load(path.join(collector,'dist/youtube.js'),context,{'youtubei.js':{Innertube:{async create(config){calls++;received=config;return{synthetic:true};}},UniversalCache:class{},ClientType:{WEB:'WEB'}}});
  const result=await youtube.createYouTube({dataDir:tmp});assert.equal(calls,1);assert.equal(result.synthetic,true);assert.equal(received.lang,'en');assert.equal(received.location,'US');
 });
 await test('asset download reaches fetch and preserves bytes',async()=>{
  let calls=0;const bytes=Buffer.from([137,80,78,71,13,10,26,10]);
  const context=vm.createContext({process,Buffer,AbortSignal,console,fetch:async()=>{calls++;return new Response(bytes,{headers:{'Content-Type':'image/png'}});}});
  const module=await load(path.join(collector,'dist/collector.js'),context);const out=path.join(tmp,'thumbnail.png');
  await module.downloadAsset('https://synthetic.invalid/image.png',out);assert.equal(calls,1);assert.deepEqual(await fs.readFile(out),bytes);
 });
 const require=createRequire(import.meta.url);const ts=require(path.join(root,'SYSTEM/runtime/production/tools/vendor/typescript/typescript.js'));
 for(const stem of ['util','collector','transcript-sources']){
  await test(stem+' TypeScript transpilation',async()=>{const source=await fs.readFile(path.join(collector,'src',stem+'.ts'),'utf8');const result=ts.transpileModule(source,{fileName:stem+'.ts',reportDiagnostics:true,compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext}});assert.equal((result.diagnostics??[]).filter(d=>d.category===ts.DiagnosticCategory.Error).length,0);});
  await test(stem+' shipped JavaScript syntax',async()=>{execFileSync(process.execPath,['--check',path.join(collector,'dist',stem+'.js')],{stdio:'pipe'});});
 }
}finally{await fs.rm(tmp,{recursive:true,force:true});}
const report={scope:'Synthetic transports only; no network or account. Transpile/syntax checks, not full project typecheck.',ran:results.length,failures:results.filter(r=>!r.passed).length,successful:results.every(r=>r.passed),tests:results};
const out=process.argv[2];if(out){await fs.mkdir(path.dirname(out),{recursive:true});await fs.writeFile(out,JSON.stringify(report,null,2)+'\n');}
console.log(JSON.stringify(report,null,2));process.exitCode=report.successful?0:1;

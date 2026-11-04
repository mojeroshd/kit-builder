// Synthetic local one-second workload only. Not an episode, review or permission.
const fs=require('node:fs'),{createRequire}=require('node:module'),{execFileSync}=require('node:child_process'),http=require('node:http');
const req=createRequire(fs.realpathSync('/deps/@remotion/cli/package.json'));const rootReq=createRequire('/project/package.json');
(async()=>{
 const versions={};for(const [name,want] of Object.entries({'remotion':'4.0.534','react':'18.3.1','react-dom':'18.3.1','typescript':'5.6.3','@remotion/cli':'4.0.534'})){
  const meta=rootReq(name+'/package.json');if(meta.version!==want)throw Error('Pin mismatch '+name);versions[name]=meta.version;
 }
 const tsc=execFileSync('/runtime/bin/node',['/deps/typescript/bin/tsc','--version'],{encoding:'utf8'}).trim();if(tsc!=='Version 5.6.3')throw Error('Wrong TS');
 const browserVersion=execFileSync('/browser/chrome',['--version'],{encoding:'utf8'}).trim();if(!browserVersion.includes('153.0.8010.12'))throw Error('Wrong browser');
 const server=http.createServer((rq,rs)=>rs.end('EXACT_LOCAL_FETCH'));
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 try{const text=await(await fetch('http://localhost:'+server.address().port)).text();if(text!=='EXACT_LOCAL_FETCH')throw Error('Node localhost fetch failed');}finally{await new Promise(r=>server.close(r));}
 let blocked=false;try{await fetch('http://1.1.1.1',{signal:AbortSignal.timeout(1500)});}catch{blocked=true;}if(!blocked)throw Error('Unexpected external reachability');
 fs.mkdirSync('/tmp/exact-smoke');fs.symlinkSync('/deps','/tmp/exact-smoke/node_modules');fs.mkdirSync('/tmp/exact-smoke/public');
 const wav=Buffer.alloc(44+24000*2);wav.write('RIFF',0);wav.writeUInt32LE(wav.length-8,4);wav.write('WAVEfmt ',8);wav.writeUInt32LE(16,16);wav.writeUInt16LE(1,20);wav.writeUInt16LE(1,22);wav.writeUInt32LE(24000,24);wav.writeUInt32LE(48000,28);wav.writeUInt16LE(2,32);wav.writeUInt16LE(16,34);wav.write('data',36);wav.writeUInt32LE(48000,40);for(let i=0;i<24000;i++)wav.writeInt16LE(Math.round(1200*Math.sin(2*Math.PI*440*i/24000)),44+2*i);fs.writeFileSync('/tmp/exact-smoke/public/tone.wav',wav);
 fs.writeFileSync('/tmp/exact-smoke/entry.tsx',`import React from 'react';import {Audio,staticFile,Composition,registerRoot,useCurrentFrame} from 'remotion';const Scene=()=>{const f=useCurrentFrame();return <><Audio src={staticFile('tone.wav')}/><svg width={1920} height={1080} style={{background:'#08090b'}}><circle cx={200+f*30} cy={540} r={80} fill='#d9b96b'/></svg></>};const Root=()=> <Composition id="ExactSetupSmoke" component={Scene} durationInFrames={30} fps={30} width={1920} height={1080}/>;registerRoot(Root);`);
 execFileSync('/runtime/bin/node',['/deps/typescript/bin/tsc','/tmp/exact-smoke/entry.tsx','--noEmit','--strict','--jsx','react-jsx','--target','ES2020','--moduleResolution','node','--esModuleInterop','--skipLibCheck'],{stdio:'inherit'});
 const {bundle}=req('@remotion/bundler'),{openBrowser,selectComposition,renderMedia,renderStill}=req('@remotion/renderer');
 const serveUrl=await bundle({entryPoint:'/tmp/exact-smoke/entry.tsx',publicDir:'/tmp/exact-smoke/public',outDir:'/tmp/exact-bundle',webpackOverride:c=>({...c,cache:false})});
 const options={browserExecutable:'/browser/chrome',chromeMode:'chrome-for-testing',chromiumOptions:{enableMultiProcessOnLinux:true},logLevel:'error'};
 const browser=await openBrowser('chrome',options);
 try{
  const composition=await selectComposition({serveUrl,id:'ExactSetupSmoke',puppeteerInstance:browser,...options});
  await renderStill({serveUrl,composition,output:'/output/still.png',frame:15,puppeteerInstance:browser,...options});
  await renderMedia({serveUrl,composition,outputLocation:'/output/smoke.mp4',codec:'h264',pixelFormat:'yuv420p',crf:20,concurrency:2,audioCodec:'aac',puppeteerInstance:browser,...options});
 }finally{await browser.close({silent:true});}
 const probe=JSON.parse(execFileSync('/usr/local/bin/ffprobe',['-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,codec_name,r_frame_rate,nb_read_frames,duration','-of','json','/output/smoke.mp4'],{encoding:'utf8'}));
 const s=probe.streams[0];if(s.width!==1920||s.height!==1080||s.codec_name!=='h264'||s.r_frame_rate!=='30/1'||Number(s.nb_read_frames)!==30||Number(s.duration)!==1)throw Error('Bad encoded smoke');
 const audioProbe=JSON.parse(execFileSync('/usr/local/bin/ffprobe',['-v','error','-select_streams','a:0','-show_entries','stream=codec_name,duration','-of','json','/output/smoke.mp4'],{encoding:'utf8'}));if(audioProbe.streams.length!==1||audioProbe.streams[0].codec_name!=='aac'||Math.abs(Number(audioProbe.streams[0].duration)-1)>0.05)throw Error('Missing/bad synthetic audio');
 execFileSync('/usr/local/bin/ffmpeg',['-v','error','-i','/output/smoke.mp4','-f','null','-'],{stdio:'inherit'});
 fs.writeFileSync('/output/result.json',JSON.stringify({status:'PASS',versions,node:process.version,browserVersion,typescript:tsc,frames:30,width:1920,height:1080,fps:30,seconds:1,codec:'h264',audio_codec:'aac',synthetic_audio:'One-second generated tone; not narration/provider',full_decode_exit:0,node_localhost_fetch:'PASS',external_fetch:'BLOCKED',isolation:'Private PID/proc/mount/net; zero capabilities, no_new_privs, readonly inputs, writable output only + private tmp',provider_calls:0,episode_acceptance:false},null,2));
 console.log('EXACT_SETUP_SMOKE_PASS');process.exit(0);
})().catch(e=>{console.error(e);process.exit(1)});

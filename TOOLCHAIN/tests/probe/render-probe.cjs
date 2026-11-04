const fs=require('fs');
const {createRequire}=require('module');
const root='/data/work/handoff/04_REMOTION_EPISODE/node_modules/.pnpm';
const cli=fs.readdirSync(root).find(n=>n.startsWith('@remotion+cli@4.0.534_'));
const req=createRequire(root+'/'+cli+'/node_modules/@remotion/cli/package.json');
const {bundle}=req('@remotion/bundler');const {selectComposition,renderStill,renderMedia}=req('@remotion/renderer');
(async()=>{
 const serveUrl=await bundle({entryPoint:'/data/guard-native-probe/src/index.tsx',publicDir:'/data/guard-native-probe/public'});
 const browserExecutable='/usr/local/bin/chromium';
 const composition=await selectComposition({serveUrl,id:'Main',browserExecutable});
 for(const frame of [0,29,30,36,42,89,149]){
  await renderStill({serveUrl,composition,frame,browserExecutable,imageFormat:'png',output:'/data/guard-native-probe/out/frame-'+frame+'.png',chromiumOptions:{gl:'swangle'}});
 }
 await renderMedia({serveUrl,composition,browserExecutable,codec:'h264',outputLocation:'/data/guard-native-probe/out/technical-probe.mp4',frameRange:[0,89],concurrency:2,chromiumOptions:{gl:'swangle'}});
 fs.writeFileSync('/data/guard-native-probe/out/render-result.json',JSON.stringify({result:'RENDERED',remotion:'4.0.534',react:'18.3.1',typescript:'5.6.3',frames:[0,89],source_still_frames:[0,29,30,36,42,89,149],scope:'Synthetic adapter integration fixture only; no episode audio, independent semantic review or publication approval.'},null,2));
 process.exit(0);
})().catch(e=>{console.error(e);process.exit(1)});

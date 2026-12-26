// node render.js sheet  -> sample frames in build/sheet ; node render.js full -> all frames in parallel, then mp4
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process'),{pathToFileURL}=require('url');
const root=path.join(process.env.LOCALAPPDATA,'ms-playwright','chromium_headless_shell-1243','chrome-headless-shell-win64','chrome-headless-shell.exe');
const mode=process.argv[2]||'sheet', ID=process.argv[4]||process.argv[3];
if(!['sheet','full','preview'].includes(mode)||!/^\d+-[a-z0-9-]+$/i.test(ID))throw Error('Expected sheet, full or preview and a numbered video ID');
const preview=mode==='preview', motion=mode==='full'||preview;
const B=path.join(__dirname,'build',ID,preview?'preview':'');
const T=JSON.parse(fs.readFileSync(path.join(B,'timing.json'))),FPS=30;
if(parseInt(ID,10)>=16&&!T.style)throw Error('Sync audio.py from the repo and rebuild timing and music for '+ID);
if(!preview && T.style==='mint' && T.voice!=='en-US-EmmaNeural')
 throw Error('Mint needs Emma. Sync audio.py and regenerate audio and timings for '+ID);
const {chromium}=require('playwright-core');
(async()=>{const t0=Date.now(),dir=path.join(B,mode);fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 const jobs=motion?[...Array(Math.ceil(T.dur*FPS)).keys()].map(i=>[i,i/FPS]):Array.from({length:24},(_,i)=>[i,i===0?0:.6+i*(T.dur-1)/24]);
 const W=mode=='full'?6:3;let next=0,errs=[];
 const b=await chromium.launch({executablePath:root});
 await Promise.all([...Array(W)].map(async()=>{const p=await b.newPage({viewport:{width:540,height:960},deviceScaleFactor:mode=='full'?2:preview?1:.5});p.on('pageerror',e=>errs.push(e.message));
  await p.goto(pathToFileURL(path.join(__dirname,'anim.html')).href+'?id='+ID+(preview?'&preview=1':''),{waitUntil:'networkidle'});
  await p.evaluate(async()=>{await Promise.all(['500 50px "Space Grotesk"','700 50px "Space Grotesk"','italic 50px "Instrument Serif"','15px "Space Mono"'].map(f=>document.fonts.load(f)));render(0)});
  if(!await p.evaluate(()=>[...document.fonts].some(f=>f.family.includes('Instrument')&&f.status=='loaded')))errs.push('font missing');
  while(next<jobs.length){const [i,t]=jobs[next++];await p.evaluate(t=>render(t),t);await p.screenshot({path:path.join(dir,String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:94});}}));
 await b.close();console.log(jobs.length,'frames',((Date.now()-t0)/1000).toFixed(1)+'s','errors:',[...new Set(errs)]);
 if(errs.length)throw Error([...new Set(errs)].join(', '));
 if(motion)execFileSync('ffmpeg',['-y','-v','error','-framerate',''+FPS,'-i',path.join(dir,'%05d.jpg'),'-i',path.join(B,preview?'bed.wav':'mix.wav'),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',preview?path.join(B,'cover.mp4'):path.join(__dirname,'..','learnx-'+ID+'.mp4')]);
 else execFileSync('ffmpeg',['-y','-v','error','-i',path.join(dir,'%05d.jpg'),'-vf','tile=8x3:padding=6','-frames:v','1',path.join(B,'sheet.png')]);
 console.log('done',((Date.now()-t0)/1000).toFixed(1)+'s');})();

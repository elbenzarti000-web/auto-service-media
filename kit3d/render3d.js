// Filme engine.html image par image (PNG en 2x, réduit en 1080x1920 pour lisser les bords) et encode en H.264. Usage : node render3d.js script.json sortie.mp4 [still t1 t2...]
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
const [scr,out,mode,...ts]=process.argv.slice(2);const PORT=process.env.PORT||8766;
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});p.on('pageerror',e=>console.error('err:',e.message));
await p.goto(`http://localhost:${PORT}/kit3d/engine.html?s=${encodeURIComponent('/'+scr)}`);await p.waitForFunction(()=>window.ready,null,{timeout:90000});await p.waitForTimeout(400);
if(mode==='still'){for(const t of ts){await p.evaluate(t=>render(+t),t);await p.screenshot({path:`${out}_${t}.jpg`,type:'jpeg',quality:85})}}
else{const D=await p.evaluate(()=>window.DUR),NF=Math.round(D*30),tmp=out.replace(/\.mp4$/,'.tmp.mp4');
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','8','-pix_fmt','yuv420p',tmp]);
 const done=new Promise(r=>ff.on('close',r));for(let i=0;i<NF;i++){await p.evaluate(t=>render(t),i/30);const buf=await p.screenshot({type:'png'});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();if(await done!==0)throw new Error('ffmpeg');require('fs').renameSync(tmp,out)}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});

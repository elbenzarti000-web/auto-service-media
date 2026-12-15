// Rend la page animée scène par scène (une vidéo par scène), puis écrit list.txt.
const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');
const [page,dir]=process.argv.slice(2);const S=[0,3.5,6.5,10.5,14.5,17.5,21],FPS=30;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:1280}});
await p.goto('file://'+page);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const list=[];
for(let s=0;s<S.length-1;s++){const tmp=`${dir}/scene${s}.tmp.mp4`,fin=`${dir}/scene${s}.mp4`;
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+FPS,'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-r',''+FPS,tmp]);
 const done=new Promise(r=>ff.on('close',r));const n=Math.round((S[s+1]-S[s])*FPS);
 for(let i=0;i<n;i++){await p.evaluate(t=>render(t),S[s]+i/FPS);const buf=await p.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();if(await done!==0)throw new Error('ffmpeg scène '+s);fs.renameSync(tmp,fin);list.push(`file '${fin}'`)}
fs.writeFileSync(dir+'/list.txt',list.join('\n'));await b.close()})().catch(e=>{console.error(e);process.exit(1)});

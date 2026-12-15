// Capture la photo 1080x1350 en JPEG.
const {chromium}=require('playwright');
const [page,out]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
await p.goto('file://'+page);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
await p.screenshot({path:out,type:'jpeg',quality:90});await b.close()})().catch(e=>{console.error(e);process.exit(1)});

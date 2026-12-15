// node render.js reel.html outdir [fps] [dur] [onlyTimesCSV]
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const [,,html,out,fpsA,durA,only]=process.argv;const fps=+(fpsA||30),dur=+(durA||24);
fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+path.resolve(html));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
const times=only?only.split(',').map(Number):[...Array(Math.round(fps*dur)).keys()].map(i=>i/fps);
let i=0;for(const t of times){await p.evaluate(ms=>{document.getAnimations().forEach(a=>{a.pause();a.currentTime=ms})},t*1000);
await p.screenshot({path:`${out}/f${String(i).padStart(4,'0')}.png`});i++}
await b.close()})();

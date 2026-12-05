// Rendert mosaik.html (3104x4050), schneidet 9 Kacheln 1080x1350 (4:5) und baut die Raster-Vorschau.
// Aufruf: node render.js  (im Ordner)
const {chromium}=require('playwright');const path=require('path');const {execSync}=require('child_process');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:3104,height:4050}});
await p.goto('file://'+path.resolve('mosaik.html'));await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>{for(const el of document.querySelectorAll('.autofit')){const r=document.createRange();r.selectNodeContents(el);const w=r.getBoundingClientRect().width;el.style.fontSize=(parseFloat(getComputedStyle(el).fontSize)*2860/w)+'px'}});await p.waitForTimeout(800);
await p.locator('#m').screenshot({path:'gross.png'});await b.close();
execSync('mkdir -p kacheln');
for(let r=0;r<3;r++)for(let c=0;c<3;c++)execSync(`ffmpeg -v error -y -i gross.png -vf "crop=1080:1350:${c*1012}:${r*1350}" -q:v 2 kacheln/k${r*3+c+1}.jpg`);
execSync(`python3 -c "
from PIL import Image
g=Image.open('gross.png').convert('RGB').crop((34,0,3070,4050));W,H,G=1012,1350,8
o=Image.new('RGB',(3*W+2*G,3*H+2*G))
[o.paste(g.crop((c*W,r*H,(c+1)*W,(r+1)*H)),(c*(W+G),r*(H+G))) for r in range(3) for c in range(3)]
o.resize((o.width//3,o.height//3)).save('vorschau_raster.jpg',quality=88)"`);
})();

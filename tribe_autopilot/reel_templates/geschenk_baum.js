// Aufruf: node geschenk_baum.js <framedir> <teil> <teile> | node geschenk_baum.js <framedir> t 0.0 1.5 ...
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const[,,dir,a,b,...r]=process.argv;fs.mkdirSync(dir,{recursive:true});
const br=await chromium.launch(),p=await br.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/geschenk_baum.html?b='+(process.env.BEAT||.5));await p.evaluate(()=>Promise.all([document.fonts.load('700 50px Osw'),...[...document.images].map(i=>i.decode())]));
const N=Math.floor(await p.evaluate('T')*30),L=a==='t'?[b,...r].map(x=>Math.round(x*30)):[...Array(N).keys()].filter(i=>i%+b==+a);
for(const i of L){await p.evaluate(t=>go(t),i/30);await p.screenshot({path:`${dir}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:97})}console.log(N,L.length);await br.close()})()

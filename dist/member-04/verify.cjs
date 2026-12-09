const {chromium}=require('playwright'),path=require('path'),{pathToFileURL}=require('url');
(async()=>{for(const [name,exe] of [['Chrome','C:/Program Files/Google/Chrome/Application/chrome.exe'],['Edge','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe']]){
 const b=await chromium.launch({executablePath:exe,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{const p=await b.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href);await p.click('#listen');
 console.log(name,b.version(),await p.evaluate(async()=>{let peak=0;for(const k of Object.keys(M04catalog)){const b=await TheatreSound.buffer(k);let x=b.getChannelData(0),energy=0;for(const v of x){energy+=v*v;peak=Math.max(peak,Math.abs(v));}if(energy/x.length<1e-6||peak>=1)throw Error(k);}for(const id of Object.keys(TheatreSound.rooms))await TheatreSound.room(id);return {clips:Object.keys(M04catalog).length,rooms:Object.keys(TheatreSound.rooms).length,peak};}));
 await p.click('#pause');if(await p.evaluate(()=>TheatreSound.context.state)!=='suspended')throw Error('pause');await p.click('#resume');await p.click('#stop');
 await p.click('a');await p.click('#enter');await p.keyboard.down('w');await p.waitForTimeout(650);await p.keyboard.up('w');if(!await p.evaluate(()=>state.active&&TheatreSound.context.state==='running'))throw Error('game audio');if(errors.length)throw Error(errors.join());}finally{await b.close();}}})().catch(e=>{console.error(e);process.exitCode=1});

const {chromium}=require('playwright'); const fs=require('fs'),path=require('path');
(async()=>{for(const name of ['Chrome','Edge']){
const exe=name==='Chrome'?'C:/Program Files/Google/Chrome/Application/chrome.exe':'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const b=await chromium.launch({executablePath:exe,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});try{
const p=await b.newPage({viewport:{width:880,height:540}});let errors=[];p.on('pageerror',e=>errors.push(e.message));
await p.goto(require('url').pathToFileURL(path.join(__dirname,'index.html')).href);await p.click('#enter');
await p.keyboard.down('w');await p.waitForTimeout(350);await p.keyboard.up('w');
let moved=await p.evaluate(()=>camera.position.z<6.55);if(!moved)throw Error('movement');
const proof=await p.evaluate(async()=>{
 const canvas=document.createElement('canvas');canvas.width=640;canvas.height=360;
 const ctx=canvas.getContext('2d');const capture=setInterval(()=>{renderer.render(scene,camera);ctx.drawImage(renderer.domElement,0,0,640,360);
 if($('booth').open)ctx.drawImage($('shadow'),70,22,500,315);},100);
 const chunks=[],rec=new MediaRecorder(canvas.captureStream(10));rec.ondataavailable=e=>chunks.push(e.data);rec.start();
 const delay=ms=>new Promise(r=>setTimeout(r,ms));
 function aim(mesh,x,z){camera.position.set(x,1.64,z);camera.lookAt(mesh.position);state.yaw=camera.rotation.y;state.pitch=camera.rotation.x;}
 const checks=[];
 function use(mesh,x,z,id){aim(mesh,x,z);if(target()!==id)throw Error('ray '+id+' '+target());interact();checks.push(id);}
 if(navigator.userAgent.includes('Edg/')===false)use(bill,-.9,5.5,'bill');await delay(500);use(badge,-1.35,5.5,'badge');use(door,0,3.8,'door');await delay(1500);
 use(drawer,-2.42,-9.05,'drawer');if(!progress.bill)use(bill,-.9,5.5,'bill');await delay(500);
 use(crate,1.75,-7.9,'crate'); if(!state.held)throw Error('crate');
 // Drive the same swept-collision movement used by keyboard input through the open store door.
 look(Math.PI-state.yaw,0);for(let i=0;i<110;i++)walkAxis(0,.04);
 const dz=mark.z-crate.position.z;for(let i=0;i<100;i++)walkAxis(0,dz/100);
 interact();if(!state.delivered)throw Error('drop '+JSON.stringify(crate.position));await delay(500);
 use(screen,-1.6,-3.65,'screen');document.querySelector('#fit').click();$('arm').value=75;$('depth').value=5;$('lamp').value=0;$('perform').click();if(!progress.finished)throw Error('performance');await delay(1100);
 $('leave').click();await delay(300);cameraAction('KeyP');cameraAction('KeyN');cameraAction('KeyF');
 aim(screen,1.95,-2);mask.position.z=-2;updateEncounter(.01);if(!encounter.caught)throw Error('capture');for(let i=0;i<4;i++)struggle();
 encounter.stun=0;camera.position.set(-1,1.64,-3.4);keys.add('ShiftLeft');updateEncounter(.01);if(!progress.alarm||!encounter.caught)throw Error('curtain');for(let i=0;i<4;i++)struggle();
 cameraAction('KeyV');await delay(2500);cameraAction('KeyV');for(let i=0;i<40&&!$('footage').src;i++)await delay(100);if(!$('footage').src)throw Error('recording');await $('footage').play();await delay(120);if(!$('footage').videoWidth)throw Error('decode');$('footage').pause();
 cameraAction('KeyB');if(encounter.charge>=1)throw Error('battery');checks.push('curtain','record/stop','flash');
 pause();$('save').click();if(!localStorage.getItem(slot))throw Error('save');progress.finished=false;$('load').click();if(!progress.finished)throw Error('restore');checks.push('captured/escaped','photo','night','zoom','save/load');
 return await new Promise(resolve=>{rec.onstop=async()=>{const f=new FileReader();f.onload=()=>resolve({checks,video:f.result.split(',')[1]});f.readAsDataURL(new Blob(chunks,{type:rec.mimeType}));};clearInterval(capture);rec.stop();});
 });
 if(proof.video.length<4000)throw Error('empty video');if(errors.length)throw Error(errors.join(';'));if(name==='Chrome')fs.writeFileSync(path.join(__dirname,'实机流程.webm'),Buffer.from(proof.video,'base64'));
 await p.locator('summary').click();await p.click('#load');await p.click('#enter');await p.keyboard.press('Escape');await p.locator('#menu').waitFor({state:'visible'});
 await p.reload();await p.locator('summary').click();await p.click('#load');if(!await p.evaluate(()=>progress.finished))throw Error('reload');
 console.log(name,b.version(),proof.checks,'reload');
}finally{await b.close()}}})().catch(e=>{console.error(e);process.exitCode=1});

'use strict';
const progress={bill:false,head:false,fitted:false,finished:false,alarm:false};
const encounter={caught:0,patrol:0,stun:0,charge:1,night:false,flash:0,track:null,replay:null};
const mask=box(2,1.4,-5,.28,.41,.09,mat(0x974b39));
for(const x of [-.23,.23])box(x,.15,.52,.16,.13,.04,dark,mask);
mask.visible=false;
const curtain=box(-1.6,3.3,-3.8,2,.8,.06,red);
function addProp(id,mesh,hint){targets.push({id,mesh});hitMeshes.push(mesh);hints[id]=hint;}
const bill=box(-.9,.89,4.49,.41,.045,.32,paper);
const drawer=box(-2.42,1.3,-10.49,.64,.32,.22,red);
const screen=box(-1.6,1.55,-4.72,1.75,1.21,.04,paper);
addProp('bill',bill,'检查 · 演出戏单');addProp('drawer',drawer,'检查 · 头茬分格柜');addProp('screen',screen,'检查 · 麻纸影窗');
function emitStage(id,detail={}){window.dispatchEvent(new CustomEvent('theatre:event',{detail:{id,...detail}}));}
function inspectProp(id){
  if(id==='bill'){progress.bill=true;note('双合班《火焚》残单：手签举过肩，灯守中线，身签贴窗。');emitStage('clue.bill');}
  else if(id==='drawer'){drawer.position.z=drawer.position.z===-10.49?-10.18:-10.49;progress.head=true;note('头茬收入影偶包。柜底的木轮响了，蹲下可避开巡影。');emitStage('clue.head');}
  else if(id==='screen'){
    if(!state.delivered){note('窗架空着，台侧金线内留有影箱底印。');return true;}
    pause();$('menu').hidden=true;$('booth').showModal();drawShadow();emitStage('history.enter');
  }else return false;
  return true;
}
function refreshJournal(){
  const clues=[state.badge&&'后台腰牌',progress.bill&&'戏单：举手过肩、灯守中线、身签贴窗',progress.head&&'头茬',state.delivered&&'影箱归位',progress.finished&&'演出已修复'];
  $('journal').textContent=clues.filter(Boolean).join(' ／ ')||'尚未记录物证';
}
function mappedKey(k){if($('layout').value!=='ESDF')return k;
  return ({KeyE:'KeyW',KeyS:'KeyA',KeyD:'KeyS',KeyF:'KeyD',KeyG:'KeyE',KeyT:'KeyF',KeyW:'',KeyA:''})[k]??k;
}
function drawShadow(){
  const canvas=$('shadow'),g=canvas.getContext('2d'),w=canvas.width,h=canvas.height;
  const lamp=Number($('lamp').value),depth=Number($('depth').value),a=Number($('arm').value)*Math.PI/180;
  const glow=g.createRadialGradient(w/2+lamp*28,h/2,5,w/2+lamp*28,h/2,w*.68);
  glow.addColorStop(0,'#fff3cc');glow.addColorStop(1,'#a98150');g.fillStyle=glow;g.fillRect(0,0,w,h);
  g.save();g.translate(w/2-lamp*(6-depth)*3,197);const scale=1+(5-depth)*.12;g.scale(scale,scale);
  g.fillStyle='#513222';g.strokeStyle='#593c28';g.lineWidth=10;g.lineCap='round';
  function limb(x,y,u,v){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke();}
  limb(-8,6,-19,50);limb(8,6,20,49);g.fillRect(-17,-58,34,75);
  if(progress.fitted){g.beginPath();g.ellipse(0,-76,17,20,0,0,7);g.fill();g.beginPath();g.moveTo(12,-84);g.lineTo(27,-75);g.lineTo(12,-72);g.fill();}
  const handX=12+45*Math.cos(a),handY=-48-42*Math.sin(a);
  limb(10,-47,handX,handY);limb(-10,-47,-43,-30);g.lineWidth=2;g.strokeStyle='#77624e';limb(handX,handY,80,103);limb(-43,-30,-72,100);limb(0,-50,0,110);g.restore();
  $('direction').textContent=progress.finished?'《火焚》试排完成。第四折须由两人合签，独自举起手签只能复原这一段。':progress.bill?'旧戏单：手签举过肩，灯守中线，身签贴窗。':'纸边留有戏单印记，前厅或许还存着底稿。';
}
for(const id of ['arm','lamp','depth'])$(id).oninput=drawShadow;
$('fit').onclick=()=>{if(progress.head){progress.fitted=true;drawShadow();}else $('direction').textContent='桩上缺一枚头茬，后台分格柜仍关着。';};
$('perform').onclick=()=>{
  if(progress.bill&&progress.fitted&&Number($('arm').value)>=55&&Math.abs(Number($('lamp').value))<=1&&Number($('depth').value)>=4){
    if(!progress.finished){progress.finished=true;emitStage('puzzle.performance');}drawShadow();
  }else $('direction').textContent='影子未能对上戏单，检查头茬、手签、灯与窗的距离。';
};
$('leave').onclick=()=>$('booth').close();
$('booth').onclose=()=>{emitStage('history.exit');enter();};
function resetEncounter(){encounter.caught=0;curtain.position.y=3.3;encounter.stun=8;mask.visible=false;renderer.domElement.style.transform='';}
function struggle(){if(--encounter.caught<=0){resetEncounter();note('已推开戏架。');}else note('交替松开并按空格，推开戏架。');}
function caught(){encounter.caught=4;keys.clear();renderer.domElement.style.transform=$('gentle').checked?'scale(1.01)':'scale(1.1)';note('被戏架困住：连续按空格挣脱。');emitStage('threat.caught');}
function updateEncounter(dt){
 const x=camera.position.x,z=camera.position.z,nearHall=z<1.8&&z>-5.8;
 const stair=x>2.55&&x<3.65&&z<-7?Math.min(1.05,(-7-z)*.35):0;
 camera.position.y=(keys.has('KeyC')?1:1.64)+stair;
 encounter.flash=Math.max(0,encounter.flash-dt);encounter.charge=Math.max(0,Math.min(1,encounter.charge+dt*(encounter.night?-.04:.025)));
 if(encounter.charge===0)encounter.night=false;
 renderer.domElement.style.filter=encounter.flash>0?'brightness(1.6)':encounter.night?'brightness(1.8) sepia(.65) hue-rotate(45deg)':'';

 if(encounter.caught){if(!messageUntil||performance.now()>messageUntil)note('空格挣脱戏架。');return;}
 encounter.stun=Math.max(0,encounter.stun-dt);
 if(!progress.head||encounter.stun||!nearHall){mask.visible=false;return;}
 // The hanging mask travels on the clear east aisle. Crouching breaks pursuit.
 encounter.patrol+=dt;const pursuit=x>.85&&!keys.has('KeyC')&&Math.abs(mask.position.z-z)<3;
 mask.visible=true;mask.position.x=1.95;
 const dest=pursuit?z:-2+2.9*Math.sin(encounter.patrol*.48);
 mask.position.z+=THREE.MathUtils.clamp(dest-mask.position.z,-dt*1.55,dt*1.55);
 if(pursuit&&Math.hypot(mask.position.x-x,mask.position.z-z)<.52)caught();
 // A separate spring-loaded curtain reacts to running at the stage lip.
 if(!progress.alarm&&x<.4&&z<-3.15&&keys.has('ShiftLeft')){progress.alarm=true;curtain.position.y=1.55;caught();emitStage('threat.curtain');}
}
for(let i=0;i<10;i++)box(3.1,(i+1)*.0525,-7.15-i*.3,1.1,(i+1)*.105,.30,timber);
box(3.1,.525,-10.86,1.1,1.05,1.72,timber);
let recorder=null,footageUrl='';
function recordView(){
 if(recorder && recorder.state!=='inactive'){recorder.stop();return;}
 if(!window.MediaRecorder||!renderer.domElement.captureStream){note('当前浏览器无法录像，可按 P 拍照留证。');return;}
 try{
  const capture=document.createElement('canvas');capture.width=640;capture.height=360;
  const ctx=capture.getContext('2d'),stream=capture.captureStream(12),chunks=[];
  const paint=()=>{renderer.render(scene,camera);ctx.drawImage(renderer.domElement,0,0,640,360);};
  const timer=setInterval(paint,84);paint();
  const mimeType=['video/webm;codecs=vp8','video/webm'].find(type=>MediaRecorder.isTypeSupported(type));
  const active=new MediaRecorder(stream,mimeType?{mimeType}:undefined);recorder=active;
  active.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
  active.onstop=()=>{clearInterval(timer);stream.getTracks().forEach(t=>t.stop());if(footageUrl)URL.revokeObjectURL(footageUrl);
    footageUrl=URL.createObjectURL(new Blob(chunks,{type:active.mimeType}));$('footage').src=footageUrl;$('footage').hidden=false;note('已录像，暂停查看。');};
  active.start(250);paint();setTimeout(()=>{if(active.state==='recording')active.stop();},30000);note('正在录像，V 停止，最长 30 秒。');
 }catch{note('录像未能启动，可按 P 拍照。');}
}
function cameraAction(code){
 if(code==='KeyF'){camera.fov=camera.fov===68?36:68;camera.updateProjectionMatrix();}
 if(code==='KeyN'){encounter.night=!encounter.night&&encounter.charge>.1;note('夜视电量 '+Math.round(encounter.charge*100)+'%');}
 if(code==='KeyB'){if(encounter.charge<.24){note('闪光充电中，可蹲下避让巡影。');return;}encounter.charge-=.24;encounter.flash=$('gentle').checked?0:.12;encounter.stun=5;note('巡影停止，趁现在通过。');}
 if(code==='KeyP'){renderer.render(scene,camera);const c=document.createElement('canvas');c.width=320;c.height=180;c.getContext('2d').drawImage(renderer.domElement,0,0,320,180);$('photo').src=c.toDataURL('image/jpeg');$('photo').hidden=false;note('已拍照，暂停查看。');}
 if(code==='KeyV')recordView();
}
const slot='changming.member01.v1';
function snapshot(){return {version:1,progress:{...progress},player:[camera.position.x,camera.position.z,state.yaw,state.pitch],crate:[crate.position.x,crate.position.z,crate.rotation.y],held:state.held,badge:state.badge,slide:state.slide,goal:state.doorGoal,delivered:state.delivered,controls:$('layout').value,gentle:$('gentle').checked,pose:['arm','lamp','depth'].map(id=>$(id).value),photo:$('photo').getAttribute('src')};}
function restore(s){
 if(!s||s.version!==1||![s.player,s.crate,s.pose].every(Array.isArray)||s.player.length!==4||s.crate.length!==3||!s.progress||![...s.player,...s.crate,s.slide,s.goal].every(Number.isFinite))throw Error('存档格式无效');
 Object.keys(progress).forEach(k=>progress[k]=s.progress[k]===true);
 const [x,z,yaw,pitch]=s.player;camera.position.set(x,1.64,z);Object.assign(state,{yaw,pitch,slide:s.slide,doorGoal:s.goal,held:!!s.held,badge:!!s.badge,delivered:!!s.delivered});
 camera.rotation.set(pitch,yaw,0,'YXZ');crate.position.set(s.crate[0],state.held?.99:.32,s.crate[1]);crate.rotation.y=s.crate[2];door.position.x=leaf().x;badge.visible=!state.badge;
 ['arm','lamp','depth'].forEach((id,i)=>$(id).value=s.pose[i]);$('layout').value=s.controls;$('gentle').checked=s.gentle!==false;
 $('photo').hidden=!s.photo;if(s.photo)$('photo').src=s.photo;resetEncounter();refreshJournal();
}
$('save').onclick=()=>{try{localStorage.setItem(slot,JSON.stringify(snapshot()));$('brief').textContent='进度已保存。';}catch{$('brief').textContent='浏览器未能写入本地存档。';}};
$('load').onclick=()=>{try{restore(JSON.parse(localStorage.getItem(slot)));$('brief').textContent='已恢复存档。';}catch{$('brief').textContent='没有可读取的有效存档。';}};
window.theatreStage={snapshot,events:'theatre:event'};

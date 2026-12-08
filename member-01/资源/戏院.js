'use strict';
const $ = id => document.getElementById(id);
THREE.ColorManagement.legacyMode=false;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(68,1,.045,42);
let renderer;
try {renderer = new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});}
catch(e){$('brief').textContent='当前浏览器未能启动 WebGL。请在电脑版 Chrome 或 Edge 开启图形加速后重试。';$('enter').disabled=true;throw e;}
document.body.prepend(renderer.domElement);
renderer.outputEncoding=THREE.sRGBEncoding;
renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));
scene.background=new THREE.Color(0x26231d);
scene.fog=new THREE.FogExp2(0x39332b,.033);
scene.add(new THREE.HemisphereLight(0xffe5b9,0x979382,.9));
const sun=new THREE.DirectionalLight(0xffddb0,.55);sun.position.set(-3,7,4);scene.add(sun);
const mat = (color,more={})=>new THREE.MeshStandardMaterial({color,roughness:.86,...more});
const timber=mat(0x573b2e), dark=mat(0x312a24), red=mat(0x814238), brass=mat(0xb69a56,{metalness:.35}), paper=mat(0xf1c485,{emissive:0xef9e4d,emissiveIntensity:.58}), ink=mat(0x34423b);
function texture(draw,w=256,h=256){
  const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);
  const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;return t;
}
let seed=27;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
const floorMap=texture((g,w,h)=>{
  g.fillStyle='#614c3d';g.fillRect(0,0,w,h);
  for(let j=0;j<8;j++){const y=j*32;g.fillStyle=['#765e49','#716052','#685441','#846c52'][j%4];g.fillRect(0,y,w,31);
    g.fillStyle='#392f27';g.fillRect((j*83)%w,y,2,32);
    for(let i=0;i<60;i++){g.fillStyle=rand()>.5?'#dcc09229':'#271e182e';g.fillRect(rand()*w,y+rand()*30,3+rand()*70,.5+rand());}
  }
});floorMap.wrapS=floorMap.wrapT=THREE.RepeatWrapping;floorMap.repeat.set(2,6);
const plasterMap=texture((g,w,h)=>{g.fillStyle='#ae9b7c';g.fillRect(0,0,w,h);
  for(let i=0;i<4200;i++){g.fillStyle=rand()>.4?'#6256431b':'#e4dabe26';g.fillRect(rand()*w,rand()*h,1+rand()*7,1+rand()*4);}
  for(let i=0;i<14;i++){let x=rand()*w,y=rand()*h;g.strokeStyle='#59493446';g.beginPath();g.moveTo(x,y);for(let k=0;k<4;k++){x+=(rand()-.52)*9;y+=rand()*5;g.lineTo(x,y);}g.stroke();}
});
const plaster=mat(0xe3dbcb,{map:plasterMap});
const unit=new THREE.BoxGeometry(1,1,1), obstacles=[], targets=[];
function box(x,y,z,w,h,d,m,parent=scene){const o=new THREE.Mesh(unit,m);o.position.set(x,y,z);o.scale.set(w,h,d);parent.add(o);return o;}
function solid(x,z,w,d,h,m,y=h/2){const mesh=box(x,y,z,w,h,d,m);obstacles.push({x,z,w,d,mesh});return mesh;}
function textboard(txt,w,h,bg='#373e35',fg='#e0c68e'){
  const map=texture((g,a,b)=>{g.fillStyle=bg;g.fillRect(0,0,a,b);g.strokeStyle=fg;g.lineWidth=3;g.strokeRect(9,9,a-18,b-18);g.fillStyle=fg;g.font='bold '+Math.floor(b*.47)+'px KaiTi,serif';g.textAlign='center';g.textBaseline='middle';g.fillText(txt,a/2,b*.53,a*.9);},512,144);
  return new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat(0xffffff,{map}));
}
function sign(txt,x,y,z,w,h){const s=textboard(txt,w,h);s.position.set(x,y,z);scene.add(s);}
const floor=new THREE.Mesh(new THREE.PlaneGeometry(8,20),mat(0xffffff,{map:floorMap}));floor.rotation.x=-Math.PI/2;floor.position.z=-2;scene.add(floor);
function wallsAt(z,openX){let left=openX-.85,right=openX+.85;solid((-4+left)/2,z,left+4,.24,4.4,plaster);solid((4+right)/2,z,4-right,.24,4.4,plaster);
  box(openX,3.54,z,1.7,1.72,.24,plaster);for(const a of [left-.07,right+.07])box(a,1.36,z,.14,2.72,.34,timber);
  box(openX,2.73,z,1.98,.16,.34,timber);}
solid(-4.12,-2,.24,20.48,4.4,plaster);solid(4.12,-2,.24,20.48,4.4,plaster);
solid(0,-12.12,8,.24,4.4,plaster);solid(0,8.12,8,.24,4.4,plaster);
wallsAt(2,0);wallsAt(-6,2);box(0,4.49,-2,8.24,.18,20.4,dark);
for(const z of [7,4,1,-2,-5,-8,-11]){
  box(0,4.19,z,8,.32,.17,timber);
  for(const x of [-3.91,3.91]){solid(x,z,.18,.2,4.2,timber);box(x,3.91,z,.42,.16,.24,red);}
}
for(const x of [-3.97,3.97]){box(x,.55,-2,.06,1.1,20,timber);box(x,1.12,-2,.08,.07,20,brass);}
function lantern(x,y,z){
  box(x,(4.4+y)/2,z,.035,4.4-y,.035,dark);
  box(x,y,z,.46,.51,.46,paper);
  for(const d of [-.26,.26])box(x,y+d,z,.54,.065,.54,timber);
  for(const dx of [-.22,.22])for(const dz of [-.22,.22])box(x+dx,y,z+dz,.03,.5,.03,timber);
  box(x,y-.43,z,.04,.3,.04,red);
  const l=new THREE.PointLight(0xffb86b,1.15,9,1.75);l.position.set(x,y-.38,z);scene.add(l);
}
lantern(.2,3.25,4.9);lantern(-1.15,3.5,-1.8);lantern(1.2,3.24,-9.3);
function table(x,z,w,d,h){
  solid(x,z,w,d,h,timber,h/2).visible=false;
  box(x,h-.06,z,w,.12,d,timber);
  for(const dx of [-1,1])for(const dz of [-1,1])box(x+dx*(w/2-.09),h/2-.06,z+dz*(d/2-.09),.11,h-.12,.11,dark);
  box(x,h-.22,z,w-.1,.14,d-.1,red);
}
table(-1.35,4.45,1.55,.75,.86);
sign('长 明 戏 院',0,3.37,2.15,2.26,.57);sign('道 具 库',2,3.14,-5.85,1.45,.42);
// A playable section of the old theatre, with the original shadow screen mounted on a timber stage.
solid(-1.65,-5.02,4.08,1.65,.48,timber);
box(-1.62,2,-5.83,3.85,2.25,.095,dark);
const panel=new THREE.Mesh(new THREE.PlaneGeometry(3.62,1.97),mat(0xc5a273));panel.position.set(-1.62,2,-5.77);scene.add(panel);
new THREE.TextureLoader().load(oldScreenImage,t=>{t.encoding=THREE.sRGBEncoding;panel.material.map=t;panel.material.color.setHex(0xffefcf);panel.material.needsUpdate=true;});
for(const x of [-3.63,.38]){box(x,1.9,-5.67,.19,2.85,.19,red);box(x,3.34,-5.67,.3,.13,.27,brass);}
table(-2.75,-1.85,1.55,.48,.53);table(-2.75,.05,1.55,.48,.53);
table(-2.4,-10.85,2.7,.8,1.08);
for(let i=0;i<3;i++){box(-3.18+i*.76,1.31,-10.85,.69,.46,.54,ink);box(-3.18+i*.76,1.48,-10.85,.71,.06,.56,timber);}
sign('库 藏',-2.42,2,-11.98,1.68,.5);
const door=box(0,1.29,2.22,1.68,2.58,.105,red);
// The leaf runs on the lobby side of the partition. Children use normalized leaf coordinates.
for(const x of [-.42,.42])box(x,0,0,.055,1,.99,timber,door);
for(const y of [-.4,-.12,.4])box(0,y,.35,.86,.035,.64,brass,door);
for(let i=-3;i<=3;i++)box(i*.089,.14,.42,.018,.45,.35,timber,door);
box(.31,-.04,.76,.06,.067,.62,brass,door);targets.push({mesh:door,id:'door'});
const badge=box(-1.35,.92,4.45,.27,.11,.19,brass);
box(0,.52,0,.65,.1,.62,ink,badge);targets.push({mesh:badge,id:'badge'});
const crate=box(1.75,.32,-8.8,.82,.64,.56,ink);
for(const x of [-.32,.32])box(x,0,0,.065,1.018,1.018,brass,crate);
box(0,.32,0,1.01,.06,1.01,timber,crate);box(0,.12,.52,.16,.25,.08,brass,crate);targets.push({mesh:crate,id:'crate'});
const mark={x:1.85,z:-3.15};
for(const d of [-1,1]){box(mark.x+d*.63,.012,mark.z,.035,.015,1.13,brass);box(mark.x,.012,mark.z+d*.55,1.28,.015,.035,brass);}
const contact=texture((g,w,h)=>{const s=g.createRadialGradient(w/2,h/2,0,w/2,h/2,w*.49);s.addColorStop(0,'rgba(20,12,7,.54)');s.addColorStop(.57,'rgba(20,12,7,.28)');s.addColorStop(1,'rgba(20,12,7,0)');g.fillStyle=s;g.fillRect(0,0,w,h);},64,64);
function floorShadow(x,z,w,d){const mesh=new THREE.Mesh(new THREE.PlaneGeometry(w,d),new THREE.MeshBasicMaterial({map:contact,transparent:true,depthWrite:false}));mesh.rotation.x=-Math.PI/2;mesh.position.set(x,.005,z);scene.add(mesh);return mesh;}
for(const [x,z,w,d] of [[-1.35,4.45,2.4,1.5],[-2.75,-1.85,2.2,1.1],[-2.75,.05,2.2,1.1],[-1.65,-5.02,5.6,2.6],[-2.4,-10.85,3.6,1.5]])floorShadow(x,z,w,d);
const caseShadow=floorShadow(crate.position.x,crate.position.z,1.42,1.03);
camera.position.set(0,1.64,6.55);camera.rotation.order='YXZ';
const keys=new Set(), ray=new THREE.Raycaster(), center=new THREE.Vector2();
const state={active:false,badge:false,held:false,delivered:false,slide:0,doorGoal:0,yaw:0,pitch:0};
const radius=.23, reach=2.45;
const actor=()=>({x:camera.position.x,z:camera.position.z,w:radius*2,d:radius*2});
const leaf=(slide=state.slide)=>({x:-1.85*slide,z:2.22,w:1.68,d:.17});
function bounds(x,z,angle){const c=Math.abs(Math.cos(angle)),s=Math.abs(Math.sin(angle));return {x,z,w:.84*c+.58*s,d:.84*s+.58*c};}
const crateBox=()=>bounds(crate.position.x,crate.position.z,crate.rotation.y);
function overlaps(a,b){return Math.abs(a.x-b.x)*2<a.w+b.w && Math.abs(a.z-b.z)*2<a.d+b.d;}
function blocked(box){return obstacles.some(o=>overlaps(o,box))||overlaps(leaf(),box);}
function carryAt(x,z,yaw){return {x:x-Math.sin(yaw)*.92,z:z-Math.cos(yaw)*.92};}
function canCarryTo(dest,angle){
  const dx=dest.x-crate.position.x,dz=dest.z-crate.position.z;
  const steps=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.065));
  for(let i=1;i<=steps;i++)if(blocked(bounds(crate.position.x+dx*i/steps,crate.position.z+dz*i/steps,angle)))return false;
  return true;
}
function putInHand(p){crate.position.set(p.x,.99,p.z);}
function walkAxis(dx,dz){
  const next=actor();next.x+=dx;next.z+=dz;
  if(blocked(next)||(!state.held&&overlaps(next,crateBox())))return;
  if(state.held){const p=carryAt(next.x,next.z,state.yaw);if(!canCarryTo(p,crate.rotation.y))return;putInHand(p);}
  camera.position.x=next.x;camera.position.z=next.z;
}
function look(horizontal,vertical){
  const steps=Math.max(1,Math.ceil(Math.abs(horizontal)/.08)),step=horizontal/steps;
  for(let i=0;i<steps;i++){const yaw=state.yaw+step;
    if(state.held){const p=carryAt(camera.position.x,camera.position.z,yaw);if(!canCarryTo(p,crate.rotation.y))break;putInHand(p);}
    state.yaw=yaw;
  }
  state.pitch=THREE.MathUtils.clamp(state.pitch+vertical,-1.24,1.24);camera.rotation.set(state.pitch,state.yaw,0,'YXZ');
}
const hitMeshes=[...obstacles.map(o=>o.mesh),...targets.map(t=>t.mesh)];
function target(){
  camera.updateMatrixWorld();scene.updateMatrixWorld();ray.setFromCamera(center,camera);ray.far=reach;
  const hits=ray.intersectObjects(hitMeshes,false);
  for(const h of hits){if(!h.object.visible && h.object===badge)continue;
    return targets.find(t=>t.mesh===h.object)?.id||'';}return '';
}
let messageUntil=0, videoUrl='',localUrl='';
function note(msg){$('note').textContent=msg;messageUntil=performance.now()+2400;}
function pause(){state.active=false;keys.clear();$('hud').hidden=true;$('menu').hidden=false;$('enter').textContent='继续探索';refreshJournal();if(document.pointerLockElement)document.exitPointerLock();}
function enter(){
  state.active=true;$('menu').hidden=true;$('hud').hidden=false;
  try{const result=renderer.domElement.requestPointerLock?.();result?.catch(()=>{});}catch{}
}
function videoEnd(){const v=$('film');v.pause();v.removeAttribute('src');v.load();$('cinema').hidden=true;pause();}
window.theatreVideo={setSource(url){videoUrl=String(url||'');}};
$('clip').onchange=e=>{if(!e.target.files[0])return;if(localUrl)URL.revokeObjectURL(localUrl);localUrl=URL.createObjectURL(e.target.files[0]);window.theatreVideo.setSource(localUrl);$('brief').textContent='已选过场：'+e.target.files[0].name+'。道具箱首次归位时播放。';};
$('film').onended=videoEnd;$('skip').onclick=videoEnd;
$('film').onerror=()=>{if(!$('cinema').hidden){videoEnd();$('brief').textContent='此视频无法解码。箱子已归位，可以继续探索。';}};
function cue(){
  if(state.delivered)return;state.delivered=true;
  window.dispatchEvent(new CustomEvent('theatre:video-cue',{detail:{id:'case-returned',room:'main-hall'}}));
  if(!videoUrl){note('箱已归位。戏台那头，传来第一声锣。');return;}
  pause();$('menu').hidden=true;$('cinema').hidden=false;$('film').src=videoUrl;$('film').play().catch(()=>{videoEnd();$('brief').textContent='视频未能播放，可继续探索。';});
}
function interact(){
  if(!state.active)return;
  if(state.held){
    if(blocked(crateBox())||overlaps(crateBox(),actor())){note('这里放不下箱子。');return;}
    state.held=false;crate.position.y=.32;
    const b=crateBox();if(Math.abs(b.x-mark.x)+b.w/2<=.65&&Math.abs(b.z-mark.z)+b.d/2<=.57)cue();else note('道具箱已放下。');
    return;
  }
  const id=target();
  if(inspectProp(id))return;
  if(id==='door'){if(!state.badge){note('门上留着一道腰牌大小的凹痕。');return;}state.doorGoal=1-state.doorGoal;}
  if(id==='badge'){state.badge=true;badge.visible=false;note('已收起后台腰牌。');}
  if(id==='crate'){const p=carryAt(camera.position.x,camera.position.z,state.yaw);if(!canCarryTo(p,crate.rotation.y)){note('换个方向托起箱子。');return;}putInHand(p);state.held=true;}
}
function rotateCrate(dir){
  if(!state.held)return;
  const a=crate.rotation.y;
  for(let i=1;i<=8;i++){const b=bounds(crate.position.x,crate.position.z,a+dir*i*Math.PI/96);if(blocked(b)||overlaps(b,actor())){note('箱角碰到了障碍。');return;}}
  crate.rotation.y=a+dir*Math.PI/12;
}
function tick(dt){
  const dir=Math.sign(state.doorGoal-state.slide),v=THREE.MathUtils.clamp(state.slide+dir*dt,0,1);
  if(dir){const b=leaf(v);if(overlaps(b,actor())||overlaps(b,crateBox())){state.doorGoal=dir>0?0:1;note('门轨被挡住了。');}else{state.slide=v;door.position.x=b.x;}}
  const turn=Number(keys.has('ArrowLeft'))-Number(keys.has('ArrowRight')),tilt=Number(keys.has('ArrowUp'))-Number(keys.has('ArrowDown'));
  if(turn||tilt)look(turn*dt*1.65,tilt*dt*1.35);
  const forward=Number(keys.has('KeyW'))-Number(keys.has('KeyS')),side=Number(keys.has('KeyD'))-Number(keys.has('KeyA'));
  const len=Math.hypot(forward,side);
  updateEncounter(dt);
  if(encounter.caught)return;
  if(len){const speed=(keys.has('KeyC')?1.15:state.held?1.85:keys.has('ShiftLeft')?4.2:2.75)*dt/len,c=Math.cos(state.yaw),s=Math.sin(state.yaw);
    walkAxis((side*c-forward*s)*speed,0);walkAxis(0,(-forward*c-side*s)*speed);}
}
let captured=false,drag=false;
$('enter').onclick=enter;
document.addEventListener('pointerlockchange',()=>{const locked=!!document.pointerLockElement;if(captured&&!locked&&state.active)pause();captured=locked;});
renderer.domElement.onpointerdown=e=>{if(state.active&&!captured){drag=true;renderer.domElement.setPointerCapture(e.pointerId);}};
renderer.domElement.onlostpointercapture=()=>drag=false;
document.addEventListener('pointermove',e=>{if(state.active&&(captured||drag))look(-e.movementX*.0024,-e.movementY*.0024);});
document.addEventListener('keydown',e=>{if(!state.active)return;
  const code=mappedKey(e.code);
  if(['ShiftLeft','KeyC','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyE','KeyQ','KeyR','KeyA','KeyS','KeyW','KeyD','Escape'].includes(code)){e.preventDefault();keys.add(code);}
  if(e.repeat)return;if(encounter.caught){if(code==='Space')struggle();if(code==='Escape')pause();return;} cameraAction(code);if(code==='KeyE')interact();if(e.code==='KeyQ'||e.code==='KeyR')rotateCrate(e.code==='KeyQ'?1:-1);if(e.code==='Escape')pause();
});
document.addEventListener('keyup',e=>keys.delete(mappedKey(e.code)));window.addEventListener('blur',()=>{if(state.active)pause();});
function resize(){camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);}
window.addEventListener('resize',resize);resize();
const hints={badge:'E　拾取后台腰牌',door:'E　推拉木门',crate:'E　托起道具箱'};
let last=performance.now();
function frame(now){
  const dt=Math.min(.12,(now-last)/1000);last=now;
  if(state.active){const steps=Math.max(1,Math.ceil(dt*90));for(let i=0;i<steps;i++)tick(dt/steps);
    $('zone').textContent=camera.position.z>2?'前厅':camera.position.z< -6?'后台 · 道具库':'正厅 · 戏台';
    $('hint').textContent=state.held?'Q / R　旋转　　E　放下':hints[target()]||'';
    if(now>messageUntil)$('note').textContent='';
  }
  caseShadow.position.x=crate.position.x;caseShadow.position.z=crate.position.z;caseShadow.rotation.z=crate.rotation.y;caseShadow.material.opacity=state.held?.4:1;
  renderer.render(scene,camera);requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

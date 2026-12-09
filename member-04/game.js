(()=>{
const a=TheatreSound;let lastRoom='',prev=null,steps=0,foot=0,score='',opened=false;
const map={'clue.bill':'paper','clue.head':'drawer','history.enter':'history','history.exit':'relief','puzzle.performance':'finale','threat.caught':'capture','threat.curtain':'curtain','video.opening':'opening','video.memory':'memory','video.history':'history','video.truth':'truth','video.finale':'finale','threat.fail':'fail'};
function cue(id){const clip=map[id];if(clip)a.play(clip,'scene',{level:id.startsWith('threat')&&$('gentle').checked?.35:.8});}
window.addEventListener('theatre:event',e=>cue(e.detail.id));
$('enter').addEventListener('click',async()=>{await a.unlock();if(!opened){cue('video.opening');opened=true;}});
$('film').addEventListener('playing',()=>{a.allStop();a.play('memory','video',{level:.26});});
for(const event of ['pause','ended','error','emptied'])$('film').addEventListener(event,()=>a.stop('video'));
$('booth').addEventListener('close',()=>a.stop('scene'));
for(const id of ['arm','depth','lamp']){let last=0;$(id).addEventListener('input',()=>{if(performance.now()-last>150){a.play(id==='lamp'?'lamp':'sign');last=performance.now()}});}
$('fit').addEventListener('click',()=>{if(progress.fitted)a.play('puppet')});
const setting=document.createElement('label');setting.textContent='游戏音量 ';const slider=document.createElement('input');Object.assign(slider,{type:'range',min:0,max:100,value:52});setting.append(slider);$('menu').querySelector('details').append(setting);slider.oninput=()=>a.volume(slider.value/100);
function tick(){requestAnimationFrame(tick);if(!a.context)return;
 const x=camera.position.x,z=camera.position.z,room=z>2?'R02':z< -6?'R09':'R06',booth=$('booth').open;
 if(!state.active&&!booth){if(lastRoom){a.stop('room');a.stop('score');lastRoom='';score='';}prev=null;steps=0;return;}
 if(lastRoom!==room){a.room(room);lastRoom=room;}
 const source=room==='R06'?[-1.6,-4.7]:room==='R09'?[-2.4,-10.5]:[0,2.2];
 const dx=source[0]-x,dz=source[1]-z,c=Math.cos(state.yaw),sn=Math.sin(state.yaw);
 a.position('room',dx*c-dz*sn,dx*sn+dz*c,room==='R02'&&state.slide<.5);
 const dist=Math.hypot(mask.position.x-x,mask.position.z-z);
 const next=booth?'puzzle':mask.visible&&!encounter.caught?(dist<1.8?'chase':dist<3?'approach':'patrol'):'explore';
 if(score!==next){a.play(next,'score',{loop:true,level:next==='chase'?.38:.25});score=next;}
 if(prev){let d=Math.hypot(x-prev.x,z-prev.z);if(d<1)steps+=d;
 if(steps>.85){steps=0;a.play(z<-7&&x>2.55?'stair':room==='R02'?'stone':(++foot%2?'wood':'wood2'),'step');}
 if(prev.goal!==state.doorGoal)a.play(state.doorGoal?'open':'close');
 if(prev.held!==state.held)a.play(state.held?'puppet':'crate');
 if(prev.caught>encounter.caught)a.play(encounter.caught?'struggle':'relief');}
 prev={x,z,goal:state.doorGoal,held:state.held,caught:encounter.caught};
}requestAnimationFrame(tick);
})();

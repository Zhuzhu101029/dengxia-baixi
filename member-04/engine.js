'use strict';
window.TheatreSound=(()=>{
 let ctx,master,vol=.52;const buffers=new Map(),active=new Map(),epochs=new Map();
 const names='戏院正门 接待大厅 售票账房 值守门房 后勤室 观戏大厅 长明戏台 戏台后台 影箱库 刻影工坊 师傅旧居 乐器排练房 杂物间 弟子居室 藏影阁 二层观戏廊 地下储藏室 封存室 设备室 戏班档案室 旧排练室 戏服储藏室 灯光控制室 旧休息室 维修间 封闭包厢 旧器材库 旧道具修理室 废弃机房 清洁杂物间 封闭储物间 地下配电室 管线检修室'.split(' ');
 const rooms=Object.fromEntries(names.map((name,i)=>{const n=i+1,large=[2,6,7,12,16].includes(n);return ['R'+String(n).padStart(2,'0'),{name,bed:[19,29,32,33].includes(n)?'motor':[6,7,12,16].includes(n)?'far':'wind',x:large?-2:.8,z:large?-4:-2,wall:!large&&n!==1,echo:large?.13:.045}]}));
 async function unlock(){if(!ctx){ctx=new AudioContext();master=ctx.createGain();master.gain.value=vol;const limit=ctx.createDynamicsCompressor();limit.threshold.value=-12;master.connect(limit).connect(ctx.destination);}await ctx.resume();}
 function buffer(id){if(!buffers.has(id)){let b=Uint8Array.from(atob(M04clips[id]),c=>c.charCodeAt(0));buffers.set(id,ctx.decodeAudioData(b.buffer));}return buffers.get(id);}
 function stop(bus){epochs.set(bus,(epochs.get(bus)||0)+1);let v=active.get(bus);if(v){v.g.gain.setTargetAtTime(0,ctx.currentTime,.033);try{v.s.stop(ctx.currentTime+.18)}catch{} active.delete(bus);}}
 async function play(id,bus='fx:'+id,opt={}){if(!ctx||!M04clips[id])return;stop(bus);let token=epochs.get(bus),b=await buffer(id);if(token!==epochs.get(bus))return;
 const s=ctx.createBufferSource(),g=ctx.createGain(),pan=ctx.createStereoPanner(),filter=ctx.createBiquadFilter(),delay=ctx.createDelay(),wet=ctx.createGain();
 s.buffer=b;s.loop=opt.loop??false;filter.type='lowpass';filter.frequency.value=opt.wall?1450:15000;pan.pan.value=Math.max(-1,Math.min(1,(opt.x||0)/4));let level=(opt.level??.8)/(1+.18*Math.hypot(opt.x||0,opt.z||0));g.gain.value=0;g.gain.setTargetAtTime(level,ctx.currentTime,.025);
 s.connect(filter).connect(pan).connect(g).connect(master);delay.delayTime.value=.09;wet.gain.value=opt.echo??.06;pan.connect(delay).connect(wet).connect(g);active.set(bus,{s,g,pan,filter});s.onended=()=>{if(active.get(bus)?.s===s)active.delete(bus);[s,g,pan,filter,delay,wet].forEach(n=>n.disconnect());};s.start();}
 return {rooms,unlock,buffer,play,stop,allStop(){for(const k of epochs.keys())stop(k)},volume(v){vol=Math.max(0,Math.min(1,v));if(master)master.gain.setTargetAtTime(vol,ctx.currentTime,.03)},position(bus,x,z,wall){const v=active.get(bus);if(!v)return;v.pan.pan.setTargetAtTime(Math.max(-1,Math.min(1,x/4)),ctx.currentTime,.08);v.g.gain.setTargetAtTime(.48/(1+.18*Math.hypot(x,z)),ctx.currentTime,.08);v.filter.frequency.setTargetAtTime(wall?1450:15000,ctx.currentTime,.08)},room(id){let r=rooms[id];return play(r.bed,'room',{...r,loop:true,level:.48})},get context(){return ctx}};
})();

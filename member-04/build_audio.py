"""Build with NumPy and FFmpeg. Supply the two credited source ZIPs in order."""
import base64, csv, hashlib, json, shutil, subprocess, sys, tempfile, wave, zipfile
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent
A = D/'audio'
A.mkdir(exist_ok=True)
ff, steps, rpg = sys.argv[1:]
sr = 32000
rng = np.random.default_rng(4104)
catalog, packed = {}, {}
def render(id, label, x, src, loop=False, peak=.52):
    x=np.array(x,dtype=float); x-=x.mean()
    n=min(len(x)//3, int(sr*(.14 if loop else .009)))
    fade=np.linspace(0,1,n)**2
    x[:n]*=fade; x[-n:]*=fade[::-1]
    x*=min(peak/max(abs(x).max(),1e-8),.105/max(np.sqrt(np.mean(x*x)),1e-8))
    path=A/(id+'.wav')
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,sr,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes())
    ogg=path.with_suffix('.ogg')
    subprocess.run([ff,'-loglevel','error','-y','-i',str(path),'-c:a','libvorbis','-q:a','5',str(ogg)],check=True)
    packed[id]=base64.b64encode(ogg.read_bytes()).decode()
    catalog[id]=dict(label=label,origin=src,loop=loop,seconds=round(len(x)/sr,3),peakDb=round(20*np.log10(abs(x).max()),2),version=1)
def decode(z,name):
    data=z.read(name)
    raw=subprocess.check_output([ff,'-v','error','-i','pipe:0','-ac','1','-ar',str(sr),'-f','f32le','pipe:1'],input=data)
    x=np.frombuffer(raw,'<f4')
    edges=np.flatnonzero(abs(x)>.016*max(abs(x)))
    return x[max(0,edges[0]-320):min(len(x),edges[-1]+640)]
def stamp(out,part,sec,gain=1):
    start=int(sr*sec);n=min(len(part),len(out)-start)
    if n>0:out[start:start+n]+=part[:n]*gain
with zipfile.ZipFile(steps) as z:
    for id,label,file in [('wood','木地板','wood01'),('wood2','木地板第二步','wood02'),('stone','石地','stone01'),('stair','木梯踏步','wood03')]:
        x=decode(z,file+'.ogg')
        render(id,label,x,'TinyWorlds / '+file+'.ogg')
with zipfile.ZipFile(rpg) as z:
    (D/'Kenney-license.txt').write_bytes(z.read('license.txt'))
    for id,label,file in [('open','旧门开启','doorOpen_1'),('close','旧门合拢','doorClose_2'),('window','窗框轻响','creak2'),('drawer','抽屉滑轨','creak3'),('paper','翻动戏单','bookFlip1'),('puppet','影人皮件','handleSmallLeather'),('crate','木箱落地','bookPlace3'),('lamp','灯扣','metalClick'),('latch','机关锁舌','metalLatch'),('timber','梁木吱响','creak1'),('cloth','幕布牵动','cloth3')]:
        render(id,label,decode(z,'OGG/'+file+'.ogg'),'Kenney / OGG/'+file+'.ogg')
def note(freq,dur,kind):
    t=np.arange(round(sr*dur))/sr
    phase=2*np.pi*freq*t+.06*np.sin(2*np.pi*4*t)
    if kind=='reed':
        return (np.sin(phase)+.25*np.sin(2*phase)+.10*np.sin(3*phase))*np.minimum(1,t/.09)*np.minimum(1,(dur-t)/.18)*np.exp(-t*.9)
    return (np.sin(phase)+.36*np.sin(2.003*phase)+.16*np.sin(3.99*phase))*np.minimum(1,t/.018)*np.exp(-t*(5 if kind=='pluck' else 3))
def score(id,label,tones,beat,kind,loop=False):
    out=np.zeros(round(sr*(len(tones)*beat+1.6)))
    for i,m in enumerate(tones):
        if m:
            part=note(440*2**((m-69)/12),min(1.8,beat*1.55),kind)
            stamp(out,part,i*beat,.72 if i%3 else .92)
            stamp(out,part,i*beat+.19,.12)
            if kind=='pluck' and i%4==0:stamp(out,note(110,1.4,'bell'),i*beat,.25)
    render(id,label,out,'原创 / 数字作曲与合成',loop,.38)
for args in [
('far','远台排练',[62,0,69,67,0,64,62,0],.81,'reed',True),
('opening','初入戏院',[50,0,57,0,53,0,52,0],1.05,'pluck',False),
('explore','空厅探查',[50,0,0,57,0,62,0,0,55,0,0,0],1.22,'pluck',True),
('memory','物证回忆',[69,67,64,0,62,64,0,57],.66,'reed',False),
('history','入旧时',[57,62,64,67,0,64],.58,'bell',False),
('truth','线索归拢',[52,59,64,0,67,64,59,52],.88,'pluck',False),
('finale','复原演出',[62,64,67,69,0,74,71,69,67,64,62,0,57,62,0,0],.51,'reed',False),
('puzzle','纸窗试签',[62,0,69,0,64,0,0,0],.72,'pluck',True),
('patrol','巡影轮轴',[43,0,50,0,0,43],.55,'pluck',True),
('approach','巡影迫近',[47,50,47,0],.34,'pluck',True),
('chase','追逐',[43,50,43,55,45,52,45,57],.235,'pluck',True),
('capture','轮轴卡住',[47,42,38],.17,'bell',False),
('struggle','挣脱扳动',[52,58],.11,'pluck',False),
('relief','脱离追逐',[55,62,67],.33,'pluck',False),
('fail','失败回落',[50,47,40],.36,'pluck',False),
('sign','手签反馈',[74],.20,'pluck',False),
('curtain','幕架弹落',[55,42,38,0],.15,'bell',False)]:score(*args)
t=np.arange(sr*12)/sr
noise=np.interp(t,np.arange(12*900+1)/900,rng.normal(size=12*900+1))
render('wind','门缝微风',noise*(.55+.22*np.cos(2*np.pi*t/12)),'原创 / 带限风噪',True,.25)
render('motor','机房低鸣',np.sin(2*np.pi*64*t)*(.7+.15*np.cos(2*np.pi*t*2))+ .16*np.sin(2*np.pi*192*t),'原创 / 调制机械音',True,.22)
(D/'bank.js').write_text('window.M04clips='+json.dumps(packed)+';',encoding='utf8')
(D/'catalog.js').write_text('window.M04catalog='+json.dumps(catalog,ensure_ascii=False,indent=2)+';',encoding='utf8')
print(len(catalog),'assets')


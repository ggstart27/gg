"""Звук: голос + музыка и эффекты, синтезированные numpy. Пишет out/mix.wav (48 кГц стерео)."""
import numpy as np, subprocess, os, sys, wave
from render import START, SFX, TITLE, END, TOTAL, here
SR=48000; N=int(TOTAL*SR)+SR; R=np.random.default_rng(1812)
def T(d): return np.arange(int(d*SR))/SR
def filt(x,lo=0,hi=1e9,sl=1):
    n=len(x); F=np.fft.rfft(x,n+4800); f=np.fft.rfftfreq(n+4800,1/SR)+1e-6
    g=1/np.sqrt(1+(f/hi)**(4*sl)); g*= 1/np.sqrt(1+(lo/f)**(4*sl)) if lo else 1
    return np.fft.irfft(F*g)[:n]
def noise(d): return R.standard_normal(int(d*SR))
def fade(x,a=.01,b=.05):
    x=x.copy(); n=min(int(a*SR),len(x)); m=min(int(b*SR),len(x)); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
def nrm(x,p=1): return x/np.abs(x).max()*p
hz=lambda m:440*2**((m-69)/12)
# ---------- эффекты ----------
def sweep(d,f0,f1,k): t=T(d); f=f1+(f0-f1)*np.exp(-t*k); return np.sin(2*np.pi*np.cumsum(f)/SR)
def wind(d):
    t=T(d); a=filt(noise(d),250,700); b=filt(noise(d),800,1500); return fade(a*(.6+.4*np.sin(t*.9))+b*.5*(.5+.5*np.sin(t*1.7+1)),.5,1.2)
def rain(d): return fade(filt(noise(d),1500,8000)*.7+filt(noise(d),200,600)*.3,.4,1)
def fire(d):
    x=filt(noise(d),80,500)*1.2
    for k in R.integers(0,len(x)-900,int(d*22)): x[k:k+800]+=filt(noise(800/SR),1500,7000)*np.exp(-np.arange(800)/130)*R.uniform(1,6)
    return fade(x,.2,.8)
def water(d): t=T(d); return fade(filt(noise(d),250,1400)*(.7+.3*np.sin(t*2.1)*np.sin(t*.7)),.4,1)
def cannon(d=1.8): t=T(d); return np.tanh(3*(sweep(d,150,38,16)*np.exp(-t*4)+filt(noise(d),30,900)*np.exp(-t*5)*2.2))
def horse(d):
    x=np.zeros(int(d*SR)); t=T(.09); k=np.sin(2*np.pi*190*t*np.exp(-t*4))*np.exp(-t*55)+filt(noise(.09),300,2200)*np.exp(-t*70)*.7
    p=0
    while p<d-.5:
        for q in(0,.11,.22): i=int((p+q)*SR); x[i:i+len(k)]+=k*R.uniform(.7,1)
        p+=.43
    return fade(x,.05,.5)
def march(d):
    x=np.zeros(int(d*SR)); t=T(.16); p=.0
    while p<d-.2:
        k=filt(noise(.16),90,900)*np.exp(-t*32); i=int(p*SR); x[i:i+len(k)]+=k; p+=.5
    return fade(x,.2,.8)
def bell():
    t=T(3); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q) for a,f,q in((1,220,1.1),(.7,441,1.5),(.5,526,1.9),(.4,662,2.4),(.25,884,3.2),(.15,1180,4)))
def bub():
    x=np.zeros(SR)
    for i in range(6): t=T(.09); k=np.sin(2*np.pi*(300+90*i+2600*t)*t)*np.hanning(len(t)); j=int(i*.13*SR); x[j:j+len(k)]+=k
    return x
t6=T(.6)
FX=dict(
 boom=(lambda:np.tanh(2*(sweep(1.1,130,42,18)*np.exp(-T(1.1)*4.5)+filt(noise(1.1),40,1200)*np.exp(-T(1.1)*16))),.5),
 pop=(lambda:fade(sweep(.12,420,980,30)*np.exp(-T(.12)*28),.002,.03),.26),
 tick=(lambda:filt(noise(.05),1800,6000)*np.exp(-T(.05)*120),.24),
 ding=(lambda:(np.sin(2*np.pi*1318*T(1.1))+.5*np.sin(2*np.pi*1976*T(1.1))+.2*np.sin(2*np.pi*3951*T(1.1)))*np.exp(-T(1.1)*5),.2),
 whoosh=(lambda:filt(noise(.5),500,3500)*np.hanning(int(.5*SR))**1.5,.3),
 thud=(lambda:sweep(.4,110,50,20)*np.exp(-T(.4)*12)+filt(noise(.4),60,500)*np.exp(-T(.4)*22)*.8,.42),
 thunder=(lambda:fade(np.tanh(2.5*filt(noise(3),25,260))*np.exp(-T(3)*1.3),.02,.6),.5),
 cannon=(cannon,.4),bell=(bell,.24),bubble=(bub,.22),
 hammer=(lambda:np.sin(2*np.pi*760*T(.18))*np.exp(-T(.18)*40)+filt(noise(.18),700,4000)*np.exp(-T(.18)*70),.2),
 wind=(lambda:wind(6),.13),rain=(lambda:rain(6),.12),fire=(lambda:fire(5.5),.2),water=(lambda:water(8),.15),gallop=(lambda:horse(4.5),.26),march=(lambda:march(5),.22))
# ---------- музыка (ре минор, 100 уд/мин) ----------
BPM=100; B=60/BPM; BAR=4*B
def lp1(x,fc): return filt(x,0,fc)
C={}
def note(kind,m,d):
    k=(kind,m,round(d,3))
    if k in C: return C[k]
    t=T(d); f=hz(m)
    if kind=='pad':
        x=sum(((f*q*t+p)%1*2-1) for q,p in((1,0),(1.004,.3),(.996,.6),(.5,.1))); x=lp1(x,900)*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6)
    elif kind=='bass': x=lp1(np.sign(np.sin(2*np.pi*f*t))*.6+np.sin(2*np.pi*f*t),420)*np.exp(-t*3.2)
    elif kind=='pizz': x=(np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)+.25*np.sin(6*np.pi*f*t))*np.exp(-t*9)
    elif kind=='box': x=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*6))*np.exp(-t*2.6)
    elif kind=='horn': x=lp1(sum(np.sin(2*np.pi*f*h*t+.02*np.sin(5*2*np.pi*t))/h for h in range(1,7)),1300)*np.minimum(1,t/.06)*np.minimum(1,(d-t)/.18)
    C[k]=fade(x,.004,.03); return C[k]
def kick(): t=T(.3); return sweep(.3,120,48,26)*np.exp(-t*13)
def snare(v=1): t=T(.16); return (filt(noise(.16),1200,7000)*np.exp(-t*30)+.5*np.sin(2*np.pi*190*t)*np.exp(-t*34))*v
CH=[(50,(50,53,57)),(46,(50,53,58)),(43,(50,55,58)),(45,(49,52,57)),(50,(50,53,57)),(48,(48,52,55)),(46,(50,53,58)),(45,(49,52,57))]
MEL=[(0,69,1.5),(1.5,70,.5),(2,69,1),(3,65,1),(4,65,1.5),(5.5,67,.5),(6,65,2),(8,62,1),(9,67,1),(10,70,2),(12,69,2),(14,64,2),
     (16,69,1.5),(17.5,70,.5),(18,72,1),(19,69,1),(20,67,1.5),(21.5,65,.5),(22,64,2),(24,65,1),(25,67,1),(26,62,2),(28,64,2),(30,61,2)]
# насыщенность по главам: pad, bass, pizz, drums, box, horn
MOOD=[(1,.8,.6,.5,0,0),(.6,1,.8,1,0,.8),(.9,.8,.8,.35,.0,0),(1,.5,.5,0,.7,0),(.7,1,.6,1.1,0,.7),(.9,.5,.4,.2,.6,0),(1,.8,.5,.55,0,.35),(1.2,.4,0,0,.8,0),(1,.9,.5,.8,0,.5),(1.1,.6,.3,.35,.7,.25)]
def add(buf,x,t,g,pan=0):
    i=int(t*SR); 
    if i>=N: return
    x=x[:N-i]; buf[0,i:i+len(x)]+=x*g*min(1,1-pan); buf[1,i:i+len(x)]+=x*g*min(1,1+pan)
def music():
    dry=np.zeros((2,N)); t=0; bar=0; KK=nrm(kick()); SN=[nrm(snare()) for _ in range(6)]
    while t<TOTAL-.5:
        ch=max([i for i,s in enumerate(START) if s<=t+BAR/2] or [0]); pad,bs,pz,dr,bx,hn=MOOD[ch]
        if t>END-1: pad,bs,pz,dr,bx,hn=.8,1,.8,1,0,.8
        root,tri=CH[bar%8]
        for j,m in enumerate(tri): add(dry,note('pad',m,BAR+.6),t,.045*pad,(j-1)*.5)
        for q in((0,2) if bs<.7 else (0,1.5,2,3)): add(dry,note('bass',root-12,B*1.4),t+q*B,.2*bs)
        if pz:
            for q in range(8): add(dry,note('pizz',tri[(0,2,1,2,0,2,1,2)[q]]+12,.4),t+q*B/2,.055*pz*(1.25 if q%4==0 else 1),.35 if q%2 else -.35)
        if dr:
            for q in(0,2): add(dry,KK,t+q*B,.22*dr)
            pat=[(1,1),(1.5,.4),(1.75,.4),(3,1),(3.5,.5)]+([(3.25,.4),(3.75,.6)] if bar%2 else [])
            for q,v in pat: add(dry,SN[int(q*4)%6],t+q*B,.085*v*dr,.15)
        for s,m,l in MEL:
            if s//4==bar%8:
                if bx: add(dry,note('box',m+12,2.2),t+(s%4)*B,.05*bx,-.2)
                if hn: add(dry,note('horn',m-12,l*B),t+(s%4)*B,.055*hn,.2)
        t+=BAR; bar+=1
    # реверберация
    L=int(1.8*SR); w=np.exp(-np.arange(L)/SR*3.6); n=1<<int(np.ceil(np.log2(N+L))); out=dry.copy()
    for k in range(2):
        ir=filt(R.standard_normal(L)*w,200,4500); ir/=np.sqrt((ir**2).sum()); out[k]+=.28*np.fft.irfft(np.fft.rfft(dry[k],n)*np.fft.rfft(ir,n),n)[:N]
    return out
def env(x,a,b):
    s=SR//100; e=np.abs(x[:len(x)//s*s]).reshape(-1,s).max(1); o=np.zeros_like(e); v=0
    for i,q in enumerate(e): v+= (q-v)*(a if q>v else b); o[i]=v
    return np.interp(np.arange(len(x))/s,np.arange(len(o)),o)
if __name__=='__main__':
    voice=np.zeros(N)
    for i,s in enumerate(START):
        raw=subprocess.check_output(['ffmpeg','-v','error','-i',f'{here}/voice/{i+1:02d}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'])
        x=np.frombuffer(raw,'f4').astype(float); r=np.sqrt((x[np.abs(x)>.02]**2).mean()); k=int(s*SR); voice[k:k+len(x)]+=x*(.13/r)
    voice=filt(voice,75); m=music(); fx=np.zeros((2,N)); cache={}; used=set()
    for t,k in SFX:
        if k not in cache: f,g=FX[k]; cache[k]=nrm(f())*g
        used.add(k); add(fx,cache[k],t,1)
    duck=1-.62*np.clip(env(voice,.5,.035)/.12,0,1); dfx=1-.35*np.clip(env(voice,.5,.06)/.12,0,1)
    m*=duck*1.15; fx*=dfx*.8
    act=env(voice,.5,.06)>.05; L=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
    want=L(voice[act])-14; m*=10**((want-L(m[0][act]))/20)  # музыка на 14 дБ тише голоса, пока он звучит
    print('под голосом: голос %.1f музыка %.1f эффекты %.1f | в паузах музыка %.1f'%(L(voice[act]),L(m[0][act]),L(fx[0][act]),L(m[0][~act])))
    e0=int((END-.3)*SR); e1=e0+int(1.2*SR); m[:,e0:e1]*=np.linspace(1,2.2,e1-e0); m[:,e1:]*=2.2  # финальная заставка без голоса
    rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
    print('голос %.1f  музыка %.1f  эффекты %.1f дБ'%(rms(voice),rms(m[0]),rms(fx[0])),sorted(used))
    mix=voice+m+fx; mix=np.tanh(mix*1.1)/1.1; n=int(TOTAL*SR); mix=mix[:,:n]; f=int(1.2*SR); mix[:,-f:]*=np.linspace(1,0,f)
    os.makedirs(here+'/out',exist_ok=True); w=wave.open(here+'/out/mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix.T/max(1,np.abs(mix).max()),-1,1)*32000).astype('<i2').tobytes()); w.close()

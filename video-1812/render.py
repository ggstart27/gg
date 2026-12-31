import sys,os,json,subprocess,cairo
from multiprocessing import Pool
from art import *; import scenes as S
from art import _layer
FPS=30; here=os.path.dirname(os.path.abspath(__file__))
DUR=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{here}/voice/{i:02d}.mp3'])) for i in range(1,11)]
GAP=.55; START=[]; t=.12
for i,d in enumerate(DUR):
    START.append(t); t+=d+GAP
    if i==0: TITLE=t-GAP+.1; t=TITLE+2.7
END=t; TOTAL=END+14
TL=[]; SFX=[]
for ci,b in enumerate(S.BOARD):
    for j,(a,fn,sx) in enumerate(b):
        s=START[ci]+a if (ci or j) else 0
        e=START[ci]+b[j+1][0] if j+1<len(b) else (TITLE if ci==0 else (START[ci+1] if ci<9 else END))
        TL.append((s,e,fn,ci+1,j==0)); SFX+=[(s+x,k) for x,k in sx]
TL.append((TITLE,START[1],S.title,1,True)); SFX+=[(TITLE,'whoosh'),(TITLE+.05,'boom'),(TITLE+.4,'boom')]
TL.append((END,TOTAL,S.endc,10,True)); TL.sort(key=lambda x:x[0])
CNT=[(START[c-1]+a,v) for c,a,v in S.COUNT]; DT=[(START[c-1]+a,v) for c,a,v in S.DATES]
def counter(t):
    if t<CNT[0][0]: return None,0
    for (a,v),(b,w) in zip(CNT,CNT[1:]):
        if a<=t<b: k=(t-a)/(b-a); return v+(w-v)*k,(v-w)/(b-a)
    return CNT[-1][1],0
def hud(c,t):
    if TITLE<=t<START[1]+.0 or t>=START[9]+40.4 or START[3]+19.9<=t<START[3]+40.3: return
    v,r=counter(t)
    if v is not None:
        n=v*1000; n=round(n/(100 if r>.01 else 1000))*(100 if r>.01 else 1000)
        fast=r>4; q=sin(t*70)*4 if fast else 0; k=cl((t-CNT[0][0])/.35)
        c.save(); c.translate(960+q,54); s=back(k)*.88; c.scale(s,s); rr(c,-290,-44,580,88,26); fs(c,'#e8372c' if fast else INK,6,'#fff'); person(c,-240,44,.165,'french',None,'shock' if fast else 'ok'); text(c,'В СТРОЮ',-202,12,30,'#ffd745',al='l',sh=False); text(c,S.fmt(n),268,20,58,'#fff',al='r',sh=False); c.restore()
    d=None
    for a,s in DT:
        if t>=a: d=s
    if d: 
        w=tw(c,d,34)+50; rr(c,40,28,w,64,18); fs(c,'#fff',6); text(c,d,40+w/2,72,34,INK,sh=False)
def vig(c):
    g=cairo.RadialGradient(W/2,H/2,620,W/2,H/2,1160); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,.05,.02,.1,.42); c.set_source(g); c.paint()
def frame(c,t):
    i=max(k for k,x in enumerate(TL) if x[0]<=t+1e-6); s,e,fn,ch,first=TL[i]; lt=t-s
    c.save(); col(c,INK); c.paint()
    z=1+.035*(1-ease(lt/.22)) if i else 1; c.translate(960,540); c.scale(z,z); c.translate(-960,-540); c.save(); fn(c,lt,e-s); c.restore(); c.restore()
    c.set_source_surface(_layer('vig',vig),0,0); c.paint(); hud(c,t)
    # шторка между главами
    nx=TL[i+1] if i+1<len(TL) else None; k=None
    if nx and nx[4] and nx[0]-t<.2: k=1-(nx[0]-t)/.2; x0,x1=-300,-300+(W+600)*io(k)
    elif first and i and lt<.2: k=lt/.2; x0,x1=-300+(W+600)*io(k),W+300
    if k is not None and x1>x0+5: poly(c,[(x0,0),(x1+120,0),(x1-120,H),(x0-120 if x0>-300 else x0,H)]); col(c,'#e8372c'); c.fill()
    if t<.0: pass
    if t>TOTAL-.6: col(c,INK,(t-TOTAL+.6)/.6); c.paint()
def seg(a):
    k,f0,f1=a; out=f'{here}/out/seg{k:02d}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-threads','1','-crf','19','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s)
    for f in range(f0,f1): c.identity_matrix(); frame(c,f/FPS); s.flush(); p.stdin.write(s.get_data())
    p.stdin.close(); assert p.wait()==0; return out
def still(t,path,w=None):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); frame(cairo.Context(s),t); s.write_to_png(path)
if __name__=='__main__':
    os.makedirs(here+'/out',exist_ok=True); N=int(TOTAL*FPS); M=16
    j=[(k,N*k//M,N*(k+1)//M) for k in range(M)]
    with Pool(4) as p: r=p.map(seg,j,chunksize=1)
    open(here+'/out/list.txt','w').write(''.join(f"file '{x}'\n" for x in r)); print(N,TOTAL)

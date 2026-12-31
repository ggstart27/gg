"""Рисовальные блоки: персонажи, предметы, фоны, погода. Всё вектором, всё — функция времени."""
import cairo, math, random
from math import sin, cos, pi
W,H=1920,1080
INK=(.11,.085,.17)
FONT="Inter Display Black"
def hx(s):
    s=s.lstrip('#'); s=''.join(q*2 for q in s) if len(s)==3 else s
    return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
def mix(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=cl(x); return 1-(1-x)**3
def io(x): x=cl(x); return x*x*(3-2*x)
def back(x):
    x=cl(x); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def rnd(*k): return random.Random(str(k)).random()

def col(c,k,a=1):
    if isinstance(k,str): k=hx(k)
    c.set_source_rgba(*k[:3],a)
def rr(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_sub_path()
    c.arc(x+w-r,y+r,r,-pi/2,0); c.arc(x+w-r,y+h-r,r,0,pi/2); c.arc(x+r,y+h-r,r,pi/2,pi); c.arc(x+r,y+r,r,pi,1.5*pi); c.close_path()
def fs(c,f,lw=7,s=INK,a=1):
    col(c,f,a)
    if lw: c.fill_preserve(); col(c,s,a); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    else: c.fill()
def poly(c,p):
    c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path()
def circ(c,x,y,r): c.new_sub_path(); c.arc(x,y,r,0,2*pi)
def ell(c,x,y,a,b):
    c.save(); c.translate(x,y); c.scale(a,b); c.new_sub_path(); c.arc(0,0,1,0,2*pi); c.restore()
def limb(c,pts,w,k):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww,kk in ((w+13,INK),(w,k)):
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
        col(c,kk); c.set_line_width(ww); c.stroke()
def tw(c,s,size):
    c.select_font_face(FONT,0,1); c.set_font_size(size); return c.text_extents(s).x_advance
def text(c,s,x,y,size,k='#fff',al='c',sh=True,a=1,out=0):
    w=tw(c,s,size); x-= w/2 if al=='c' else (w if al=='r' else 0)
    if sh: col(c,INK,a*.85); c.move_to(x+size*.06,y+size*.07); c.show_text(s)
    if out:
        c.move_to(x,y); c.text_path(s); col(c,INK,a); c.set_line_width(out); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    col(c,k,a); c.move_to(x,y); c.show_text(s); c.new_path(); return w
def pop(c,x,y,k,fn,rot=0):
    if k<=0: return
    c.save(); c.translate(x,y); s=back(k); c.scale(s,s); c.rotate(rot); fn(); c.restore()
def tag(c,s,x,y,size=54,bg='#e8372c',fg='#fff',k=1,rot=0):
    # не заезжать под счётчик вверху экрана
    X,Y=c.user_to_device(x,y); q=c.user_to_device_distance(0,1)[1] or 1; hw=(tw(c,s,size)+size*1.1)/2*q
    if X-hw<1240 and X+hw>680 and Y-size*.85*q<108: y+=(108-Y+size*.85*q)/q
    def f():
        w=tw(c,s,size)+size*1.1; rr(c,-w/2+7,-size*.8+9,w,size*1.6,size*.28); col(c,INK,.6); c.fill()
        rr(c,-w/2,-size*.8,w,size*1.6,size*.28); fs(c,bg,7); text(c,s,0,size*.36,size,fg,sh=False)
    pop(c,x,y,k,f,rot)

# ---------- люди ----------
K=dict(
 french=dict(coat='#2f56c4',leg='#f2ead8',hat='shako',hair='#5b3a26',belt=1),
 jean=dict(coat='#3565dc',leg='#f6eedc',hat='shako',hair='#c9803a',belt=1,scarf='#e8372c'),
 russian=dict(coat='#2f7d4b',leg='#f2ead8',hat='shako',hair='#d9b36a',belt=1),
 napoleon=dict(coat='#8f939e',leg='#f6eedc',hat='bicorne',hair='#3a2a22',vest=1,fat=1.12),
 kutuzov=dict(coat='#235c3a',leg='#e9e2d0',hat='cap',hair='#f1f1f1',fat=1.35,ep=1),
 cossack=dict(coat='#26408c',leg='#26408c',hat='papaha',hair='#4a2f20',beard=1),
 partisan=dict(coat='#a9713f',leg='#5b4a3c',hat='papaha',hair='#7a5230',beard=1),
 moroz=dict(coat='#8fd3f4',leg='#5aa7d8',hat='ice',hair='#ffffff',beard=2,ep=1,skin='#cfe9f8',fat=1.3),
 sapper=dict(coat='#25418f',leg='#25418f',hat='none',hair='#4a2f20',belt=1),
 doctor=dict(coat='#f7f7fb',leg='#3c4460',hat='none',hair='#7b5535',glass=1),
 minard=dict(coat='#4b4054',leg='#4b4054',hat='none',hair='#e8e4de',fat=1.1,glass=1),
 spartan=dict(coat='#b0432f',leg='#d9a27b',hat='spart',hair='#3a2a22',cape='#c22a25'),
)
def face(c,mood,look,blink,skin,hair):
    lx,ly=look
    if mood=='sleep' or blink:
        for s in(-1,1): c.new_path(); c.arc(s*31,-322,17,.15*pi,.85*pi); col(c,INK); c.set_line_width(7); c.stroke()
    else:
        for s in(-1,1):
            R=26 if mood=='shock' else 21
            circ(c,s*31,-326,R); fs(c,'#fff',5)
            circ(c,s*31+lx*8,-326+ly*8,7 if mood=='shock' else 10); col(c,INK); c.fill()
    b={'ok':(0,0),'happy':(-6,0),'sad':(0,-9),'cold':(0,-8),'shock':(-14,0),'angry':(4,11),'sleep':(0,0),'sly':(0,6)}[mood]
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for s in(-1,1):
        c.move_to(s*50,-360+b[0]-b[1]*.6 if mood!='sad' and mood!='cold' else -352); c.line_to(s*15,-360+b[0]+b[1]*(1 if b[1]>0 else 1.0)); col(c,hair if hair not in('#ffffff','#f1f1f1','#e8e4de') else '#9aa3b2'); c.set_line_width(10); c.stroke()
    ell(c,0,-306,9,7); col(c,mix(hx(skin),(.8,.3,.2),.35)); c.fill()
    c.new_path(); col(c,INK); c.set_line_width(7)
    if mood in('ok','sly'): c.move_to(-16,-280); c.curve_to(-5,-273,9,-273,19,-284 if mood=='ok' else -290); c.stroke()
    elif mood=='happy': c.arc(0,-290,24,0,pi); c.close_path(); fs(c,'#8c2431',6)
    elif mood=='shock': ell(c,0,-276,13,17); fs(c,'#8c2431',6)
    elif mood=='sad': c.arc(0,-264,18,1.15*pi,1.85*pi); c.stroke()
    elif mood=='angry': c.move_to(-20,-276); c.line_to(20,-280); c.stroke()
    elif mood=='cold':
        c.move_to(-22,-277)
        for i in range(1,7): c.line_to(-22+i*7.4,-277+(7 if i%2 else -3))
        c.stroke()
    elif mood=='sleep': ell(c,4,-277,8,6); c.stroke()
def person(c,x,y,s=1,kind='french',p=None,mood='ok',flip=False,look=(0,0),blink=False,arms=None,gun=False,rag=0,rot=0,cold=0,hat=True,legs=True):
    """p — фаза шага (радианы) или None. arms=((lx,ly),(rx,ry)) — кисти."""
    k=K[kind]; skin=k.get('skin','#f3c9a2'); fat=k.get('fat',1); coat=k['coat']
    if cold: skin='#%02x%02x%02x'%tuple(int(v*255) for v in mix(hx(skin),(.72,.82,.95),cold*.6)); coat='#%02x%02x%02x'%tuple(int(v*255) for v in mix(hx(coat),(.55,.65,.78),cold*.35))
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(-s if flip else s,s)
    st=0 if p is None else p; mv=p is not None
    bob=abs(sin(st))*9 if mv else 0
    if legs:
        ell(c,0,4,95*fat,15); col(c,INK,.28); c.fill()
    if gun: # ружьё за плечом
        c.save(); c.translate(62*fat,-150-bob); c.rotate(.16); rr(c,-8,-290,16,300,6); fs(c,'#7c5132',6); poly(c,[(-4,-290),(4,-290),(0,-350)]); fs(c,'#dfe6f0',4); c.restore()
    if k.get('cape'):
        c.move_to(-60,-245); c.curve_to(-140,-150,-130+sin(st)*14,-40,-150,-25); c.line_to(60,-40); c.line_to(60,-245); c.close_path(); fs(c,k['cape'],7)
    if legs:
        for sgn,ph in((-1,0),(1,pi)):
            dx=sin(st+ph)*30 if mv else 0; up=max(0,cos(st+ph))*20 if mv else 0
            limb(c,[(sgn*32*fat,-115),(sgn*32*fat+dx*.5,-60-up*.5),(sgn*32*fat+dx,-20-up)],36,k['leg'])
            rr(c,sgn*32*fat+dx-26,-26-up,62,28,12); fs(c,'#2a2230',6)
    c.translate(0,-bob)
    if arms is None:
        a=sin(st)*34 if mv else 0
        arms=((-86*fat+a*.6,-135),(86*fat+a*.6,-135))
    limb(c,[(-66*fat,-222),((-66*fat+arms[0][0])/2-14,(-222+arms[0][1])/2+6),arms[0]],34,coat)
    circ(c,*arms[0],19); fs(c,skin,6)
    # корпус
    b=78*fat
    c.move_to(-b*.82,-245); c.curve_to(-b*1.02,-190,-b*1.05,-140,-b*1.05,-96); c.line_to(b*1.05,-96); c.curve_to(b*1.05,-140,b*1.02,-190,b*.82,-245); c.close_path(); fs(c,coat,7)
    if k.get('vest'):
        poly(c,[(-26,-245),(26,-245),(20,-110),(-20,-110)]); fs(c,'#f6eedc',5)
        for i in range(4): circ(c,0,-215+i*28,4.5); col(c,'#d9a520'); c.fill()
    if k.get('belt'):
        c.save(); c.move_to(-b*.82,-245); c.line_to(b*.82,-245); c.line_to(b,-100); c.line_to(-b,-100); c.close_path(); c.clip()
        for q in((-1,1),(1,-1)):
            c.move_to(q[0]*70,-250); c.line_to(q[1]*62,-105); col(c,'#f6f1e2'); c.set_line_width(17); c.stroke()
        c.restore(); circ(c,0,-172,10); fs(c,'#e9b93a',4)
    if k.get('ep'):
        for sg in(-1,1): ell(c,sg*b*.82,-240,28,14); fs(c,'#f2c33c',5)
    if rag:
        for i in range(rag):
            q=rnd(kind,i,'r')*110-55; r=-210+rnd(kind,i,'q')*95; rr(c,q-14,r-12,28,24,4); fs(c,['#a4774d','#7f8aa0','#c7a36b'][i%3],4)
    limb(c,[(66*fat,-222),((66*fat+arms[1][0])/2+14,(-222+arms[1][1])/2+6),arms[1]],34,coat)
    circ(c,*arms[1],19); fs(c,skin,6)
    # голова
    hc=k['hair']
    for sg in(-1,1): circ(c,sg*80,-318,16); fs(c,skin,6)
    if k.get('beard')==2:
        c.move_to(-84,-310); c.curve_to(-100,-190,-40,-150,0,-120); c.curve_to(40,-150,100,-190,84,-310); c.close_path(); fs(c,'#fff',7)
    circ(c,0,-322,82); fs(c,skin,7)
    if k.get('beard'):
        c.move_to(-80,-312); c.curve_to(-84,-222,-30,-210,0,-206); c.curve_to(30,-210,84,-222,80,-312); c.curve_to(50,-288,30,-300,0,-300); c.curve_to(-30,-300,-50,-288,-80,-312); fs(c,hc if k['beard']==1 else '#fff',6)
    face(c,mood,look,blink,skin,hc)
    if cold: 
        for i in(-1,1): ell(c,i*56,-300,13,8); col(c,'#ff8f8f',.7*cold); c.fill()
    if k.get('glass'):
        for sg in(-1,1): circ(c,sg*31,-326,29); col(c,'#2b2b3a'); c.set_line_width(6); c.stroke()
        c.move_to(-4,-328); c.line_to(4,-328); c.stroke()
    h=k['hat'] if hat else 'none'
    # волосы
    if h in('none','shako','bicorne','spart') and h!='spart':
        c.move_to(-83,-330); c.curve_to(-88,-420,88,-420,83,-330)
        for i in range(6): c.line_to(83-(i+.5)*27.6,-352-(i%2)*10 ); c.line_to(83-(i+1)*27.6,-372 if i<5 else -330)
        c.close_path(); fs(c,hc,6)
    if h=='shako':
        poly(c,[(-74,-372),(74,-372),(88,-492),(-88,-492)]); fs(c,'#26232f',7)
        rr(c,-84,-386,168,22,8); fs(c,'#16131d',5)
        col(c,'#e9b93a'); circ(c,0,-430,19); fs(c,'#e9b93a',5)
        rc={'jean':'#e8372c','french':'#e8372c','russian':'#58c46f'}[kind]; ell(c,0,-508,14,24); fs(c,rc,5)
    elif h=='bicorne':
        c.move_to(-150,-372); c.curve_to(-110,-400,-80,-505,0,-505); c.curve_to(80,-505,110,-400,150,-372); c.curve_to(80,-352,-80,-352,-150,-372); fs(c,'#201c28',7)
        circ(c,46,-420,17); fs(c,'#e8372c',4); circ(c,46,-420,10); fs(c,'#fff',0); circ(c,46,-420,5); fs(c,'#2f56c4',0)
    elif h=='cap':
        c.move_to(-84,-352); c.curve_to(-110,-430,110,-430,84,-352); c.close_path(); fs(c,'#f7f7f2',7); rr(c,-88,-372,176,26,10); fs(c,'#c5392f',6)
        for sg in(-1,1): ell(c,sg*78,-335,13,20); fs(c,'#f1f1f1',5)
    elif h=='papaha':
        rr(c,-86,-452,172,98,34); fs(c,'#3b2d28',7)
        for i in range(7): c.new_path(); c.arc(-62+i*21,-405+(i%2)*20,9,0,pi); col(c,'#5b463d'); c.set_line_width(5); c.stroke()
    elif h=='ice':
        c.move_to(-90,-365)
        for i,q in enumerate((-90,-60,-30,0,30,60,90)):
            c.line_to(q,[-420,-480,-440,-530,-440,-480,-420][i]); 
            if i<6: c.line_to(q+15,-405)
        c.line_to(90,-365); c.close_path(); fs(c,'#d8f3ff',7); rr(c,-92,-382,184,26,10); fs(c,'#5aa7d8',6)
    elif h=='spart':
        c.move_to(-86,-300); c.curve_to(-100,-440,100,-440,86,-300); c.line_to(52,-300); c.line_to(56,-345); c.line_to(-56,-345); c.line_to(-52,-300); c.close_path(); fs(c,'#d8a53a',7)
        c.move_to(-70,-400); c.curve_to(-60,-500,90,-500,96,-380); c.curve_to(60,-430,0,-440,-70,-400); fs(c,'#c22a25',7)
    if k.get('scarf'):
        rr(c,-66,-262,132,34,16); fs(c,k['scarf'],6); limb(c,[(40,-240),(54+sin(st*1.0)*10,-196)],20,k['scarf'])
    c.restore()

def horse(c,x,y,s=1,p=None,k='#8a5a38',flip=False,dead=False):
    c.save(); c.translate(x,y); c.scale(-s if flip else s,s)
    if dead: c.translate(0,-60); c.rotate(-.06)
    mv=p is not None; st=p or 0; b=abs(sin(st))*8 if mv else 0
    dark='#%02x%02x%02x'%tuple(int(v*200) for v in hx(k))
    if not dead: ell(c,0,4,190,18); col(c,INK,.28); c.fill()
    for i,(lx,ph) in enumerate(((-110,0),(-70,pi),(80,pi*.5),(118,pi*1.5))):
        dx=sin(st+ph)*34 if mv else 0; up=max(0,cos(st+ph))*22 if mv else 0
        if dead: limb(c,[(lx,10),(lx+70,30),(lx+150,46)],26,dark if i%2 else k)
        else:
            limb(c,[(lx,-150),(lx+dx*.4,-80-up*.4),(lx+dx,-14-up)],28,dark if i%2 else k); rr(c,lx+dx-20,-20-up,44,22,7); fs(c,'#2a2230',5)
    c.translate(0,-b if not dead else 165)
    sw=sin(st*1.0)*16
    c.move_to(-160,-225); c.curve_to(-230,-220,-215+sw,-130,-225+sw,-90); c.curve_to(-190,-110,-180,-150,-150,-190); c.close_path(); fs(c,'#2f211b',6)
    ell(c,-10,-190,165,78); fs(c,k,7)
    c.save()
    if dead: c.translate(150,-190); c.rotate(1.2); c.translate(-150,190)
    poly(c,[(90,-235),(170,-385),(235,-350),(150,-150)]); fs(c,k,7)
    c.move_to(160,-385); c.curve_to(200,-430,250,-400,300,-330); c.curve_to(310,-295,270,-285,245,-300); c.curve_to(215,-315,190,-310,180,-320); c.close_path(); fs(c,k,7)
    poly(c,[(168,-385),(176,-430),(200,-396)]); fs(c,k,6)
    c.move_to(175,-395); c.curve_to(120,-380,90,-300,70,-245); c.curve_to(110,-250,140,-300,172,-345); c.close_path(); fs(c,'#2f211b',6)
    if dead: c.new_path(); c.arc(228,-358,12,.1*pi,.9*pi); col(c,INK); c.set_line_width(7); c.stroke()
    else: circ(c,228,-358,13); fs(c,'#fff',4); circ(c,232,-357,7); col(c,INK); c.fill()
    c.restore(); c.restore()

def wagon(c,x,y,s=1,rot=0,load='sack',flip=False,sink=0,wr=0):
    c.save(); c.translate(x,y+sink); c.scale(-s if flip else s,s); c.rotate(rot)
    if load=='sack':
        for i,(a,b) in enumerate(((-90,-175),(0,-180),(90,-172),(-45,-235),(48,-238))): ell(c,a,b,62,46); fs(c,['#d9b98a','#c9a472','#e0c497'][i%3],6)
    if load=='loot':
        rr(c,-140,-250,120,110,6); fs(c,'#d9a520',7); rr(c,-122,-232,84,74,4); fs(c,'#5a8fcb',5); circ(c,-60,-200,14); fs(c,'#ffd745',0)
        c.save(); c.translate(60,-200); c.rotate(-.3); rr(c,-120,-26,240,52,26); fs(c,'#b0323a',7); circ(c,112,0,20); fs(c,'#ffd9a0',5); c.restore()
        candle(c,120,-150,.7); ell(c,10,-250,46,34); fs(c,'#e2e8f0',6)
    rr(c,-170,-160,340,64,10); fs(c,'#9a6638',8)
    for i in range(4): c.move_to(-120+i*80,-156); c.line_to(-120+i*80,-100); col(c,INK,.5); c.set_line_width(5); c.stroke()
    for q in(-105,105): wheel(c,q,-52,54,wr)
    c.restore()
def wheel(c,x,y,r,a=0):
    circ(c,x,y,r); fs(c,'#6b4426',8); circ(c,x,y,r*.72); fs(c,'#c99a63',5)
    for i in range(4):
        q=a+i*pi/4; c.move_to(x+cos(q)*r*.7,y+sin(q)*r*.7); c.line_to(x-cos(q)*r*.7,y-sin(q)*r*.7); col(c,'#6b4426'); c.set_line_width(9); c.stroke()
    circ(c,x,y,r*.2); fs(c,'#6b4426',5)
def cannon(c,x,y,s=1,flip=False,rot=-.12,kick=0,fire=0):
    c.save(); c.translate(x,y); c.scale(-s if flip else s,s); c.translate(-kick*40,0)
    ell(c,0,4,190,16); col(c,INK,.28); c.fill()
    limb(c,[(-190,-12),(0,-95)],30,'#7c5132')
    c.save(); c.translate(0,-105); c.rotate(rot)
    c.move_to(-110,-38); c.line_to(200,-24); c.line_to(200,24); c.line_to(-110,38); c.curve_to(-140,20,-140,-20,-110,-38); fs(c,'#c89a3c',8)
    for q in(-60,40,130): rr(c,q,-37,18,74,5); fs(c,'#a87b28',5)
    rr(c,190,-31,24,62,7); fs(c,'#a87b28',6)
    if fire>0:
        a=1-fire
        for i in range(9):
            q=(i-4)*.17; d=60+ease(a)*230*(.6+rnd(i,'f')*.6); circ(c,215+cos(q)*d,sin(q)*d,(26+50*a)*(.7+rnd(i,'g')*.6)); col(c,'#ffb52e' if i%3==0 and a<.4 else '#efe9e2',cl(fire*1.2)); c.fill()
        if a<.35:
            poly(c,[(214,-20),(330,-70),(290,-16),(400,0),(290,16),(330,70),(214,20)]); fs(c,'#ffd745',6,'#e8622c')
    c.restore(); wheel(c,0,-72,72); c.restore()
def candle(c,x,y,s=1,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); rr(c,-46,-14,92,20,8); fs(c,'#cfd8e6',6); rr(c,-10,-120,20,110,6); fs(c,'#e4eaf3',6)
    for q in(-50,0,50): 
        limb(c,[(0,-90),(q,-100),(q,-135)],8,'#cfd8e6'); rr(c,q-9,-185,18,46,4); fs(c,'#fff4d6',5)
    c.restore()
def bread(c,x,y,s=1):
    c.save(); c.translate(x,y); c.scale(s,s); ell(c,0,0,110,58); fs(c,'#d68f45',8)
    for q in(-50,0,50): c.move_to(q-14,-30); c.line_to(q+16,14); col(c,'#f6d199'); c.set_line_width(13); c.stroke()
    c.restore()
def house(c,x,y,s=1,k='#b98552',roof='#7d4630',burn=0,t=0,sn=0):
    c.save(); c.translate(x,y); c.scale(s,s)
    if burn>=2: # руины
        poly(c,[(-110,0),(-110,-120),(-80,-90),(-50,-140),(-20,-60),(30,-80),(60,-30),(110,-70),(110,0)]); fs(c,'#3a3038',7); rr(c,30,-210,44,210,4); fs(c,'#4a3e46',7)
    else:
        rr(c,-110,-150,220,150,4); fs(c,k,8); poly(c,[(-140,-145),(0,-265),(140,-145)]); fs(c,roof,8)
        if sn: poly(c,[(-140,-148),(0,-268),(140,-148),(100,-158),(60,-176),(0,-232),(-60,-180),(-100,-156)]); fs(c,'#f3f8ff',5)
        for q in(-55,45): rr(c,q-24,-105,48,48,4); fs(c,'#ffd76a' if burn else '#51618a',6)
        rr(c,-20,-70,42,70,4); fs(c,'#6d4327',6)
    if burn and burn<2:
        for i in range(5): flame(c,-95+i*47,-150-(60 if 0<i<4 else 0)*(1 if i!=2 else 1.7),.75+.25*rnd(x,i),t+i*.37)
    c.restore()
def flame(c,x,y,s,t):
    c.save(); c.translate(x,y+10); w=sin(t*9)*8; h=1+.14*sin(t*13+x)
    for k,m in(('#e8462c',1),('#ff9a2e',.68),('#ffe36a',.38)):
        c.save(); c.scale(s*m,s*m*h); c.move_to(-46,0); c.curve_to(-60,-60,-10+w,-80,w*1.4,-150); c.curve_to(16+w,-90,58,-60,46,0); c.curve_to(30,18,-30,18,-46,0); col(c,k); c.fill(); c.restore()
    c.restore()
def church(c,x,y,s,k='#f3e4cc',dome='#f2b92e',ruin=False):
    c.save(); c.translate(x,y); c.scale(s,s)
    rr(c,-90,-260,180,260,4); fs(c,k,8)
    for q in(-45,0,45): rr(c,q-13,-170,26,70,13); fs(c,'#51618a',5)
    for q,h,r in((-70,-330,34),(70,-330,34),(0,-400,54)):
        rr(c,q-r*.62,h+r*.6,r*1.24,-250-h,3); fs(c,k,7)
        c.move_to(q-r*.8,h+r*.75); c.curve_to(q-r*1.7,h-r*.3,q-r*.3,h-r*.8,q,h-r*1.7); c.curve_to(q+r*.3,h-r*.8,q+r*1.7,h-r*.3,q+r*.8,h+r*.75); c.close_path(); fs(c,dome,7)
        c.move_to(q,h-r*1.7); c.line_to(q,h-r*2.5); c.move_to(q-r*.3,h-r*2.15); c.line_to(q+r*.3,h-r*2.15); col(c,'#e9b93a'); c.set_line_width(7); c.stroke()
    c.restore()
def tree(c,x,y,s,k,sn=0,bare=0):
    c.save(); c.translate(x,y); c.scale(s,s); rr(c,-9,-60,18,60,3); col(c,'#4a3328'); c.fill()
    for i in range(3):
        w=74-i*18; b=-40-i*52; poly(c,[(-w,b),(0,b-84),(w,b)]); col(c,k); c.fill()
        if sn: poly(c,[(-w*.55,b-42),(0,b-84),(w*.55,b-42),(w*.2,b-50),(0,b-36),(-w*.25,b-52)]); col(c,'#f2f8ff'); c.fill()
    c.restore()
def tent(c,x,y,s):
    c.save(); c.translate(x,y); c.scale(s,s); poly(c,[(-150,0),(0,-210),(150,0)]); fs(c,'#eee3c8',8); poly(c,[(-38,0),(0,-150),(38,0)]); fs(c,'#5b4a3c',6); c.restore()
def louse(c,x,y,s,t):
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(sin(t*3)*.06)
    for sg in(-1,1):
        for i in range(3):
            q=sin(t*14+i*2+sg)*9; limb(c,[(sg*30,-40+i*34),(sg*92,-62+i*46+q),(sg*112,-26+i*48+q)],9,'#8a6a4a')
    ell(c,0,46,62,92); fs(c,'#c9a27a',8)
    for i in range(4): c.move_to(-50+i*4,10+i*28); c.curve_to(-20,20+i*28,20,20+i*28,50-i*4,10+i*28); col(c,'#9a7752'); c.set_line_width(6); c.stroke()
    ell(c,0,60,26,36); col(c,'#b3312b',.8); c.fill()
    circ(c,0,-68,42); fs(c,'#d9b48c',8)
    for sg in(-1,1): circ(c,sg*18,-74,14); fs(c,'#fff',4); circ(c,sg*18,-70,7); col(c,INK); c.fill(); limb(c,[(sg*20,-104),(sg*42,-138)],6,'#8a6a4a')
    c.new_path(); c.arc(0,-60,17,.1*pi,.9*pi); col(c,INK); c.set_line_width(6); c.stroke(); c.restore()
def skull(c,x,y,s,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); rr(c,-32,8,64,44,12); fs(c,'#e6dcc4',6); circ(c,0,-14,50); fs(c,'#efe6cf',6)
    for q in(-19,19): circ(c,q,-10,14); col(c,'#3a3038'); c.fill()
    poly(c,[(-6,14),(6,14),(0,2)]); c.fill()
    for q in(-14,0,14): c.move_to(q,32); c.line_to(q,50); col(c,INK); c.set_line_width(4); c.stroke()
    c.restore()
def bone(c,x,y,s,rot):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    for q in(-60,60):
        for w in(-11,11): circ(c,q,w,15); fs(c,'#efe6cf',6)
    rr(c,-60,-10,120,20,6); fs(c,'#efe6cf',5); rr(c,-62,-7,124,14,4); fs(c,'#efe6cf',0); c.restore()
def shako(c,x,y,s,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); poly(c,[(-74,0),(74,0),(88,-120),(-88,-120)]); fs(c,'#26232f',8); rr(c,-84,-14,168,22,8); fs(c,'#16131d',6); circ(c,0,-60,19); fs(c,'#e9b93a',5); c.restore()
def flake(c,x,y,r,a=1,w=None,k='#fff'):
    col(c,k,a); c.set_line_width(w or r*.14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        q=i*pi/3; X,Y=cos(q),sin(q); c.move_to(x,y); c.line_to(x+X*r,y+Y*r)
        for m in(.5,.75):
            for sg in(-1,1): c.move_to(x+X*r*m,y+Y*r*m); c.line_to(x+X*r*m+cos(q+sg*.9)*r*.26,y+Y*r*m+sin(q+sg*.9)*r*.26)
    c.stroke()
def flag(c,x,y,s,ks,t,vert=True):
    c.save(); c.translate(x,y); c.scale(s,s); rr(c,-7,-330,14,330,5); fs(c,'#7c5132',6)
    n=len(ks); w=sin(t*5)*8
    c.move_to(7,-325); c.curve_to(70,-345+w,130,-305-w,200,-325+w); c.line_to(200,-190+w); c.curve_to(130,-170-w,70,-210+w,7,-190); c.close_path()
    p=c.copy_path(); c.save(); c.clip()
    for i,k in enumerate(ks):
        if vert: c.rectangle(7+i*195/n,-360,195/n+1,200)
        else: c.rectangle(0,-355+i*195/n,210,195/n+1)
        col(c,k); c.fill()
    c.restore(); c.append_path(p); col(c,INK); c.set_line_width(7); c.stroke(); c.restore()
def cross(c,x,y,r,k='#e8372c',w=None):
    w=w or r*.36
    for ww,kk in((w+14,INK),(w,k)):
        c.set_line_cap(cairo.LINE_CAP_ROUND); col(c,kk); c.set_line_width(ww); c.move_to(x-r,y-r); c.line_to(x+r,y+r); c.move_to(x+r,y-r); c.line_to(x-r,y+r); c.stroke()
def check(c,x,y,r,k='#3fbf6b'):
    for ww,kk in((r*.4+14,INK),(r*.4,k)):
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); col(c,kk); c.set_line_width(ww); c.move_to(x-r*.8,y); c.line_to(x-r*.2,y+r*.6); c.line_to(x+r*.9,y-r*.7); c.stroke()
def smoke(c,x,y,s,t,k='#4a4450',n=8,a=.55):
    for i in range(n):
        q=(t*.22+i/n)%1; circ(c,x+sin(q*5+i)*40*s+q*120*s,y-q*420*s,(26+q*85)*s); col(c,k,a*(1-q)); c.fill()

# ---------- фоны ----------
P=dict(
 june=dict(sky=('#7cc9f0','#fbe9b0'),far='#8fc7a0',mid='#6bb072',gr='#86c05a',gr2='#6aa648',tree='#3f8a56',sun='#fff2b0'),
 heat=dict(sky=('#f2a24a','#ffe39a'),far='#e0b26a',mid='#cf9a4e',gr='#dcb060',gr2='#c2924a',tree='#9a8a3e',sun='#fff6c8'),
 rain=dict(sky=('#3f4d6b','#8296ab'),far='#5d7280',mid='#4b6064',gr='#6d6248',gr2='#574c38',tree='#34504c',sun=None),
 autumn=dict(sky=('#8fb7d8','#fbd9a6'),far='#c69a66',mid='#b98246',gr='#b99a4e',gr2='#9b7d3c',tree='#b5622d',sun='#fff0c0'),
 dusk=dict(sky=('#43315f','#f08a5d'),far='#6b4a6e',mid='#533a5c',gr='#4b3a4e',gr2='#3b2d40',tree='#35284a',sun='#ffd08a'),
 gold=dict(sky=('#f7b267','#ffe9b8'),far='#e2b183',mid='#cf9c72',gr='#b7a05e',gr2='#97824a',tree='#7d8a48',sun='#fffbe0'),
 fire=dict(sky=('#2a1230','#e2502a'),far='#5a2036',mid='#43182c',gr='#3a1a28',gr2='#2a1220',tree='#2e1424',sun=None),
 late=dict(sky=('#7f8ea6','#d3d6d6'),far='#9a9a98',mid='#83807a',gr='#8d7f66',gr2='#75684f',tree='#5a5548',sun=None),
 snow=dict(sky=('#7fa9d6','#e6f1fa'),far='#b9d0e6',mid='#cfe0f0',gr='#f2f8ff',gr2='#d9e8f6',tree='#3f6a78',sun='#ffffff',sn=1),
 frost=dict(sky=('#1c2d5a','#7f9fd0'),far='#4a6699',mid='#6a88b8',gr='#cfe0f5',gr2='#a9c3e3',tree='#24476a',sun='#eaf4ff',sn=1),
 room=dict(sky=('#3a2a4a','#3a2a4a'),far='#3a2a4a',mid='#3a2a4a',gr='#5a3b34',gr2='#4a2f2a',tree='#000000',sun=None),
)
_c={}
def _layer(key,fn,w=W,h=H,fmt=cairo.FORMAT_ARGB32):
    if key not in _c:
        s=cairo.ImageSurface(fmt,w,h); fn(cairo.Context(s)); _c[key]=s
    return _c[key]
def tile(c,s,off,y=0):
    off%=W; c.set_source_surface(s,-off,y); c.paint()
    if off: c.set_source_surface(s,W-off,y); c.paint()
def bg(c,name,scroll=0,gy=800,trees=True):
    p=P[name]
    def sky(q):
        g=cairo.LinearGradient(0,0,0,gy); g.add_color_stop_rgb(0,*hx(p['sky'][0])); g.add_color_stop_rgb(1,*hx(p['sky'][1])); q.set_source(g); q.paint()
        if p['sun']:
            for r,a in((330,.10),(230,.14),(150,.2)): circ(q,1450,230,r); col(q,p['sun'],a); q.fill()
            circ(q,1450,230,88); col(q,p['sun']); q.fill()
        for i in range(6):
            x=rnd(name,i,1)*W; y=80+rnd(name,i,2)*230; s=.6+rnd(name,i,3)*.8; q.push_group()
            for a,b,r in((-70,8,38),(-20,-14,54),(40,-4,46),(85,12,30)): circ(q,x+a*s,y+b*s,r*s); col(q,'#ffffff'); q.fill()
            q.pop_group_to_source(); q.paint_with_alpha(.5 if name not in('fire','frost','dusk','rain') else .12)
    def hills(k,base,amp,seed,tr,sc):
        def f(q):
            def yy(x): return base-amp*(sin(x/W*2*pi*1+seed)*.6+sin(x/W*2*pi*3+seed*2)*.3+sin(x/W*2*pi*5+seed*3)*.14)
            q.move_to(0,H); [q.line_to(x,yy(x)) for x in range(0,W+20,20)]; q.line_to(W,H); q.close_path(); col(q,k); q.fill()
            if tr and trees:
                for i in range(tr):
                    x=60+(W-120)*(i+rnd(name,seed,i)*.8)/tr; tree(q,x,yy(x)+8,sc*(.7+rnd(i,seed)*.6),p['tree'],p.get('sn',0))
        return f
    def ground(q):
        rr(q,-50,gy,W+100,H,0); col(q,p['gr']); q.fill()
        for i in range(46):
            x=rnd(name,i,'gx')*W; y=gy+14+rnd(name,i,'gy')*(H-gy); w=30+rnd(i,'w')*120*((y-gy)/280+.3)
            for d in(0,-W,W): rr(q,x+d,y,w,7+5*(y-gy)/280,5); col(q,p['gr2'],.75); q.fill()
        rr(q,-50,gy-4,W+100,9,4); col(q,p['gr2']); q.fill()
    c.set_source_surface(_layer((name,'s',gy),sky,fmt=cairo.FORMAT_RGB24),0,0); c.paint()
    if name=='room': c.rectangle(0,gy,W,H); col(c,p['gr']); c.fill(); return
    tile(c,_layer((name,'f',gy,trees),hills(p['far'],gy-110,75,1.3,0,.4)),scroll*.2)
    tile(c,_layer((name,'m',gy,trees),hills(p['mid'],gy-25,50,3.1,15,.8)),scroll*.5)
    tile(c,_layer((name,'g',gy),ground),scroll)
def flat(c,a,b=None,rays=None,t=0):
    g=cairo.RadialGradient(W/2,H/2,100,W/2,H/2,1150); g.add_color_stop_rgb(0,*hx(a)); g.add_color_stop_rgb(1,*hx(b or a)); c.set_source(g); c.paint()
    if rays:
        for i in range(12):
            q=i*pi/6+t*.12; c.move_to(W/2,H/2); c.line_to(W/2+cos(q)*1500,H/2+sin(q)*1500); c.line_to(W/2+cos(q+.26)*1500,H/2+sin(q+.26)*1500); c.close_path(); col(c,rays,.10); c.fill()
def weather(c,kind,t,n=140,wind=1.):
    if kind=='rain':
        c.set_line_width(4); col(c,'#cfe0f5',.55)
        for i in range(n):
            v=1500+rnd(i,'v')*900; y=(rnd(i,'y')*H+t*v)%(H+120)-60; x=(rnd(i,'x')*(W+300)-t*v*.25)%(W+300)-100; c.move_to(x,y); c.line_to(x-13,y+54)
        c.stroke()
    else:
        for i in range(n):
            z=.4+rnd(i,'z'); 
            if kind=='snow': v=90+130*z; y=(rnd(i,'y')*H+t*v)%(H+40)-20; x=(rnd(i,'x')*W+sin(t*1.3+i)*30-t*150*wind*z)%(W+40)-20; r=3.2+z*5.5; k='#fff';a=.9
            elif kind=='ember': v=140+200*z; y=H-(rnd(i,'y')*H+t*v)%(H+40); x=(rnd(i,'x')*W+sin(t*2+i)*50)%W; r=2.5+z*4; k='#ffb040' if i%3 else '#ff6a30'; a=.9
            elif kind=='dust': v=60; y=560+rnd(i,'y')*520; x=(rnd(i,'x')*(W+400)-t*(120+200*z))%(W+400)-200; r=40+z*80; k='#e9c98a'; a=.10
            circ(c,x,y,r); col(c,k,a); c.fill()

# ---------- толпа (кэш спрайтов) ----------
def sprite(kind,ph,s,mood,rag,cold,gun,flip):
    key=('sp',kind,ph,s,mood,rag,cold,gun,flip); w=int(330*s)+10; h=int(690*s)+10
    def f(q): person(q,w/2,h-14*s-4,s,kind,ph/8*2*pi,mood,flip,rag=rag,cold=cold,gun=gun)
    return _layer(key,f,w,h),w,h
def crowd(c,t,rows,kind='french',speed=1.,mood='ok',rag=0,cold=0,gun=True,flip=False,dens=1.,seed=0,walk=True,x0=None,x1=None):
    """rows: [(y,scale)] от дальних к ближним. Идут вправо (flip — влево)."""
    d=-1 if flip else 1
    for ri,(y,s) in enumerate(rows):
        step=190*s*1.05/dens; n=int((W+600*s)/step)+2; span=n*step; v=170*s*speed
        for i in range(n):
            if rnd(seed,ri,i,'d')>min(1,dens*1.25): continue
            x=((i*step+rnd(seed,ri,i)*step*.35+d*t*v)%span)-300*s
            if x0 is not None and x<x0 or x1 is not None and x>x1: continue
            ph=int((t*speed*1.05+rnd(seed,ri,i,'p'))*8)%8 if walk else 2
            kd=kind if isinstance(kind,str) else kind[int(rnd(seed,ri,i,'k')*len(kind))]
            sp,w,h=sprite(kd,ph,s,mood,rag,cold,gun,flip); c.set_source_surface(sp,int(x-w/2),int(y-h+14*s+4+rnd(ri,i,'yy')*18*s)); c.paint()

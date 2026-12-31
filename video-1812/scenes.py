"""Сцены. Каждая функция: f(c,t,d) — t секунд от начала сцены, d её длина."""
from art import *
RED,YEL,GRN,BLU='#e8372c','#ffd745','#3fbf6b','#3565dc'
def on(t,a,k=.3): return cl((t-a)/k)
def blink(t): return (t%3.3)<.12
def shot(c,z0,z1,t,d,cx=W/2,cy=H/2):
    z=z0+(z1-z0)*io(t/d); c.translate(cx,cy); c.scale(z,z); c.translate(-cx,-cy)
def fmt(n): return f'{int(round(n)):,}'.replace(',',' ')
ROWS=[(745,.26),(800,.36),(880,.5),(1045,.8)]

# ---- карта ----
import csv
LL=lambda lo,la:(150+(lo-23.4)*113, 560-(la-55)*230)
A=[(24,54.9,340),(24.5,55,340),(25.5,54.6,340),(26,54.7,320),(27,54.8,300),(28,54.9,280),(28.5,55,240),(29,55.1,210),(30,55.2,180),(30.3,55.3,175),(32,54.8,145),(33.2,54.9,140),(34.4,55.5,127.1),(35.5,55.4,100),(36,55.5,100),(37.6,55.8,100)]
R=[(37.7,55.7,100),(37.5,55.7,98),(37,55,97),(36.8,55,96),(35.4,55.3,87),(34.3,55.2,55),(33.3,54.8,37),(32,54.6,24),(30.4,54.4,20),(29.2,54.3,20),(28.5,54.2,50),(28.3,54.3,28),(27.5,54.5,20),(26.8,54.3,12),(26.4,54.4,14),(25,54.4,8),(24.4,54.4,4),(24.1,54.4,10)]
CT=[('НЕМАН',24,54.9,-70),('ВИЛЬНО',25.4,54.6,74),('ВИТЕБСК',30.3,55.3,-62),('СМОЛЕНСК',32,54.8,-62),('БОРОДИНО',35.8,55.5,-52),('МОСКВА',37.6,55.8,-60),('МАЛОЯРОСЛАВЕЦ',36.8,55,72),('ВЯЗЬМА',34.3,55.2,80),('БЕРЕЗИНА',28.5,54.2,80)]
def band(c,pts,prog,k,off=0):
    """лента Минара: толщина ∝ числу солдат"""
    P_=[LL(a,b)+(n*.42+5,) for a,b,n in pts]; L=[math.dist(P_[i][:2],P_[i+1][:2]) for i in range(len(P_)-1)]; tot=sum(L)*cl(prog); hd=P_[0]
    for i,l in enumerate(L):
        if tot<=0: break
        q=min(1,tot/l); a,b=P_[i],P_[i+1]; e=tuple(a[j]+(b[j]-a[j])*q for j in range(3)); 
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(*a[:2]); c.line_to(*e[:2]); col(c,k); c.set_line_width((a[2]+e[2])/2); c.stroke(); hd=e; tot-=l
    return hd
def mapa(c,t,a=0,r=0,cam=(960,560,1),names=None,head=True,hk=RED):
    flat(c,'#24406a','#16274a')
    x,y,z=cam; c.save(); c.translate(W/2,H/2); c.scale(z,z); c.translate(-x,-y)
    c.move_to(-300,1500); 
    for px,py in((-300,-300),(2300,-300),(2300,1500)): c.line_to(px,py)
    c.close_path(); col(c,'#e6d3a4'); c.fill()
    for i in range(70):
        q=rnd('m',i)*2300-200; w=rnd('m',i,2)*1300-150; tree(c,q,w,.33+.2*rnd(i),'#a9b57a') 
    for pts in([(95,-300),(110,200),(200,480),(210,620),(120,760),(150,1500)],[(700,-300),(740,300),(716,600),(742,800),(760,1500)],[(1400,-300),(1300,200),(1130,560),(1000,640),(900,1500)]):
        c.move_to(*pts[0]); c.curve_to(*pts[1],*pts[1],*pts[2]); c.curve_to(*pts[3],*pts[3],*pts[-1]); col(c,'#7fb4d6'); c.set_line_width(15); c.stroke()
    hd=None
    if a>0: hd=band(c,A,a,'#d98f3e')
    if r>0: hd=band(c,R,r,'#2c2233')
    for n,lo,la,dy in CT:
        if names and n not in names: continue
        X,Y=LL(lo,la); circ(c,X,Y,13); fs(c,'#fff',6); text(c,n,X,Y+dy+(0 if dy<0 else 8),34,'#fff',out=11,sh=False)
    if head and hd:
        ell(c,hd[0],hd[1]+4,34,9); col(c,INK,.3); c.fill(); flag(c,hd[0],hd[1],.42,['#2f56c4','#fff','#e8372c'],t)
    c.restore(); return hd
def arrow(c,p,q,k,w=26,pr=1):
    if pr<=0: return
    x=p[0]+(q[0]-p[0])*pr; y=p[1]+(q[1]-p[1])*pr; a=math.atan2(q[1]-p[1],q[0]-p[0])
    for ww,kk in((w+14,INK),(w,k)):
        col(c,kk); c.set_line_width(ww); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(*p); c.line_to(x-cos(a)*w,y-sin(a)*w); c.stroke()
    poly(c,[(x+cos(a)*w*1.2,y+sin(a)*w*1.2),(x+cos(a+2.3)*w*1.7,y+sin(a+2.3)*w*1.7),(x+cos(a-2.3)*w*1.7,y+sin(a-2.3)*w*1.7)]); fs(c,k,7)

# ---- карточка подозреваемого ----
def susp(n,name,draw,k,tn):
    def f(c,t,d):
        flat(c,k,'#1b1530',rays='#ffffff',t=t); shot(c,1,1.05,t,d)
        def card():
            c.rotate(-.04); rr(c,-300,-380,600,760,18); col(c,INK,.45); c.translate(14,16); c.fill(); c.translate(-14,-16)
            rr(c,-300,-380,600,760,18); fs(c,'#f6ecd6',9); rr(c,-258,-335,516,500,8); fs(c,'#c8b48e',7)
            for i in range(6):
                c.move_to(-258,-280+i*80); c.line_to(258,-280+i*80); col(c,'#a89368'); c.set_line_width(4); c.stroke()
            c.save(); rr(c,-258,-335,516,500,8); c.clip(); draw(c,t); c.restore(); rr(c,-258,-335,516,500,8); col(c,INK); c.set_line_width(7); c.stroke()
            text(c,'ДЕЛО №%d'%n,0,240,56,INK,sh=False); rr(c,-190,275,380,18,6); col(c,'#c8b48e'); c.fill(); rr(c,-140,312,280,18,6); c.fill()
        pop(c,560,560,on(t,0,.35),card)
        text(c,'ПОДОЗРЕВАЕМЫЙ',1330,400,72,'#fff',a=on(t,.1)); 
        pop(c,1330,560,on(t,.55),lambda:text(c,'№%d'%n,0,60,190,YEL))
        z=on(t,tn,.22)
        if z>0:
            s=max(28,150-(max(0,len(name)-6))*11); c.save(); c.translate(1330,780); q=2.2-1.2*ease(z); c.scale(q,q); c.rotate(-.05); w=tw(c,name,s)+90; rr(c,-w/2,-s*.85,w,s*1.45,16); fs(c,RED,12,'#fff',z); text(c,name,0,s*.25,s,sh=False,a=z); c.restore()
    return f
def d_hunger(c,t): ell(c,0,30,190,60); fs(c,'#fff',8); ell(c,0,26,130,38); fs(c,'#e9e2d0',6); text(c,'?',0,-60,190,RED)
def d_louse(c,t): z=ease((t-2.2)/1.2); louse(c,0,-60,.09+1.35*z,t)
def d_rus(c,t): person(c,0,300,1.05,'kutuzov',None,'sly',blink=blink(t))
def d_nap(c,t): person(c,0,310,1.05,'napoleon',None,'angry',look=(sin(t*2),0),blink=blink(t),arms=((-90,-140),(10,-180)))
def d_moroz(c,t): person(c,0,330,1.05,'moroz',None,'angry',blink=blink(t)); weather(c,'snow',t,20)

# ---- глава 1 ----
def c1a(c,t,d):
    c.save(); shot(c,1.12,1,t,d,960,700); bg(c,'june',t*60,760); crowd(c,t+3,[(735,.2),(765,.27),(815,.36),(890,.5),(1060,.8)],dens=1.25,seed=1); weather(c,'dust',t,30); c.restore()
    if t>.05:
        z=on(t,.05,.25); c.save(); c.translate(960,330); q=2-ease(z); c.scale(q,q); text(c,'422 000',0,70,270,'#fff',out=30,a=z); c.restore(); tag(c,'ВОШЛИ В РОССИЮ',960,510,58,RED,k=on(t,2.4))
def c1b(c,t,d):
    c.save(); shot(c,1.0,1.1,t,d,960,800); bg(c,'snow',t*40+500,760); crowd(c,t,[(770,.27),(880,.42)],dens=.22,cold=1,rag=3,mood='cold',seed=4,flip=True,gun=False,speed=.6)
    person(c,960,1085,.8,'jean',t*4,'cold',True,rag=3,cold=1); weather(c,'snow',t,170); c.restore()
    z=on(t,.7,.25); c.save(); c.translate(960,330); q=2-ease(z); c.scale(q,q); text(c,'10 000',0,70,270,YEL,out=30,a=z); c.restore(); tag(c,'ВЕРНУЛИСЬ',960,510,58,BLU,k=on(t,.2))
def grid42(c,t,t0,t1,snow=False):
    flat(c,'#2c3f73','#141d3d',rays='#ffffff',t=t)
    if snow: weather(c,'snow',t,80)
    for i in range(42):
        x=960+(i%14-6.5)*128; y=[470,740,1010][i//14]; me=i==24; dead=0 if me else cl((t-t0-rnd(i,'dd')*(t1-t0))/.35)
        if dead<1:
            c.save(); c.translate(x,y); c.rotate(dead*1.5); c.push_group(); person(c,0,0,.44+(0.1*io((t-t1)/.6) if me else 0),'jean' if me else 'french',None,'shock' if dead else('happy' if not snow else 'ok'),blink=blink(t+i)); c.pop_group_to_source(); c.paint_with_alpha(1-dead); c.restore()
        if dead>0: c.push_group(); text(c,'×',x,y-40,90,'#8fa3d6',sh=False); c.pop_group_to_source(); c.paint_with_alpha(dead*.6)
def c1c(c,t,d): grid42(c,t,.8,2.7); tag(c,'1 ИЗ 42',960,175,96,RED,k=on(t,2.6))
def c1d(c,t,d):
    c.save(); shot(c,1,1.08,t,d); bg(c,'frost',t*20,800); crowd(c,t,[(790,.22),(850,.3)],dens=.7,cold=1,mood='shock',seed=8,flip=True,speed=1.6)
    k=back(cl(t/.8)); person(c,1000,1090+700*(1-k),2.05,'moroz',None,'angry',look=(-1,1),arms=((-190,-250+sin(t*3)*20),(190,-250-sin(t*3)*20))); weather(c,'snow',t,260,3); c.restore()
    tag(c,'ГЕНЕРАЛ МОРОЗ',960,930,110,'#3a7fc4',k=on(t,1.8),rot=-.03)
def bars(c,t,ts,flk,title=None):
    flat(c,'#33406e','#171d3c'); D=[('НЕМАН','июнь',340),('ВИТЕБСК','июль',175),('СМОЛЕНСК','август',145),('МОСКВА','сентябрь',100),('ВЯЗЬМА','ноябрь',55)]
    c.move_to(180,880); c.line_to(1760,880); col(c,'#fff',.8); c.set_line_width(8); c.stroke()
    for i,(n,m,v) in enumerate(D):
        z=ease((t-ts[i])/.45); x=300+i*270; h=v*1.72*z
        if z<=0: continue
        rr(c,x-90,880-h,180,h,10); fs(c,['#f2b13c','#ee9a3a','#e97f38','#e56236','#e8372c'][i],8); text(c,n,x,940,38,'#fff'); text(c,m,x,985,32,'#b9c6ee')
        text(c,fmt(v*z)+' тыс.',x,880-h-28,50,'#fff',out=10)
    z=on(t,flk,.4); pop(c,1665,640,z,lambda:(flake(c,0,0,125,1,20,INK),flake(c,0,0,125,1,13,'#bfe9ff')),t*.3); 
    if z>0: text(c,'МОРОЗЫ',1665,860,50,'#bfe9ff',a=z)
def c1e(c,t,d): bars(c,t,[.2,.6,1,1.4,1.8],2.3); tag(c,'АРМИИ УЖЕ ПОЧТИ НЕТ',960,150,70,RED,k=on(t,4.0))
def lineup(c,t,ks,lit=None,q=True,stamps=None):
    flat(c,'#d8c9a4','#a08d63')
    for i in range(9):
        c.move_to(0,190+i*88); c.line_to(W,190+i*88); col(c,'#6d5d3c',.35); c.set_line_width(4 if i%2 else 8); c.stroke()
    rr(c,-20,960,W+40,200,0); fs(c,'#4b3a2c',8)
    for i in range(5):
        x=220+i*370; z=on(t,ks[i],.4)
        if z<=0: continue
        c.save(); c.translate(x,960+260*(1-back(z)))
        dark=lit is None or t<lit[i]
        c.push_group()
        if i==0: c.save(); c.translate(0,-160); bread(c,0,60,1.3); text(c,'×',0,120,250,RED,out=14); c.restore()
        if i==1: louse(c,0,-190,1.35,t)
        if i==2: person(c,0,0,1.05,'russian',None,'angry',gun=True)
        if i==3: person(c,0,0,1.05,'napoleon',None,'angry',arms=((-90,-140),(10,-180)))
        if i==4: person(c,0,0,1.2,'moroz',None,'angry')
        g=c.pop_group()
        if dark: c.set_source_rgba(.12,.09,.18,1); c.mask(g); text(c,'?',0,-220,190,YEL)
        else:
            c.set_source(g); c.paint()
        c.restore()
        if stamps and t>stamps[i]: tag(c,['ГОЛОД','БОЛЕЗНИ','БИТВЫ','УПРЯМСТВО','МОРОЗ'][i],x,860,50,RED,k=on(t,stamps[i],.25),rot=-.08)
def c1f(c,t,d):
    lineup(c,t,[1.6,1.9,2.2,2.5,2.8]); 
    if t<1.7: tag(c,'КТО УБИЙЦА?',960,520,150,RED,k=on(t,.1),rot=-.03)
    if t>4.2: tag(c,'ПОСЛЕДНИЙ',1700,330,54,BLU,k=on(t,4.2)); 
def c1g(c,t,d):
    c.save(); shot(c,1,1.06,t,d); bg(c,'june',t*80,800); crowd(c,t,ROWS,dens=1.1,seed=2); c.restore(); col(c,INK,.45); c.paint()
    if t<2.8:
        x=960; y=300+sin(t*8)*16; arrow(c,(x,y+260),(x,y),YEL,44); text(c,'СЛЕДИ ЗА СЧЁТЧИКОМ',960,700,84,'#fff',out=16,a=on(t,.2))
    else: text(c,'ОН БУДЕТ ПАДАТЬ',960,560,120,RED,out=22,a=on(t,2.8)); text(c,'ДО КОНЦА',960,700,120,'#fff',out=22,a=on(t,3.6))
def title(c,t,d):
    flat(c,'#b3261f','#3a0d1c',rays='#ffd0a0',t=t); shot(c,1,1.06,t,d)
    for i in range(7): person(c,330+i*210,1130+(i%2)*40,.8,'french',None,'ok' if i<1 else 'shock',cold=0)
    pop(c,960,330,on(t,.05,.35),lambda:text(c,'КТО УБИЛ',0,30,170,'#fff',out=26)); pop(c,960,520,on(t,.4,.35),lambda:text(c,'ВЕЛИКУЮ АРМИЮ?',0,40,150,YEL,out=28))
    tag(c,'РОССИЯ · 1812',960,680,54,INK,k=on(t,1))
# ---- глава 2 ----
def c2a(c,t,d):
    shot(c,1.0,1.1,t,d,760,700); bg(c,'june',t*24,800); crowd(c,t,[(790,.3),(850,.42)],dens=.9,seed=5)
    wv=-300+sin(t*9)*26 if t<2.6 else -135; person(c,700,1130,1.55,'jean',None,'happy' if t<4 else 'ok',blink=blink(t),arms=((-86,-135),(120 if t<2.6 else 86,wv)),gun=t>=2.6)
    tag(c,'ЖАН',1330,430,130,RED,k=on(t,.2)); tag(c,'20 ЛЕТ · ПЕХОТИНЕЦ',1330,610,58,INK,k=on(t,1.1)); tag(c,'ВЫМЫШЛЕННЫЙ ГЕРОЙ, НАСТОЯЩАЯ СУДЬБА',1330,740,34,'#5a6fb0',k=on(t,4.1))
def river(c,t,y0,y1,k='#4f9fd6',k2='#8fc9ee',ice=0):
    rr(c,-20,y0,W+40,y1-y0,0); fs(c,k,8)
    for i in range(26):
        x=(rnd('rv',i)*W+t*(40+rnd(i)*50))%(W+200)-100; y=y0+20+rnd('ry',i)*(y1-y0-40); rr(c,x,y,60+rnd(i)*80,8,4); col(c,k2,.8); c.fill()
    for i in range(ice):
        x=(rnd('ic',i)*(W+300)+t*(36+rnd(i)*30))%(W+300)-150; y=y0+34+rnd('iy',i)*(y1-y0-60); w=60+rnd(i,2)*90
        poly(c,[(x-w,y),(x-w*.5,y-20),(x+w*.6,y-17),(x+w,y+4),(x+w*.3,y+20),(x-w*.6,y+17)]); fs(c,'#eef7ff',5)
def bridge(c,y,k='#9a6638',burn=0,t=0,x0=-20,x1=W+20):
    for i in range(int((x1-x0)/160)+1): rr(c,x0+40+i*160,y,26,130,5); fs(c,'#7c5132',7)
    rr(c,x0,y-16,x1-x0,36,6); fs(c,k,8)
    if burn:
        for i in range(int((x1-x0)/110)): flame(c,x0+60+i*110,y-8,(.8+.5*rnd(i,'b'))*burn,t+i*.41)
def c2b(c,t,d):
    shot(c,1.08,1,t,d); bg(c,'june',120,700); river(c,t,760,1100); bridge(c,850); crowd(c,t,[(850,.55)],dens=1.25,seed=6)
    person(c,300+t*95,852,.6,'jean',t*6,'happy',gun=True); tag(c,'24 ИЮНЯ 1812',960,330,86,RED,k=on(t,.2)); tag(c,'РЕКА НЕМАН',960,470,58,'#2f7fb8',k=on(t,3.7))
def c2c(c,t,d):
    c.save(); shot(c,1.25,1,t,4.5,960,900); bg(c,'june',t*70,720); crowd(c,t+9,[(715,.16),(735,.2),(765,.26),(810,.35),(880,.48),(1050,.78)],dens=1.35,seed=7); c.restore()
    if t<4.2: tag(c,'САМАЯ БОЛЬШАЯ АРМИЯ ЕВРОПЫ',960,360,74,BLU,k=on(t,1.1))
    for i,(ks,n,v) in enumerate(((['#2f56c4','#fff','#e8372c'],'ФРАНЦУЗЫ',1),(['#fff','#d8304a'],'ПОЛЯКИ',0),(['#26232f','#fff'],'НЕМЦЫ',0),(['#3fa05a','#fff','#e8372c'],'ИТАЛЬЯНЦЫ',1))):
        k=on(t,4.4+[0,.8,1.5,2.2][i],.3)
        pop(c,330+i*400,480,k,lambda:(flag(c,-90,0,1,ks,t+i,v),text(c,n,0,56,44,'#fff',out=12,sh=False)))
def c2d(c,t,d):
    z=1.9-.35*io(t/3); mapa(c,t,.10*io((t-3.2)/3),0,(560,520,z),['ВИЛЬНО','ВИТЕБСК'],head=t>3)
    f=lambda p:(W/2+(p[0]-560)*z,H/2+(p[1]-520)*z); a=f(LL(24.2,55)); text(c,'НЕМАН',a[0]-20,a[1]+130,56,'#fff',out=16,sh=False)
    arrow(c,a,f(LL(26.6,55.75)),'#5a6fb0',30,io((t-.3)/1)); arrow(c,a,f(LL(24.6,55.9)),'#5a6fb0',22,io((t-.6)/1))
    if t>1.2: tag(c,'82 000 · ФЛАНГИ',1130,190,54,'#5a6fb0',k=on(t,1.2))
    if t>4.6: tag(c,'340 000 · НА МОСКВУ',1250,975,70,RED,k=on(t,4.8))
def c2e(c,t,d):
    flat(c,'#355a9c','#18264d',rays='#fff',t=t); rr(c,620,200,1180,700,20); fs(c,'#7a5232',12); rr(c,650,230,1120,640,8); fs(c,'#2f5d4a',6)
    text(c,'ПЛАН',1210,320,76,'#fff',sh=False)
    for i,(s,a) in enumerate((('ДОГНАТЬ РУССКИХ',1.5),('ОДНА БОЛЬШАЯ БИТВА',3.0),('ДОМОЙ ЧЕРЕЗ ПАРУ НЕДЕЛЬ',5.0))):
        z=on(t,a)
        if z>0: text(c,'%d. %s'%(i+1,s),710,440+i*140,56,'#fff',al='l',sh=False,a=z)
        if t>a+.6 and i<2 or t>a+1 and i==2: check(c,1690,425+i*140,34*back(on(t,a+.6)))
    person(c,350,1080,1.45,'napoleon',None,'happy',look=(1,0),blink=blink(t),arms=((-90,-140),(170,-270+sin(t*4)*18))); limb(c,[(596,690+sin(t*4)*26),(720,600+sin(t*4)*20)],9,'#e0b27a')
def c2f(c,t,d):
    shot(c,1,1.05,t,d); bg(c,'june',300,820); person(c,620,1040,1.15,'napoleon',None,'shock' if t>2 else 'ok',look=(1,0),arms=((-90,-140),(120,-300)))
    c.save(); c.translate(760,690); c.rotate(-.08); rr(c,-20,-24,120,48,8); fs(c,'#d9a520',7); rr(c,95,-32,120,64,8); fs(c,'#b5822a',7); c.restore()
    if t<2: tag(c,'ОДНА ПРОБЛЕМА',1330,360,72,RED,k=on(t,.2))
    else:
        pop(c,1420,900,on(t,2,.3),lambda:(rr(c,-9,-120,18,130,4),fs(c,'#7c5132',6),rr(c,-250,-320,500,210,14),fs(c,'#f6ecd6',9),text(c,'РУССКИХ',0,-230,72,INK,sh=False),text(c,'ТУТ НЕТ',0,-150,72,RED,sh=False)))
        x=((t-2)*500)%2400; c.save(); c.translate(x-200,985-abs(sin(t*7))*40); c.rotate(t*7)
        for i in range(9): c.save(); c.rotate(i*.7); ell(c,8*sin(i*2),6*cos(i*3),72-i*4,46-i*2); col(c,['#8a6a3a','#a9854f','#6d5230'][i%3]); c.set_line_width(6); c.stroke(); c.restore()
        c.restore()
# ---- глава 3 ----
def c3b(c,t,d):
    shot(c,1.05,1,t,d); bg(c,'heat',t*10,800); house(c,1450,840,1.2,burn=1,t=t); house(c,1130,820,.9,burn=1 if t>1.5 else 0,t=t); smoke(c,1450,560,1.3,t); 
    crowd(c,t,[(870,.4)],'russian',dens=.7,flip=True,seed=9); x=760-t*60; wagon(c,x,1010,1,flip=True,wr=-t*2); horse(c,x-370,1010,.85,t*5,flip=True)
    person(c,1240,1040,1,'russian',None,'angry',arms=((-150,-210),(86,-135))); flame(c,1090,830,.8,t); tag(c,'НИ КРОШКИ ВРАГУ',620,250,64,'#2f7d4b',k=on(t,.4))
def c3c(c,t,d):
    shot(c,1,1.07,t,d,1000,800); bg(c,'rain',30,800); sh=sin(t*20)*3*(t>1.7)
    wagon(c,850+sh,1000,1.25,rot=-.09,sink=46,wr=t*5); ell(c,850,1062,420,60); fs(c,'#4a3b28',7); horse(c,1370+sh,1010,1.05,None); person(c,430+sh,1020,.95,'french',None,'angry',arms=((-86,-135),(150,-230)),rag=1)
    for i in range(6):
        q=(t*1.6+i/6)%1; circ(c,740-q*200,980-sin(q*pi)*150+i*6,12); fs(c,'#4a3b28',4)
    weather(c,'rain',t,70); tag(c,'ОБОЗ ЗАСТРЯЛ',960,260,72,'#7a5b34',k=on(t,1.9))
def c3d(c,t,d):
    fl=t%2.6<.12; bg(c,'rain',t*20+400,800); 
    if fl: col(c,'#fff',.6); c.paint()
    for i,(x,y,s) in enumerate(((330,870,.6),(900,850,.55),(1500,880,.65),(600,1010,.95),(1250,1030,1.0))):
        dd=t>2.3+i*.4; horse(c,x+(0 if dd else sin(t*3+i)*5),y,s,None,['#8a5a38','#6e4a36','#a5764c'][i%3],dead=dd)
    person(c,1680,1040,.9,'french',None,'sad',flip=True,look=(1,1)); weather(c,'rain',t,220)
    tag(c,'ЛИВНИ',960,230,90,'#3f6a9a',k=on(t,.9)) if t<4.6 else tag(c,'−10 000 ЛОШАДЕЙ',960,230,96,RED,k=on(t,4.6))
def c3e(c,t,d):
    flat(c,'#e8a23c','#8a4a22',rays='#fff',t=t); horse(c,900,1000,1.55,None); 
    def truck(): rr(c,-120,-70,150,110,8); fs(c,'#4f8fd6',8); rr(c,30,-40,80,80,12); fs(c,'#e8372c',8); rr(c,52,-26,44,36,5); fs(c,'#d8f0ff',5); wheel(c,-70,46,30); wheel(c,66,46,30)
    def gun(): cannon(c,-20,70,.62)
    def med(): rr(c,-90,-70,180,140,16); fs(c,'#fff',9); rr(c,-16,-48,32,96,3); col(c,RED); c.fill(); rr(c,-48,-16,96,32,3); c.fill()
    for x,a,fn,n in((330,1.4,truck,'ГРУЗОВИК'),(960,2.4,gun,'ТЯГАЧ'),(1590,3.5,med,'СКОРАЯ')):
        y=300
        pop(c,x,y,on(t,a),lambda:(circ(c,0,0,165),fs(c,'#fff6e0',9),fn(),text(c,n,0,140 if x!=960 else 138,44,'#fff',out=12,sh=False)))
def c3f(c,t,d):
    if t<2.3:
        flat(c,'#7a2a2a','#2a1020'); horse(c,560,860,.95,None,dead=t>.6); arrow(c,(870,640),(1100,640),YEL,34,on(t,.9)); bread(c,1430,650,1.7); 
        if t>1.7: cross(c,1430,650,120*back(on(t,1.7)))
        return
    t-=2.3; shot(c,1,1.06,t,d-2.3); bg(c,'heat',t*30,800); house(c,1560-t*30,840,1); house(c,1300-t*30,830,.7)
    person(c,640,1060,1.3,'jean',t*5,'sad',look=(1,0),rag=1); c.save(); c.translate(1010,340); 
    pop(c,0,0,on(t,.3),lambda:(rr(c,-190,-150,380,300,40),fs(c,'#fff',9),rr(c,-90,-80,180,160,22),fs(c,'#a4774d',8),rr(c,-60,-100,120,30,10),fs(c,'#7c5132',7),text(c,'0',0,40,110,'#fff'))); c.restore()
def c3g(c,t,d):
    shot(c,1,1.1,t,d,960,700); bg(c,'dusk',200,800)
    for i in range(3):
        q=cl((t-.2*i)/2.0); s=.8-.55*q; c.push_group(); person(c,960+(i-1)*260*(1-q*.8),1040-230*q,s,'french',t*6+i,'ok',gun=True); c.pop_group_to_source(); c.paint_with_alpha(1-cl((q-.7)/.3))
    for i in range(9): tree(c,180+i*200,900+(i%2)*50,1.7 if abs(i-4)>1 else .01,'#241a34')
    if t>1.8: shako(c,960,960,.8*back(on(t,1.8)),.5); 
def c3h(c,t,d):
    mapa(c,t,.10+.24*io(t/4),0,(620,540,1.55),['НЕМАН','ВИЛЬНО','ВИТЕБСК']); tag(c,'БОЛЬШИХ БИТВ: 0',1000,980,84,RED,k=on(t,2.3))
# ---- глава 4 ----
def c4b(c,t,d):
    if t<3.0:
        shot(c,1,1.06,t,d); bg(c,'heat',t*40,780); crowd(c,t,ROWS,dens=.95,seed=12,mood='sad',speed=.7); weather(c,'dust',t,60); tag(c,'ИЮЛЬ · ЖАРА',960,240,86,'#d9651f',k=on(t,.1)); return
    t-=3; bg(c,'heat',500,640,False); ell(c,1050,900,560,130); fs(c,'#8a7a4a',9); ell(c,1050,890,470,96); fs(c,'#a7985e',0)
    person(c,470,1030,1.25,'jean',None,'ok',look=(1,1),rot=.22,arms=((-70,-140),(170,-150)))
    for i in range(7):
        x=760+i*95; y=890+sin(t*3+i)*26; circ(c,x,y,24); fs(c,['#7ac25a','#c25a9a','#5ac2b8'][i%3],5); circ(c,x-8,y-4,4); col(c,INK); c.fill(); circ(c,x+8,y-4,4); c.fill()
        for j in range(6): q=j*pi/3+t; c.move_to(x+cos(q)*24,y+sin(q)*24); c.line_to(x+cos(q)*36,y+sin(q)*36); col(c,INK); c.set_line_width(5); c.stroke()
def c4c(c,t,d):
    bg(c,'dusk',100,780); tent(c,330,900,1.2); tent(c,960,880,1); tent(c,1560,900,1.2)
    for i in range(4): person(c,430+i*430,945+(i%2)*40,.75,'french',None,'sleep' if i%2 else 'sad',rot=-1.45,hat=False,legs=True)
    text(c,'БОЛЬНЫХ ВСЁ БОЛЬШЕ',960,250,76,'#fff',out=16,a=on(t,.3))
def c4d(c,t,d):
    c.save(); z=1+.5*io((t-1)/3); shot(c,z,z,0,1,1060,560); flat(c,'#3565dc','#2447a4')
    for i in range(40): c.move_to(i*70-300,-50); c.line_to(i*70+500,1150); col(c,'#2f5bc4'); c.set_line_width(9); c.stroke()
    rr(c,860,-60,400,1200,0); fs(c,'#f6f1e2',9)
    for sx in(890,1230):
        for i in range(18): rr(c,sx-5,i*66-20+8,10,38,4); col(c,'#b9ad8e'); c.fill()
    louse(c,1060,500,1.5*back(on(t,1.6,.5)),t); c.restore(); tag(c,'ВОШЬ',400,360,120,RED,k=on(t,2.8)); tag(c,'ПЕРЕНОСИТ СЫПНОЙ ТИФ',400,560,42,INK,k=on(t,4.4))
def c4e(c,t,d):
    shot(c,1,1.12,t,d,960,820); c.rectangle(0,0,W,H); col(c,'#9fd0ea'); c.fill()
    for i in range(9): rr(c,60+i*215,250-(i%3)*60,170,400,4); fs(c,['#c9d3e0','#b5c3d6','#dbd6cc'][i%3],6); [ (rr(c,85+i*215+a*46,290-(i%3)*60+b*58,28,34,3),col(c,'#6d86a8'),c.fill()) for a in range(3) for b in range(3)]
    rr(c,-20,520,W+40,700,0); fs(c,'#8f6a43',9); rr(c,-20,520,W+40,40,0); fs(c,'#79a85a',7); poly(c,[(230,560),(1690,560),(1560,1100),(360,1100)]); fs(c,'#5f4329',9)
    for i in range(30):
        x=440+rnd('s',i)*1040; y=740+rnd('s',i,2)*280; z=on(t,1.6+rnd(i)*2.4,.25)
        if z>0: (skull(c,x,y,.7*z,rnd(i,5)-.5) if i%2 else bone(c,x,y,.75*z,rnd(i,6)*3))
    person(c,190,560,.72,'doctor',None,'shock',look=(1,1)); tag(c,'ВИЛЬНЮС · 2001 ГОД',960,150,74,INK,k=on(t,.3)) if t<4.7 else None
    if t>4.6: tag(c,'БОЛЬШЕ 2 000 СОЛДАТ',960,190,70,RED,k=on(t,4.9))
def c4f(c,t,d):
    flat(c,'#cfe6ee','#7fa9bd'); rr(c,-20,900,W+40,300,0); fs(c,'#e9eef2',9); person(c,330,1010,1.35,'doctor',None,'happy' if t>3 else 'ok',look=(1,0),blink=blink(t),arms=((-86,-135),(140,-230)))
    c.save(); c.translate(560,640); c.scale(1.2,1.2); c.move_to(-46,-50); c.curve_to(-60,-90,-10,-90,0,-66); c.curve_to(10,-90,60,-90,46,-50); c.curve_to(44,0,34,70,20,70); c.curve_to(8,70,12,16,0,16); c.curve_to(-12,16,-8,70,-20,70); c.curve_to(-34,70,-44,0,-46,-50); c.close_path(); fs(c,'#fffdf2',8); c.restore()
    rr(c,860,170,900,720,20); fs(c,'#fff',9); text(c,'НАШЛИ В ЗУБАХ:',1310,265,62,INK,sh=False)
    for i,(s,a,y) in enumerate((('СЫПНОЙ ТИФ',3.0,0),('ОКОПНАЯ ЛИХОРАДКА',4.3,1),('ПАРАТИФ',10.2,2),('ВОЗВРАТНЫЙ ТИФ',11.1,3))):
        z=on(t,a)
        if i==2 and t>6.3: tag(c,'НОВОЕ В 2025',1310,572,46,BLU,k=on(t,6.4))
        if z>0: Y=375+y*92+(130 if y>1 else 0); check(c,940,Y-18,26*back(z)); text(c,s,1000,Y,56,RED if y>1 else INK,al='l',sh=False,a=z)
def c4g(c,t,d):
    mapa(c,t,.34+.14*io(t/5),0,(760,520,1.6),['ВИЛЬНО','ВИТЕБСК','СМОЛЕНСК'],head=False); 
    if t>2.6:
        tag(c,'БЫЛО 340 000',500,985,64,'#5a6fb0',k=on(t,2.9)); tag(c,'ОСТАЛОСЬ 175 000',1300,985,78,RED,k=on(t,5.4))
def c4h(c,t,d):
    shot(c,1,1.05,t,d); bg(c,'heat',t*30,780); k=1.1-.75*io(t/d); crowd(c,t,ROWS,dens=1.1*max(.25,k),seed=20,speed=.7,mood='sad')
    for s,a,x,k in(('ОХРАНА ДОРОГ',.6,380,'#5a6fb0'),('УМЕРЛИ',3.2,850,RED),('ЗАБОЛЕЛИ',4.0,1210,RED),('СБЕЖАЛИ',5.2,1590,RED)): tag(c,s,x,260,46,k,k=on(t,a))
def c4i(c,t,d):
    shot(c,1,1.08,t,d,960,700); bg(c,'june',0,800); s=1+sin(t*2.5)*.02
    c.save(); c.translate(1010,890); c.scale(1,s); c.rotate(-1.35); person(c,-20,430,1.7,'moroz',None,'sleep',legs=True); c.restore()
    for i in range(3): q=(t*.5+i/3)%1; text(c,'Z',700-q*160+i*12,560-q*330,60+70*q,'#fff',a=1-q,out=8)
    tag(c,'ЛЕТО. СНЕГА НЕТ',960,190,76,'#d9651f',k=on(t,.1)); 
# ---- глава 5 ----
def c5b(c,t,d):
    shot(c,1,1.06,t,d); bg(c,'autumn',50,790); crowd(c,t,[(800,.34),(860,.44)],'russian',walk=False,dens=1.2,seed=3,flip=True,speed=0); cannon(c,420,960,.7,True); cannon(c,1560,960,.7,True)
    person(c,960,1080,1.3,'kutuzov',None,'sly',blink=blink(t),look=(-1,0)); tag(c,'7 СЕНТЯБРЯ',960,170,76,RED,k=on(t,.1)); tag(c,'БОРОДИНО',960,350,100,INK,k=on(t,1.8))
def c5c(c,t,d):
    flat(c,'#f2b13c','#b5542a',rays='#fff',t=t); person(c,960,1120,1.4,'napoleon',None,'happy',blink=blink(t),arms=((-150,-300+sin(t*10)*14),(150,-300-sin(t*10)*14))); confetti(c,t)
    if t>1.6: tag(c,'НАКОНЕЦ-ТО!',960,200,90,RED,k=on(t,1.6))
def confetti(c,t):
    for i in range(70):
        y=(rnd('c',i)*1300+t*(260+200*rnd(i)))%1250-80; x=rnd('c',i,2)*W+sin(t*3+i)*30; c.save(); c.translate(x,y); c.rotate(t*4+i); rr(c,-11,-7,22,14,3); col(c,[RED,YEL,GRN,BLU,'#fff'][i%5]); c.fill(); c.restore()
def c5d(c,t,d):
    q=sin(t*47)*7*max(0,1-(t%.8)*2.5); c.translate(q,q*.6); bg(c,'autumn',300,770)
    for i in range(6): smoke(c,150+i*330,900,1.0,t+i,'#efe6da',6,.35)
    for i in range(3):
        a=((t+i*.27)%.8)/.8; f=max(0,1-a*1.25); cannon(c,300+i*60,850+i*105,.75+i*.13,fire=f,kick=f*.8)
        a=((t+.4+i*.27)%.8)/.8; f=max(0,1-a*1.25); cannon(c,1620-i*60,850+i*105,.75+i*.13,True,fire=f,kick=f*.8)
    for i in range(6): 
        a=(t*1.5+i/6)%1; x=500+a*900 if i%2 else 1400-a*900; circ(c,x,700-sin(a*pi)*260,17); fs(c,'#26232f',4)
    tag(c,'БОЛЬШЕ 1 000 ПУШЕК',960,190,84,RED,k=on(t,.4))
def c5e(c,t,d):
    shot(c,1.06,1,t,d); bg(c,'dusk',300,740)
    for i in range(34):
        x=rnd('h',i)*W; y=790+rnd('h',i,2)*270; s=.25+(y-740)/330*.45; (shako(c,x,y,s,rnd(i)*2-1) if i%3 else cr(c,x,y,s*1.4))
    for i in range(5): smoke(c,200+i*400,900,1.2,t*.6+i,'#2a2036',7,.4)
    if t>2.7: 
        z=on(t,2.8,.25); c.save(); c.translate(960,350); c.scale(1.8-.8*ease(z),1.8-.8*ease(z)); text(c,'70 000',0,70,250,'#fff',out=30,a=z); c.restore(); tag(c,'УБИТЫ И РАНЕНЫ ЗА ОДИН ДЕНЬ',960,510,54,RED,k=on(t,4.6))
def cr(c,x,y,s):
    c.save(); c.translate(x,y); c.scale(s,s); rr(c,-10,-150,20,150,3); fs(c,'#7c5132',7); rr(c,-46,-115,92,20,3); fs(c,'#7c5132',7); c.restore()
def c5f(c,t,d):
    shot(c,1.12,1,t,d); bg(c,'late',100,780); 
    for i in range(16): shako(c,rnd('q',i)*W,830+rnd('q',i,2)*200,.3+rnd(i)*.25,rnd(i)*2-1)
    for i in range(3): smoke(c,300+i*650,860,1,t*.6+i,'#6b6670',6,.35)
    person(c,620,1060,1.25,'jean',None,'ok' if t<1.2 else('shock' if t<4.6 else 'sad'),look=(1,0),blink=blink(t),rag=2)
    if t>2.4: tag(c,'РУССКИХ НЕТ' if t<6 else 'ОНИ ПРОСТО УШЛИ',1340,400,72,'#2f7d4b',k=on(t,3.8) if t<6 else on(t,6))
def c5g(c,t,d):
    if t<5.0:
        flat(c,'#d9a02c','#7a4a1a',rays='#fff' if t<2.3 else None,t=t); 
        rr(c,560,860,800,300,12); fs(c,'#fff6e0',9); text(c,'1' if t<2.3 else '1 ?',960,1010,140,RED,sh=False); person(c,960,862,1.08,'napoleon',None,'happy' if t<2.3 else 'sad',blink=blink(t),arms=((-90,-140),(120,-330)) if t<2.3 else None)
        if t<2.3: confetti(c,t)
        else: tag(c,'БЫСТРО НЕ ЗАМЕНИТЬ',960,180,80,RED,k=on(t,2.7))
        return
    t-=5; bg(c,'autumn',t*150,800); arrow(c,(1500,560),(420,560),YEL,38,io(t/2)); text(c,'ПАРИЖ',300,480,70,out=14); text(c,'МОСКВА',1600,480,70,out=14); text(c,'≈ 2 500 КМ',960,480,120,'#fff',out=22,a=on(t,.8)); person(c,1500-1000*io(t/3.5),1030,.9,'french',t*7,'sad',flip=True)
# ---- глава 6 ----
def moscow(c,y,s=1,burn=0,t=0,off=0):
    for i in range(9):
        x=110+i*215; h=rnd('mo',i)
        if i in(1,4,7): church(c,x,y,(.95 if i!=4 else 1.3)*s,['#f3e4cc','#e9c6b2','#dfe6d6'][i%3],['#f2b92e','#4a9fd6','#f2b92e'][i//3] if not burn else '#f2b92e')
        else: house(c,x,y,(.85+h*.35)*s,['#d9a066','#c98a6a','#d8c08a'][i%3],burn=burn and(1 if rnd('bb',i)<burn else 0),t=t)
def c6a(c,t,d):
    shot(c,1.0,1.12,t,d,960,560); bg(c,'gold',0,760,False); moscow(c,775); 
    for y,s in((900,.42),(1010,.62),(1160,.9)):
        for i in range(int(17/s*.42)): back_sold(c,(i+.5*(y==1010))*W/(17/s*.42)+30,y+rnd(i,y)*14,s)
    tag(c,'14 СЕНТЯБРЯ',560,215,70,RED,k=on(t,.1)); 
    if t>1.6: tag(c,'МОСКВА',560,365,110,INK,k=on(t,1.7))
def back_sold(c,x,y,s):
    def f(q):
        q.translate(110*s+6,540*s); q.scale(s,s); limb(q,[(-66,-222),(-86,-135)],34,'#2f56c4'); limb(q,[(66,-222),(86,-135)],34,'#2f56c4'); limb(q,[(-32,-115),(-32,-20)],36,'#f2ead8'); limb(q,[(32,-115),(32,-20)],36,'#f2ead8')
        rr(q,-72,-250,144,155,16); fs(q,'#2f56c4',7); rr(q,-50,-240,100,100,12); fs(q,'#a4774d',7); circ(q,0,-322,82); fs(q,'#5b3a26',7); poly(q,[(-74,-372),(74,-372),(88,-492),(-88,-492)]); fs(q,'#26232f',7); ell(q,0,-508,14,24); fs(q,RED,5)
    q=_layer(('back',s),f,int(220*s)+12,int(560*s)); c.set_source_surface(q,int(x-110*s),int(y-540*s)); c.paint()
from art import _layer
def c6b(c,t,d):
    flat(c,'#f7b267','#c9662e',rays='#fff',t=t); person(c,960,1130,1.3,'jean',None,'happy',look=(0,-1),blink=blink(t),rag=2)
    for x,a,fn,n in((360,1.1,lambda:house(c,0,70,.75),'ТЕПЛО'),(960,2.3,lambda:bread(c,0,0,1),'ЕДА'),(1560,3.1,lambda:text(c,'МИР',0,30,90,GRN),'')):
        pop(c,x,290 if x!=960 else 255,on(t,a),lambda:(ell(c,0,0,220,150 if x!=960 else 120),fs(c,'#fff',9),fn()))
def c6c(c,t,d):
    shot(c,1,1.15,t,d,960,640); bg(c,'late',0,760,False); moscow(c,790); rr(c,-20,790,W+40,320,0); fs(c,'#a39a8c',8)
    for i in range(40): rr(c,rnd('k',i)*W,810+rnd('k',i,2)*250,60,22,8); col(c,'#8d8476'); c.fill()
    person(c,960,1060,.9,'jean',None,'shock',look=(sin(t*2),0),rag=2); tag(c,'НИКОГО',1420,300,100,INK,k=on(t,.5))
def c6d(c,t,d):
    shot(c,1,1.08,t,d,960,700); bg(c,'fire',0,760,False); b=.25+.8*io(t/3); moscow(c,790,1,b,t); 
    for i in range(6): smoke(c,120+i*340,560,1.6,t+i,'#1d1020',8,.5)
    rr(c,-20,790,W+40,320,0); fs(c,'#2a1220',8); crowd(c,t,[(900,.45),(1050,.75)],dens=.8,mood='shock',speed=1.7,seed=31); weather(c,'ember',t,150)
def c6e(c,t,d):
    flat(c,'#5a2036','#1f0e1e'); text(c,'ДОМА МОСКВЫ',960,215,76,'#fff')
    for i in range(9):
        b=t>1.6+i*.2 and i<6.5; house(c,260+i*175,620,.62,burn=1 if b else 0,t=t+i)
    text(c,'из 9 000 сгорело',960,790,60,'#ffd9b0',a=on(t,1)); z=on(t,2.2,.25)
    if z>0: text(c,'БОЛЬШЕ 6 500',960,950,150,RED,out=24,a=z)
    weather(c,'ember',t,60)
def c6f(c,t,d):
    shot(c,1,1.08,t,d,960,640); c.rectangle(0,0,W,H); col(c,'#4a2a3a'); c.fill(); rr(c,1080,120,640,620,8); fs(c,'#7a4a2a',12)
    c.save(); rr(c,1110,150,580,560,4); c.clip(); c.translate(860,60); c.scale(.55,.75); bg(c,'late',0,760,False)
    for i in range(6): house(c,420+i*210,800,1,burn=2)
    for i in range(4): smoke(c,500+i*260,700,1.2,t+i)
    c.restore(); rr(c,1390,150,20,560,2); fs(c,'#7a4a2a',5); c.rectangle(0,900,W,300); fs(c,'#6b3f2a',9)
    rr(c,430,380,420,560,40); fs(c,'#a02a2a',11); rr(c,470,420,340,420,24); fs(c,'#c43a34',7); person(c,640,1010,1.25,'napoleon',None,'angry' if t>2.4 else 'ok',look=(1,0),blink=blink(t),arms=((-90,-140),(100,-140+abs(sin(t*6))*14)))
    if t>2.4: 
        pop(c,860,285,on(t,2.6),lambda:(ell(c,0,0,250,130),fs(c,'#fff',9),text(c,'ГДЕ ПИСЬМО',0,-8,52,INK,sh=False),text(c,'О МИРЕ?',0,55,52,RED,sh=False)))
def c6g(c,t,d):
    flat(c,'#3a4a7a','#171d3c'); n=int(1+34*io(t/6.3)) ; fl=(t*7)%1 if t<6.3 else 1
    rr(c,560,230,800,700,26); col(c,INK,.5); c.fill(); rr(c,540,210,800,700,26); fs(c,'#fff',10); rr(c,540,210,800,150,26); fs(c,RED,10); text(c,'МОСКВА. ДЕНЬ',940,312,70,'#fff',sh=False); text(c,str(n),940,760,400,INK,sh=False)
    for i in range(5): circ(c,640+i*150,212,18); fs(c,'#cfd8e6',6)
    if t<6.3: c.save(); c.translate(940,370); c.scale(1,1-fl); rr(c,-390,0,780,530,10); col(c,'#eceff6'); c.fill(); c.restore()
    person(c,280,1060,1.05,'napoleon',None,'angry' if t<4 else 'sad',look=(1,0),blink=blink(t))
    for i,a in enumerate((.6,1.6,2.6)):
        if t>a and t<4.6: tag(c,'%d-я НЕДЕЛЯ'%(i+1),1610,420+i*130,48,'#5a6fb0',k=on(t,a))
    if t>3.2 and t<4.7: tag(c,'ОТВЕТА НЕТ',1610,830,54,RED,k=on(t,3.3))
    if t>7.2: tag(c,'ХВАТИЛО БЫ УЙТИ',1600,480,48,GRN,k=on(t,7.4)); tag(c,'ДО ЗИМЫ',1600,600,64,GRN,k=on(t,10.6))
def c6h(c,t,d):
    flat(c,'#3565dc','#16275c',rays='#fff',t=t); person(c,420,1110,1.45,'jean',None,'ok',blink=blink(t),look=(1,-1),rag=2)
    pop(c,1180,480,on(t,.1),lambda:(rr(c,-520,-230,1040,440,60),fs(c,'#fff',12),poly(c,[(-380,205),(-460,330),(-240,205)]),fs(c,'#fff',0),text(c,'СКОЛЬКО БЫ',0,-40,120,INK,sh=False),text(c,'ЖДАЛ ТЫ?',0,110,140,RED,sh=False)))
# ---- глава 7 ----
def c7a(c,t,d):
    shot(c,1,1.06,t,d,960,800); bg(c,'autumn',t*40,780); moscow_far(c,t); x=(t*42)
    crowd(c,t,[(800,.3),(860,.42)],dens=.9,mood='sad',rag=2,seed=41,speed=.7)
    wagon(c,420+x,1000,1.15,load='loot',wr=t*1.6); horse(c,820+x,1000,.95,t*3.6); wagon(c,-250+x,1000,1.15,load='loot',wr=t*1.6); person(c,1230+x,1040,1.05,'jean',t*4,'sad',rag=3); 
    candle(c,1330+x,860,.75,.1)
    tag(c,'19 ОКТЯБРЯ',960,170,76,RED,k=on(t,.1)); 
    if t>5.5: tag(c,'ЕДЫ НЕТ',1400,330,64,INK,k=on(t,5.6)); tag(c,'ЗОЛОТО ЕСТЬ',560,330,64,'#d9a520',k=on(t,7))
def moscow_far(c,t):
    for i in range(3): church(c,200+i*170-t*8,770,.42+.1*(i==1),dome='#8a7a5a')
    smoke(c,300-t*8,640,.9,t)
def c7b(c,t,d):
    z=2.25; cx,cy=1540,485; f=lambda p:(W/2+(p[0]-cx)*z,H/2+(p[1]-cy)*z); mj=f(LL(36.8,55))
    pr=.055*2*io((t-.6)/3)+ (0.09*io((t-12.4)/3.2)); mapa(c,t,1,pr,(cx,cy,z),['МОСКВА','БОРОДИНО','ВЯЗЬМА']); circ(c,mj[0],mj[1],28); fs(c,'#fff',12); text(c,'МАЛОЯРОСЛАВЕЦ',mj[0]+75,mj[1]+40,54,'#fff',al='l',out=18,sh=False)
    if t>.6 and t<11: arrow(c,(mj[0]+10,mj[1]+40),(mj[0]-120,1010),GRN,30,on(t,1.2,.8)); 
    if 1.8<t<4.2: tag(c,'НА ЮГ, ТАМ ЕСТЬ ЕДА',620,880,54,GRN,k=on(t,1.9))
    if t>4.6:
        pop(c,mj[0]+270,1185,on(t,6.2),lambda:person(c,0,0,.95,'kutuzov',None,'sly',look=(-1,-1))); 
        if t>7: cross(c,mj[0]-50,mj[1]+130,48*back(on(t,7)))
    if 8<t<11: 
        for i in range(5): 
            q=(t*2+i/5)%1; circ(c,mj[0]+cos(i*2.1)*70,mj[1]+sin(i*2.1)*44,20+50*q); col(c,'#ffb52e' if i%2 else '#fff',1-q); c.fill()
    if t>12.4: tag(c,'СТАРАЯ ДОРОГА',560,960,76,RED,k=on(t,14.6))
def c7c(c,t,d):
    shot(c,1,1.05,t,d); bg(c,'late',t*50,790); 
    for i in range(4): house(c,(300+i*560-t*50),850,.9,burn=2); smoke(c,300+i*560-t*50,760,.9,t+i,'#4a4450',6,.4)
    crowd(c,t,[(900,.5),(1055,.8)],dens=.75,mood='sad',rag=3,seed=44,speed=.6,flip=True,gun=False)
    for s,a,x in(('СЪЕДЕНО',.5,460),('СОЖЖЕНО',1.3,960),('РАЗГРАБЛЕНО',2.2,1500)): tag(c,s,x,230,60,RED,k=on(t,a))
def c7d(c,t,d):
    shot(c,1,1.12,t,d,960,800); bg(c,'late',200,740)
    for i in range(40): x=rnd('z',i)*W; y=780+rnd('z',i,2)*160; (shako(c,x,y,.2+rnd(i)*.2,rnd(i)*2-1) if i%2 else cr(c,x,y,.5+rnd(i)*.3))
    crow(c,t); person(c,1250-t*70,1070,1.2,'jean',t*3.4,'sad',True,look=(0,1),rag=3); tag(c,'СНОВА БОРОДИНО',960,190,76,INK,k=on(t,.6)); 
    if t>2.3: tag(c,'ПРОШЛО 7 НЕДЕЛЬ',960,352,52,RED,k=on(t,2.5))
def crow(c,t):
    for i in range(5):
        x=(rnd('cr',i)*W+t*70)%W; y=360+rnd('cr',i,2)*200; w=sin(t*9+i)*24; c.move_to(x-46,y-w); c.curve_to(x-20,y-20,x-8,y-6,x,y); c.curve_to(x+8,y-6,x+20,y-20,x+46,y-w); col(c,INK); c.set_line_width(9); c.stroke()
def c7e(c,t,d):
    bg(c,'late',-t*160,780)
    crowd(c,t,[(850,.42),(1060,.8)],dens=.6,mood='shock',rag=3,seed=47,speed=1.2,flip=True,gun=False,x1=1000)
    for i in range(2): x=1760-i*330-min(t,2.2)*60; y=930+i*110; horse(c,x,y,.95,t*11+i,['#3f2e2a','#7a5238'][i],True); person(c,x+10,y-130,.8,'cossack',None,'angry',True,arms=((-86,-135),(110,-230)),legs=False); limb(c,[(x+90,y-420+30),(x-330,y-250)],9,'#7c5132')
    if t>1.2: 
        for i in range(3): tree(c,80+i*110,1000,2,'#4a4a48'); 
        person(c,330,1080,.9,'partisan',None,'angry',arms=((-86,-135),(120,-260)))
    if t<2.8: tag(c,'КАЗАКИ',1500,240,70,'#26408c',k=on(t,.4)); tag(c,'ПАРТИЗАНЫ',430,240,70,'#7a5230',k=on(t,1.6))
    else:
        z=on(t,4.8,.25); 
        if z>0: c.save(); c.translate(960,380); c.scale(1.7-.7*ease(z),1.7-.7*ease(z)); text(c,'55 000',0,60,230,RED,out=28,a=z); c.restore()
# ---- глава 8 ----
def c8b(c,t,d):
    if t<5.7: bars(c,t+.4,[1.4,1.7,2,2.3,4.0],9); text(c,'НА МОСКВУ ШЛИ 340 000',960,190,70,'#fff',a=on(t,1.3)); return
    t-=5.7; flat(c,'#33406e','#171d3c')
    for i in range(6):
        dd=cl((t-.3-i*.18)/.3) if i<5 else 0; c.save(); c.translate(330+i*252+150*dd*(i<5),800); c.rotate(-1.4*dd); person(c,0,0,.95,'french' if i<5 else 'jean',None,'shock' if dd else 'ok',blink=dd>=1); c.restore()
    tag(c,'5 ИЗ 6 УЖЕ НЕТ',960,200,96,RED,k=on(t,1)); 
    if t>3.2: weather(c,'snow',t,int(120*cl((t-3.2)/2))); tag(c,'МОРОЗ ТОЛЬКО НАЧАЛСЯ',960,960,58,'#3a7fc4',k=on(t,3.6))
def c8c(c,t,d):
    shot(c,1,1.05,t,d); bg(c,'frost',t*30,800); person(c,1330-t*30,1110,1.7,'moroz',t*3,'angry',True,look=(1,1)); crowd(c,t,[(870,.36),(1060,.62)],dens=.6,cold=1,mood='shock',rag=3,flip=True,seed=51,speed=1,gun=False,x1=960); weather(c,'snow',t,280,4)
def thermo(c,x,y,v,t):
    rr(c,x-60,y-420,120,700,60); fs(c,'#fff',11); h=cl((v+45)/50)*560; rr(c,x-22,y-370,44,590,22); fs(c,'#dfe9f5',6); rr(c,x-18,y+215-h,36,h+10,18); col(c,'#3a8fe0'); c.fill(); circ(c,x,y+250,74); fs(c,'#3a8fe0',11)
    for i in range(6): text(c,str(-i*8),x+90,y-310+i*92+12,38,'#fff',al='l'); 
def c8d(c,t,d):
    bg(c,'frost',0,800); person(c,1500,1090,1.35,'jean',None,'cold',cold=1,rag=3,rot=sin(t*40)*.008); v=-2-9*io((t-.6)/.8)-15*io((t-2.7)/.9); thermo(c,400,560,v,t); weather(c,'snow',t,200,2.5)
    text(c,'%d°C'%round(v),1000,520,230,'#bfe9ff',out=26); tag(c,'9 НОЯБРЯ' if t<2.1 else '14 НОЯБРЯ',1000,650,66,BLU,k=on(t,.05) if t<2.1 else on(t,2.1))
def c8e(c,t,d):
    bg(c,'snow',100,790); fall=t>2.6
    if t<4.7:
        ell(c,980,1030,680,64); fs(c,'#cfeaff',7); s=0 if fall else sin(t*14)*14
        horse(c,960+s,1020,1.35,None if not fall else None,dead=fall); person(c,360,1040,1,'french',None,'shock' if fall else 'cold',look=(1,0),cold=1,rag=2)
        tag(c,'ПОДКОВЫ БЕЗ ШИПОВ',960,210,72,'#3a7fc4',k=on(t,.5))
    else:
        t2=t-4.7; cannon(c,700,960,1.1); cannon(c,1350,1020,1.25,rot=.12)
        for x,y in((700,860),(1350,905)): ell(c,x,y-55,110,20); fs(c,'#fff',5)
        crowd(c,t,[(830,.36)],dens=.5,cold=1,mood='cold',rag=3,flip=True,seed=55,gun=False,speed=.7); tag(c,'ПУШКИ БРОСАЮТ',960,210,76,RED,k=on(t2,.2))
    weather(c,'snow',t,150)
def c8f(c,t,d):
    shot(c,1,1.08,t,d,700,700); bg(c,'frost',80,800); thr=on(t,1.6,.9); x=850+560*thr; y=760-sin(thr*pi)*330+200*thr
    person(c,650,1080,1.4,'jean',None,'cold' if t<4 else 'sad',cold=1,rag=3,blink=blink(t),arms=((-86,-135),(150,-260) if t<2 else (90,-140))); candle(c,x,y,1.15,thr*7.6 if thr<1 else 1.5); weather(c,'snow',t,170,1.5)
    if t>4.5: pop(c,1300,330,on(t,4.6),lambda:(rr(c,-400,-130,800,260,50),fs(c,'#fff',10),candle(c,-260,60,.7),text(c,'× 10  =',-60,30,80,INK,sh=False),bread(c,240,0,1)))
# ---- глава 9 ----
def c9a(c,t,d):
    shot(c,1.06,1,t,d); bg(c,'snow',0,700); river(c,t,770,1100,'#3f78a8','#7fb4d6',16)
    bridge(c,830,'#3a3038',x1=520); bridge(c,830,'#3a3038',x0=1420); smoke(c,480,800,1,t); smoke(c,1460,800,1,t+2); person(c,300,826,.7,'jean',None,'shock',look=(1,0),cold=1,rag=3); crowd(c,0,[(815,.4)],dens=.8,cold=1,rag=3,mood='shock',walk=False,x1=220,gun=False)
    weather(c,'snow',t,110); tag(c,'КОНЕЦ НОЯБРЯ',960,170,66,RED,k=on(t,.1)); tag(c,'РЕКА БЕРЕЗИНА',960,310,90,'#2f6f9f',k=on(t,1.6))
def c9b(c,t,d):
    z=3.1; cx,cy=LL(28.5,54.42); f=lambda p:(W/2+(p[0]-cx)*z,H/2+(p[1]-cy)*z); mapa(c,t,.0,.62,(cx,cy,z),['—'],head=False)
    b=f(LL(28.5,54.2)); circ(c,b[0],b[1],36); fs(c,'#fff',14); text(c,'БЕРЕЗИНА',b[0]+60,b[1]+90,70,'#fff',al='l',out=20,sh=False)
    if t<4.7:
        for i,(p,q) in enumerate((((1840,b[1]-60),(b[0]+190,b[1]-20)),((1000,160),(b[0]+30,b[1]-130)),((170,980),(b[0]-190,b[1]+40)))): arrow(c,p,q,'#2f7d4b',38,io((t-.3-i*.35)/1.2))
        tag(c,'РУССКИЕ',1600,250,60,'#2f7d4b',k=on(t,.8)); 
        if t>3: tag(c,'ЛОВУШКА',420,250,96,RED,k=on(t,3.1))
        return
    t-=4.7; Y1,Y2=b[1]+210,b[1]-190
    pop(c,b[0]+20,Y1,on(t,1.6),lambda:(rr(c,-150,-26,300,52,8),fs(c,'#c9a472',8),text(c,'ОБМАН',0,-50,60,RED,out=14))); pop(c,b[0]-10,Y2,on(t,3.2),lambda:(rr(c,-150,-26,300,52,8),fs(c,'#3fbf6b',8),text(c,'НАСТОЯЩАЯ',0,-50,60,GRN,out=14)))
    if t>2.2: arrow(c,(1650,900),(b[0]+260,Y1),'#2f7d4b',34,on(t,2.3,1))
    person(c,330,1100,1.25,'napoleon',None,'sly',look=(1,0),blink=blink(t),cold=.6)
def c9c(c,t,d):
    shot(c,1,1.07,t,d,960,800); bg(c,'frost',60,640); pr=io((t-2)/7); river(c,t,700,1100,'#2a5a8a','#6fa4cc',20); bridge(c,800,x1=200+1500*pr)
    for i in range(6):
        x=230+i*270; h=sin(t*7+i)*36
        c.save(); c.rectangle(0,0,W,985); c.clip(); person(c,x,1190,.95,'sapper',None,'cold',cold=1,blink=blink(t+i),arms=((-120,-260),(118,-270+h)),legs=False); c.restore()
        limb(c,[(x+112,930+h),(x+112,870+h)],11,'#7c5132'); rr(c,x+82,848+h,62,34,6); fs(c,'#8a93a5',6); ell(c,x,985,120,17); col(c,'#bfe0f5',.9); c.fill()
    weather(c,'snow',t,170,1.5)
    if t<6.8: tag(c,'400 ПОНТОНЁРОВ',960,190,84,BLU,k=on(t,.3))
    elif t<9.3: tag(c,'ПО ГРУДЬ В ЛЕДЯНОЙ ВОДЕ',960,190,68,'#3a7fc4',k=on(t,6.9))
    else: tag(c,'БОЛЬШИНСТВО НЕ ВЫЖИВЕТ',960,190,72,RED,k=on(t,9.3))
def c9d(c,t,d):
    burn=io((t-2.4)/1.4); shot(c,1,1.05,t,d); bg(c,'frost',0,680); river(c,t,760,1100,'#2a5a8a','#6fa4cc',14); bridge(c,850,burn=burn if burn>0 else 0,t=t,x0=330,x1=1590)
    rr(c,-30,740,390,400,40); fs(c,'#e4effb',8); rr(c,1560,740,420,400,40); fs(c,'#e4effb',8)
    if t<2.4: crowd(c,t,[(846,.55)],dens=.95,cold=1,rag=3,mood='shock',seed=61,flip=True,speed=1.3,gun=False,x0=300,x1=1650)
    person(c,max(190,900-t*330),852 if t<2.1 else 900,.75,'jean',t*8 if t<2.2 else None,'shock' if t<4 else 'sad',t<2.2,cold=1,rag=3,look=(1,0) if t>2.2 else (0,0))
    if t>2.4:
        for i in range(12): person(c,1640+(i%6)*60,800+(i//6)*90,.5,'french',None,'shock',cold=1,rag=2,look=(-1,0),arms=((-110,-330+sin(t*8+i)*24),(86,-135)))
    weather(c,'snow',t,130)
    if t>3: tag(c,'29 НОЯБРЯ',960,180,70,RED,k=on(t,3)); 
    if t>6.6: tag(c,'ТЫСЯЧИ НЕ УСПЕЛИ',960,310,70,INK,k=on(t,6.9))
def c9e(c,t,d):
    shot(c,1,1.05,t,d); bg(c,'snow',t*25,780); k=1.1 if t<5.6 else .5; crowd(c,t,ROWS,dens=k,cold=1,mood='cold',rag=3,flip=True,seed=63,gun=False,speed=.6); weather(c,'snow',t,160)
    if t<5.8: tag(c,'50 000',960,260,130,'#3a7fc4',k=on(t,3.9))
    else: tag(c,'28 000',960,260,130,RED,k=on(t,7.6))
# ---- глава 10 ----
def c10a(c,t,d):
    shot(c,1,1.06,t,d); bg(c,'dusk',t*330,800); rr(c,-20,800,W+40,300,0); fs(c,'#c9d3ea',0)
    x=820+sin(t)*20; horse(c,x+520,1010,1,t*14,'#4a3a34'); horse(c,x+470,1040,1.05,t*14+1,'#7a5238')
    c.save(); c.translate(x,1040); c.move_to(-280,-40); c.curve_to(-340,-300,-150,-250,-120,-180); c.line_to(190,-150); c.curve_to(270,-140,260,-60,220,-40); c.close_path(); fs(c,'#a02a2a',9); limb(c,[(-300,-4),(250,-4),(310,-60)],14,'#d9a520'); c.restore()
    c.save(); c.rectangle(0,0,W,890); c.clip(); person(c,x-10,1075,1.0,'napoleon',None,'sly',look=(1,0),legs=False); c.restore(); weather(c,'snow',t,130,4)
    tag(c,'5 ДЕКАБРЯ',960,170,72,RED,k=on(t,.1)); tag(c,'В ПАРИЖ',1580,360,64,INK,k=on(t,3.4))
def c10b(c,t,d):
    bg(c,'frost',400,800); v=-26-11*io((t-1.2)/2.2); thermo(c,400,560,v,t); person(c,1500,1090,1.35,'jean',None,'cold',cold=1,rag=3,rot=sin(t*45)*.012); weather(c,'snow',t,320,4); text(c,'%d°C'%round(v),1000,540,250,'#bfe9ff' if v>-36 else '#fff',out=28); tag(c,'6 ДЕКАБРЯ',1000,680,66,BLU,k=on(t,.1))
def c10c(c,t,d):
    shot(c,1.1,1,t,d); bg(c,'frost',120,700); river(c,t,760,1100,'#9cc4e4','#dff0fb',0); 
    for i in range(12): X=i*170; c.move_to(X,770); c.line_to(X+60,860); c.line_to(X+20,940); col(c,'#fff',.7); c.set_line_width(6); c.stroke()
    bridge(c,850,'#d9e4f2'); crowd(c,t,[(850,.55)],dens=.24,cold=1,rag=3,mood='cold',flip=True,seed=6,speed=.5,gun=False); person(c,1200-t*48,852,.62,'jean',t*3.4,'cold',True,cold=1,rag=3); weather(c,'snow',t,170)
    if t<7.3: tag(c,'СНОВА НЕМАН',960,300,84,'#2f6f9f',k=on(t,2.9))
    else:
        z=on(t,7.4,.25); c.save(); c.translate(960,340); c.scale(1.8-.8*ease(z),1.8-.8*ease(z)); text(c,'10 000',0,70,250,YEL,out=30,a=z); c.restore()
def c10d(c,t,d): grid42(c,t,.6,2.8,True); tag(c,'ЖАН ДОШЁЛ',960,175,84,GRN,k=on(t,3.4))
def c10e(c,t,d): 
    lineup(c,t,[0,0,0,0,0],[2.0,3.1,4.2,4.9,7.9],stamps=[2.1,3.2,4.3,5.6,8.7]); 
    if t<1.8: tag(c,'КТО УБИЙЦА?',960,520,150,RED,k=on(t,.05),rot=-.03)
def c10f(c,t,d):
    shot(c,1,1.1,t,d,960,700); bg(c,'frost',t*15,800); person(c,960,1130,1.6,'moroz',None,'sly' if t<2 else 'angry',blink=blink(t)); weather(c,'snow',t,260,2)
    if t<1.9: tag(c,'НЕ ПОБЕДИЛ',960,900,110,'#5a6fb0',k=on(t,.2),rot=-.04)
    else: tag(c,'ДОБИЛ',960,900,170,RED,k=on(t,2.2),rot=-.05)
def c10g(c,t,d):
    c.rectangle(0,0,W,H); col(c,'#5a3f3a'); c.fill()
    for i in range(12): rr(c,60+i*160,60,120,430,4); fs(c,['#7a4a3a','#4a6a5a','#8a6a3a','#5a4a7a'][i%4],6)
    person(c,620,980,1.35,'minard',None,'ok',look=(1,1),blink=blink(t),arms=((-86,-135),(150,-190+sin(t*6)*14))); rr(c,-20,880,W+40,300,0); fs(c,'#8a5a38',10); c.save(); c.translate(1260,900); c.scale(1,.62); c.rotate(-.05); rr(c,-430,-200,860,440,8); fs(c,'#f4e6c4',9)
    c.translate(-515,-310); c.scale(.52,.52); band(c,A,io((t-3.4)/4),'#d98f3e'); band(c,R,io((t-6)/2.4),'#2c2233'); c.restore()
    tag(c,'ШАРЛЬ МИНАР',1330,300,84,INK,k=on(t,2)); tag(c,'КАРТА 1869 ГОДА',1330,440,56,RED,k=on(t,4))
def c10h(c,t,d):
    mapa(c,t,io(t/2.4),io((t-2.0)/3),(985,540,1.08),['НЕМАН','ВИТЕБСК','СМОЛЕНСК','МОСКВА','БЕРЕЗИНА','ВЯЗЬМА'],head=False)
    if t>1: text(c,'340 000',250,350,62,'#d9651f',out=14,a=on(t,1)); text(c,'100 000',1540,335,56,'#d9651f',out=14,a=on(t,2.2)); text(c,'10 000',210,860,62,INK,sh=False,a=on(t,5))
    if t>5.6: tag(c,'БОЛЬШЕ ВСЕГО ПОТЕРЯЛИ ДО ЗИМЫ',960,970,64,RED,k=on(t,5.7))
def c10i(c,t,d):
    flat(c,'#c4452a','#3a0d1c',rays='#ffd745',t=t)
    if t<.9: tag(c,'ПОДПИШИСЬ',960,520,170,RED,k=on(t,.02)); return
    for i in range(7):
        x=960+(i-3)*250; a=abs(i-3); person(c,x,1080-a*10+ (1-ease((t-.9-a*.08)/.4))*600,1.1-a*.06,'spartan',None,'angry',blink=blink(t+i)); circ(c,x-60,930-a*8+(1-ease((t-.9-a*.08)/.4))*600,95); fs(c,'#d8a53a',9); text(c,'Λ',x-60,972-a*8+(1-ease((t-.9-a*.08)/.4))*600,120,'#8c2431',sh=False)
    z=on(t,2.2,.25)
    if t<4: text(c,'300 СПАРТАНЦЕВ',960,330,150,'#fff',out=26,a=z)
    else: text(c,'300 СПАРТАНЦЕВ',960,250,110,'#fff',out=22); tag(c,'ИХ БЫЛО НЕ 300',960,420,110,RED,k=on(t,5.6),rot=-.03)
def endc(c,t,d):
    flat(c,'#24406a','#101a38',rays='#fff',t=t); weather(c,'snow',t,60,.3); person(c,960,1120,1.15,'jean',None,'happy',blink=blink(t),rag=2,arms=((-86,-135),(130,-310+sin(t*7)*24)))
    text(c,'СМОТРИ ДАЛЬШЕ',960,150,96,'#fff',out=18)
    for x in(110,1130): rr(c,x,290,680,383,18); fs(c,'#1a2a52',9,'#ffd745')
    for x in(450,1470): poly(c,[(x-40,430),(x-40,530),(x+50,480)]); fs(c,'#ffd745',6)

# ---- раскадровка: глава -> [(старт в озвучке, функция, [(время звука, тип)...])] ----
BOARD=[
 [(0,c1a,[(.05,'boom')]),(3.75,c1b,[(0,'wind'),(.7,'boom')]),(6.05,c1c,[(.8,'tick'),(1.3,'tick'),(1.8,'tick'),(2.6,'ding')]),(9.5,c1d,[(.1,'boom'),(0,'wind'),(1.8,'boom')]),(12.9,c1e,[(.2,'pop'),(.6,'pop'),(1,'pop'),(1.4,'pop'),(1.8,'pop'),(2.3,'ding'),(4,'boom')]),(19.2,c1f,[(.1,'boom'),(1.6,'pop'),(1.9,'pop'),(2.2,'pop'),(2.5,'pop'),(2.8,'pop'),(4.2,'whoosh')]),(25.6,c1g,[(.1,'whoosh'),(2.8,'boom')])],
 [(0,c2a,[(.2,'pop'),(1.1,'pop'),(4.1,'pop')]),(9.4,c2b,[(.2,'boom'),(0,'march'),(3.7,'pop')]),(14.9,c2c,[(0,'march'),(1.1,'boom'),(4.4,'pop'),(5.2,'pop'),(5.9,'pop'),(6.6,'pop')]),(22.3,c2d,[(.3,'whoosh'),(1.2,'pop'),(4.8,'boom')]),(30.1,c2e,[(1.5,'tick'),(2.1,'ding'),(3,'tick'),(3.6,'ding'),(5,'tick'),(6,'ding')]),(38.2,c2f,[(.2,'pop'),(2,'boom'),(2.2,'wind')])],
 [(0,susp(1,'ГОЛОД',d_hunger,'#a3422c',2.15),[(0,'whoosh'),(.55,'pop'),(2.15,'boom')]),(3.15,c3b,[(0,'fire')]),(6.75,c3c,[(0,'rain'),(1.9,'pop')]),(11.2,c3d,[(0,'rain'),(.1,'thunder'),(3,'thunder'),(4.6,'boom')]),(18.2,c3e,[(1.4,'pop'),(2.4,'pop'),(3.5,'pop')]),(23.05,c3f,[(.6,'thud'),(1.7,'boom'),(2.6,'pop')]),(29.7,c3g,[(0,'wind'),(1.8,'thud')]),(32.6,c3h,[(0,'whoosh'),(2.3,'boom')])],
 [(0,susp(2,'БОЛЕЗНИ',d_louse,'#5a7a2c',3.7),[(0,'whoosh'),(.55,'pop'),(3.7,'boom')]),(5.5,c4b,[(.1,'pop'),(3,'bubble')]),(10.8,c4c,[(0,'wind')]),(13.4,c4d,[(1.6,'pop'),(2.8,'boom'),(4.4,'pop')]),(19.9,c4e,[(.3,'pop'),(1.8,'tick'),(2.4,'tick'),(3,'tick'),(3.6,'tick'),(4.9,'boom')]),(27.4,c4f,[(3,'ding'),(4.3,'ding'),(6.4,'pop'),(10.2,'ding'),(11.1,'ding')]),(40.3,c4g,[(0,'whoosh'),(2.9,'pop'),(5.4,'boom')]),(48.1,c4h,[(.6,'pop'),(3.2,'thud'),(4,'thud'),(5.2,'thud')]),(54.3,c4i,[(.1,'pop')])],
 [(0,susp(3,'РУССКАЯ АРМИЯ',d_rus,'#2f7d4b',2.15),[(0,'whoosh'),(.55,'pop'),(2.15,'boom')]),(3.6,c5b,[(.1,'pop'),(1.8,'boom')]),(8.15,c5c,[(1.6,'ding')]),(11.3,c5d,[(i*.4,'cannon') for i in range(8)]),(14.6,c5e,[(0,'wind'),(2.8,'boom')]),(21.0,c5f,[(0,'wind'),(3.8,'pop'),(6,'pop')]),(29.0,c5g,[(.1,'ding'),(2.7,'thud'),(5.1,'whoosh')])],
 [(0,c6a,[(.1,'bell'),(1.7,'bell'),(3.4,'bell')]),(6.4,c6b,[(1.1,'pop'),(2.3,'pop'),(3.1,'ding')]),(11.3,c6c,[(0,'wind'),(.5,'thud')]),(14.85,c6d,[(0,'fire'),(.1,'boom')]),(20.0,c6e,[(0,'fire'),(2.2,'boom')]),(24.7,susp(4,'НАПОЛЕОН',d_nap,'#4a4a8a',2.3),[(0,'whoosh'),(.55,'pop'),(2.3,'boom')]),(27.95,c6f,[(2.6,'pop')]),(33.3,c6g,[(i*.42,'tick') for i in range(15)]+[(6.3,'boom'),(10.6,'thud')]),(45.3,c6h,[(.1,'pop')])],
 [(0,c7a,[(.1,'pop'),(5.6,'thud'),(7,'ding')]),(11.0,c7b,[(1.2,'whoosh'),(6.2,'pop'),(7,'boom'),(8.4,'cannon'),(9.2,'cannon'),(10,'cannon'),(12.4,'whoosh'),(14.6,'boom')]),(29.1,c7c,[(0,'wind'),(.5,'thud'),(1.3,'thud'),(2.2,'thud')]),(32.7,c7d,[(0,'wind'),(.6,'pop')]),(41.85,c7e,[(0,'gallop'),(.4,'pop'),(1.6,'pop'),(4.8,'boom')])],
 [(0,susp(5,'МОРОЗ',d_moroz,'#3a7fc4',5.05),[(0,'wind'),(.55,'pop'),(5.05,'boom')]),(6.6,c8b,[(1,'pop'),(1.3,'pop'),(1.6,'pop'),(1.9,'pop'),(3.6,'boom'),(6.7,'boom')]),(18.2,c8c,[(0,'wind'),(.4,'thud'),(1.4,'thud'),(2.4,'thud')]),(21.6,c8d,[(0,'wind'),(1.2,'thud'),(3.4,'boom')]),(26.35,c8e,[(.5,'pop'),(2.6,'thud'),(4.9,'boom')]),(33.8,c8f,[(0,'wind'),(1.7,'whoosh'),(2.6,'ding'),(4.6,'pop')])],
 [(0,c9a,[(0,'wind'),(1.6,'boom')]),(6.2,c9b,[(.3,'whoosh'),(.7,'whoosh'),(1,'whoosh'),(3.1,'boom'),(6.3,'pop'),(7.9,'ding')]),(16.9,c9c,[(0,'water'),(.3,'pop')]+[(i*.9+.5,'hammer') for i in range(12)]),(28.9,c9d,[(0,'water'),(2.5,'fire'),(3,'boom'),(6.9,'thud')]),(37.6,c9e,[(0,'wind'),(3.9,'pop'),(7.6,'boom')])],
 [(0,c10a,[(0,'gallop'),(.1,'pop'),(3.4,'pop')]),(5.1,c10b,[(0,'wind'),(3.4,'boom')]),(9.8,c10c,[(0,'wind'),(2.9,'pop'),(7.4,'boom')]),(20.7,c10d,[(.6,'tick'),(1.2,'tick'),(1.8,'tick'),(3.4,'ding')]),(26.1,c10e,[(.05,'boom'),(2.1,'boom'),(3.2,'boom'),(4.3,'boom'),(5.6,'boom'),(8.7,'boom')]),(36.3,c10f,[(0,'wind'),(.2,'thud'),(2.2,'boom')]),(40.5,c10g,[(2,'pop'),(4,'pop')]),(49.3,c10h,[(0,'whoosh'),(2,'whoosh'),(5.7,'boom')]),(59.1,c10i,[(0,'ding'),(.9,'whoosh'),(2.2,'boom'),(5.6,'boom')])],
]
# счётчик: (глава, время, тысячи)
COUNT=[(1,27.0,422),(2,23.2,422),(2,24.6,340),(3,3,340),(3,17,325),(3,32.6,325),(3,36.5,240),(4,6,235),(4,42.7,230),(4,46.8,175),(5,0,145),(5,15,140),(5,20,108),(5,34,105),(6,0,100),(7,20,97),(7,33,90),(7,45,87),(7,47.6,55),(8,19,55),(8,25.5,37),(8,40,24),(9,38,20),(9,41.3,20),(9,42.2,50),(9,44,50),(9,46,28),(10,.4,28),(10,4,21),(10,8.5,12),(10,14,10)]
DATES=[(1,27,'1812'),(2,9.4,'ИЮНЬ 1812'),(4,5.5,'ИЮЛЬ 1812'),(4,19.9,None),(4,40.3,'ИЮЛЬ 1812'),(5,3.6,'СЕНТЯБРЬ 1812'),(6,33.3,'ОКТЯБРЬ 1812'),(8,0,'НОЯБРЬ 1812'),(10,0,'ДЕКАБРЬ 1812'),(10,26.1,None)]

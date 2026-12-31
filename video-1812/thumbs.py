"""Три превью 1280x720 -> out/preview_*.png"""
from scenes import *
from render import here
def save(n,f):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,1280,720); c=cairo.Context(s); c.scale(2/3,2/3); f(c); s.write_to_png(f'{here}/out/preview_{n}.png')
def a(c):
    bg(c,'frost',0,830); person(c,1470,1200,1.95,'moroz',None,'shock',arms=((-170,-330),(170,-330))); weather(c,'snow',3,120)
    text(c,'ЭТО',90,330,230,'#fff',al='l',out=40); text(c,'НЕ ОН',90,610,300,YEL,al='l',out=46); person(c,330,1290,1.15,'jean',None,'shock',look=(1,-1),cold=1,rag=3); arrow(c,(620,860),(1010,700),RED,56)
def b(c):
    c.save(); c.rectangle(0,0,960,H); c.clip(); bg(c,'june',0,700); crowd(c,3,[(690,.3),(760,.42),(860,.6),(1080,.95)],dens=1.3,seed=1); c.restore()
    c.save(); c.rectangle(960,0,960,H); c.clip(); bg(c,'frost',400,700); person(c,1450,1110,1.25,'jean',None,'cold',cold=1,rag=3); weather(c,'snow',2,140); c.restore()
    c.rectangle(950,0,20,H); col(c,'#fff'); c.fill(); text(c,'422 000',480,290,215,'#fff',out=36); text(c,'10 000',1440,290,215,YEL,out=36)
def d(c):
    flat(c,'#d13a2c','#3a0d1c',rays='#ffd0a0'); person(c,1390,1330,2.1,'napoleon',None,'shock',look=(-1,0)); text(c,'КТО',90,400,310,'#fff',al='l',out=44); text(c,'УБИЛ?',90,740,310,YEL,al='l',out=46)
save('1_eto_ne_on',a); save('2_422000_10000',b); save('3_kto_ubil',d)
from PIL import Image
S_=Image.new('RGB',(1920,360)); [S_.paste(Image.open(f'{here}/out/preview_{n}.png').convert('RGB').resize((640,360)),(i*640,0)) for i,n in enumerate(('1_eto_ne_on','2_422000_10000','3_kto_ubil'))]; S_.save(sys.argv[1]) if (sys:=__import__('sys')).argv[1:] else None

"""Контрольные листы: 2 кадра на сцену (середина и конец)."""
import sys; from render import *; from PIL import Image
def one(a):
    t,=a; s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); frame(cairo.Context(s),t); return Image.frombuffer('RGB',(W,H),bytes(s.get_data()),'raw','BGRX').resize((640,360))
if __name__=='__main__':
    out=sys.argv[1]; ts=[]
    for s,e,*_ in TL: ts+=[(s+(e-s)*.5,),(e-.25,)]
    with Pool(4) as p: im=p.map(one,ts,chunksize=2)
    for k in range(0,len(im),12):
        S_=Image.new('RGB',(1920,1440))
        for i,x in enumerate(im[k:k+12]): S_.paste(x,(i%3*640,i//3*360))
        S_.save(f'{out}/sh{k//12:02d}.jpg',quality=85)
    print(len(TL),'сцен',TOTAL,'с')

"""Субтитры: subs.txt -> out/subs_ru.srt (длинные фразы делятся на куски до 80 знаков)."""
import textwrap
from render import START,DUR,here
def ts(t): m=int(round(t*1000)); return '%02d:%02d:%02d,%03d'%(m//3600000,m//60000%60,m//1000%60,m%1000)
L=[];ch=0
for l in open(here+'/subs.txt'):
    l=l.strip()
    if l[0]=='#': ch=int(l[1:]); continue
    a,s=l.split(' ',1); L.append((START[ch-1]+float(a),s,START[ch-1]+DUR[ch-1]))
O=[]
for i,(a,s,ce) in enumerate(L):
    b=min(ce,L[i+1][0] if i+1<len(L) else ce); n=-(-len(s)//80); P=textwrap.wrap(s,max(42,len(s)//n+8)); q=a
    for p in P: e=q+(b-a)*len(p)/sum(map(len,P)); O.append((q,e-.04,'\n'.join(textwrap.wrap(p,42)))); q=e
open(here+'/out/subs_ru.srt','w').write('\n'.join(f'{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n' for i,(a,b,t) in enumerate(O)))
print(len(O),'титров, макс. строк',max(t.count('\n')+1 for *_,t in O),'мин. длит. %.2f'%min(b-a for a,b,_ in O),[ts(x)[3:8] for x in START])

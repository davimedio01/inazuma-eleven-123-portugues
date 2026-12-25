import sys,collections
import csv
sys.argv=['x']
from base import *; from dec import *
# reabre os campos crus da v3.2 por categoria usando o proprio extrai.py
import types
src=open('work/shared/levantamento/extrai.py',encoding='utf8').read()
def roda(key):
    S=collections.defaultdict(list)
    s=src.replace("key=sys.argv[1]",f"key={key!r}").replace("open(L+f'textos_{key}.csv','w',encoding='utf-8-sig',newline='')","__import__('io').StringIO()")
    s=s.replace("def put(cat,arq,i,a,b,c):","def put(cat,arq,i,a,b,c):\n    if b is not None: CAP[cat].append((a,b,arq,i))\n    return\ndef put_(cat,arq,i,a,b,c):")
    g={'CAP':S,'__name__':'x'}; exec(s,g); return S
if __name__=='__main__':
    for key in ('ie1','ie2_fire','ie3','ie3_ogre'):
        S=roda(key)
        for cat,v in S.items():
            t=[raw(b) for a,b,_,_ in v if a!=b]
            asc=sum(sum(' '<=c<='~' for c in x) for x in t); fw=sum(sum('！'<=c<='～' for c in x) for x in t); kj=sum(sum(c>'\u4dff' and c<'\ua000' for c in x) for x in t)
            m=max(v,key=lambda q:len(q[1])); mj=max(len(a) for a,_,_,_ in v)
            print(key,'|',cat,'|',len(v),'dif',len(t),'asc',asc,'larga',fw,'kanji',kj,'maxB es',len(m[1]),'jp',mj,'|',raw(m[1])[:50].replace('\n','/'))

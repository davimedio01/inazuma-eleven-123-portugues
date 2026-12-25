"""vídeos sem legenda trocados pela v3.2 (placas e letreiros desenhados): extrai JP/ES e compara"""
import os,sys,subprocess
from base import *
V='work/shared/levantamento/video/'; os.makedirs(V+'pl',exist_ok=True)
j,e=Fa(JP),Fa(ES); pt={f for f in os.listdir(V+'pt')}
def loc(p): return p.replace('/data_iz','').replace('/movie/','-').replace('/','_')
r=[]
for p in sorted(e.index):
    if not p.endswith('.moflex'): continue
    if p in j.index and j.index[p][1]==e.index[p][1] and j.read(p)==e.read(p): continue
    r.append(p)
print(len(r),'diferentes do japonês; pt',len(pt),sorted(pt)[:3])
for p in r:
    n=p.split('/')[-1]
    if any(f.endswith('-'+n) and p.split('/')[0].replace('inazuma','ie')[:3] in f for f in pt): continue
    print(p,j.index[p][1] if p in j.index else None,e.index[p][1])
    for k,fa in (('jp',j),('es',e)):
        if p in fa.index: open(V+f'pl/{k}_{loc(p)}','wb').write(fa.read(p))

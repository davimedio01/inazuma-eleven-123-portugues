"""toda textura que a tradução espanhola mudou e que na montagem continua igual à espanhola -> aud_img.pkl"""
import pickle,collections,time
from concurrent.futures import ProcessPoolExecutor
L='work/shared/levantamento/'
from base import *; from ctx import decode
from ie123kit.nucleo.compresion import sszl; from ie123kit.nucleo.contenedores import arcv
from ie123kit.nucleo.graficos.ctpk import metadata
R='work/shared/teste_pt/romfs/archive.fa'
def tex(b):
    r=sszl.unwrap(b) if b[:4]==b'SSZL' else b; o={}
    if r[:4]==b'CTPK': o[metadata(r)[0]]=bytes(r); return o
    if r[:4]!=b'ARCV' and r[:4]!=b'VCRA':
        try: arcv.entries(r)
        except Exception: return o
    for k,(off,t,_) in enumerate(arcv.entries(r)):
        x=bytes(r[off:off+t])
        if x[:4]==b'CTPK': o.setdefault(metadata(x)[0],x)
    return o
_f={}
def um(ps):
    import base
    if not _f: _f.update(j=Fa(JP),e=Fa(ES),p=Fa(R))
    s=[]
    for p in ps:
        bp=_f['p'].read(p); be=_f['e'].read(p); bj=_f['j'].read(p) if p in _f['j'].index else None
        if bj==be: continue
        try: P,E,J=tex(bp),tex(be),tex(bj) if bj else {}
        except Exception as x: s.append((p,'ERRO',repr(x)[:80],None)); continue
        for n,x in E.items():
            if J.get(n)!=x and P.get(n)==x: s.append((p,n,x,J.get(n)))
    return s
if __name__=='__main__':
    t=time.time(); e=Fa(ES); ps=[p for p in e.index if p.endswith(('.arc','.lzs','.ctpk'))]; L_=[ps[i::96] for i in range(96)]
    with ProcessPoolExecutor(10) as x: r=[y for z in x.map(um,L_) for y in z]
    pickle.dump(r,open(L+'aud_img.pkl','wb')); print(len(ps),'arquivos;',len(r),'texturas iguais ao espanhol e diferentes do japonês',round(time.time()-t),'s')
    print('erros',[y[:3] for y in r if y[1]=='ERRO'][:5]); c=collections.Counter(y[0].rsplit('/',1)[0] for y in r); print(*c.most_common(40),sep='\n'); print(len({y[2] for y in r}),'imagens distintas')

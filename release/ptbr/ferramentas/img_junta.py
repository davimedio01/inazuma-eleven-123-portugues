"""junta as imagens refeitas nos .arc e guarda em img/<gerador>.pkl {arquivo: bytes}. uso: img_junta.py golpes times ..."""
import sys,importlib,pickle,os,collections,time
from base import *; from ctx import encode,decode
from ie123kit.nucleo.compresion import sszl; from ie123kit.nucleo.contenedores import arcv
from ie123kit.nucleo.graficos.ctpk import metadata
from concurrent.futures import ProcessPoolExecutor
D='work/shared/levantamento/img/'
def um(a):
    p,orig,jp,T=a; nu=orig[:4]!=b'SSZL'; raw=orig if nu else sszl.unwrap(orig); r=bytearray(raw); feito=set()
    if raw[:4]==b'CTPK':   # .lzs: uma textura só, sem ARCV
        from PIL import Image
        (n,t),=T.items(); r=encode(raw,Image.frombytes('RGBA',*t)); assert len(r)==len(raw) and metadata(r)==metadata(raw) and metadata(raw)[0]==n
        f=r if nu else sszl.reenvolver_como(orig,r,'keep'); return p,f,len(f)/len(orig),len(f)/jp if jp else 0,len(orig)/jp if jp else 0
    for off,tam,_ in arcv.entries(raw):
        b=bytes(raw[off:off+tam])
        if b[:4]!=b'CTPK': continue
        n=metadata(b)[0]
        if n in T:
            from PIL import Image
            q=encode(b,Image.frombytes('RGBA',*T[n])); assert len(q)==tam and metadata(q)==metadata(b),(p,n); r[off:off+tam]=q; feito.add(n)
    assert feito==set(T),(p,set(T)-feito); r=bytes(r); assert arcv.entries(r)==arcv.entries(raw)
    f=r if nu else sszl.reenvolver_como(orig,r,'keep'); return p,f,len(f)/len(orig),len(f)/jp if jp else 0,len(orig)/jp if jp else 0
def junta(nomes):
    os.makedirs(D,exist_ok=True); fa,jp=Fa(ES),Fa(JP)
    for g in nomes:
        t=time.time(); o=importlib.import_module('img_'+g).gera(fa,jp); A=collections.defaultdict(dict)
        for (p,n),(b,im) in o.items():
            assert im.size==metadata(b)[1:3],(p,n,im.size); A[p][n]=(im.size,im.convert('RGBA').tobytes())
        J=[(p,fa.read(p),jp.index[p][1] if p in jp.index else 0,T) for p,T in A.items()]
        with ProcessPoolExecutor(8) as x: R=list(x.map(um,J,chunksize=16))
        pickle.dump({p:f for p,f,*_ in R},open(D+g+'.pkl','wb'))
        m=sorted(R,key=lambda r:-(r[1].__len__()/max(1,max(r[1].__len__()/r[2],r[1].__len__()/(r[3] or 1e9)))))[:3]
        print(g,len(o),'texturas',len(R),'arquivos',round(time.time()-t),'s; maior que ES',sum(r[2]>1.02 for r in R),'máx/ES',max(r[2] for r in R),'máx/JP',max(r[3] for r in R),'v3.2 máx/JP',max(r[4] for r in R),[(r[0].split('/')[-1],round(r[2],2),round(r[3],2),round(r[4],2)) for r in m],flush=True)
if __name__=='__main__': junta(sys.argv[1:])

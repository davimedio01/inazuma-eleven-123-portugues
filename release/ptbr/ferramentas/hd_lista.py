"""lista as texturas distintas do jogo montado -> hd_lista.pkl {(hash,fmt,w,h):(caminho,nome,offset)}"""
import struct,pickle,collections,sys,time; import cityhash; from base import *
from ie123kit.nucleo.compresion import sszl; from multiprocessing import Pool
OUT='work/shared/teste_pt/romfs/archive.fa'; _f=None
def um(p):
    global _f
    if _f is None: _f=Fa(OUT)
    r=[]
    try:
        d=_f.read(p); d=sszl.unwrap(d) if d[:4]==b'SSZL' else d; d=bytes(d); i=d.find(b'CTPK')
        while i>=0:
            n=struct.unpack_from('<H',d,i+6)[0]; do,ds=struct.unpack_from('<II',d,i+8)
            if n==1:
                po,sz,_,fm,w,h,mp,_=struct.unpack_from('<IIIIHHBB',d,i+0x20)
                if fm<14 and 8<=w<=1024 and 8<=h<=1024 and i+do+sz<=len(d): no=d[i+po:d.index(0,i+po)].decode('cp932','replace'); r.append(((cityhash.CityHash64(d[i+do:i+do+sz]),fm,w,h),(p,no,i,mp)))
            i=d.find(b'CTPK',i+4)
    except Exception as e: r.append((None,(p,str(e))))
    return r
if __name__=='__main__':
    t=time.time(); f=Fa(OUT); P=[p for p in f.index if p.endswith(('.arc','.lzs','.ctpk'))]; print(len(P)); o={}; er=[]
    with Pool(6) as pool:
        for r in pool.imap_unordered(um,P,32):
            for k,v in r:
                if k is None: er.append(v)
                else: o.setdefault(k,v)
    pickle.dump(o,open('work/shared/levantamento/hd_lista.pkl','wb')); print(len(o),'texturas; erros',len(er),er[:3],round(time.time()-t))
    c=collections.Counter(); a=collections.Counter()
    for (h,fm,w,hh),v in o.items(): q=v[0].split('/'); k=q[2] if len(q)>3 else q[0]; k=k if len(q)<5 else k+'/'+q[3]; c[k]+=1; a[k]+=w*hh
    for k,v in a.most_common(45): print(f'{k:45} {c[k]:6} {v/1e6:8.1f} Mpx')

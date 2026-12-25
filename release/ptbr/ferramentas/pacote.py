"""PackNum tipo 0: leitura e gravação, comprimindo em paralelo com cache; atualiza o tamanho máximo em 0x1C"""
import struct,os,pickle,hashlib
from concurrent.futures import ProcessPoolExecutor
from ie123kit.nucleo.compresion import lz10
from ie123kit.nucleo.eventos.packnum import parse_index,rebuild
CACHE='work/shared/levantamento/cache_lz/'
def le(h,d):
    assert struct.unpack_from('<H',h,0x12)[0]==0,'só o tipo 0 tem deslocamento e tamanho'
    o={}
    for i,p,s in parse_index(h):
        if i!=0xffffffff: assert i not in o,i; b=bytes(d[p:p+s]); o[i]=lz10.decompress(b) if b[:1]==b'\x10' and not _plano(b) else b
    return o
def _plano(b):
    """tabela plana (evet) que por acaso começa com 0x10"""
    p=0
    while p+4<=len(b):
        s=b[p+3]
        if s<8 or s%4: return False
        p+=s
    return p==len(b)
def _c(b):
    f=CACHE+hashlib.sha1(b).hexdigest()
    if os.path.exists(f): return open(f,'rb').read()
    c=lz10.compress(b); assert lz10.decompress(c)==b
    t=f+'.%d'%os.getpid(); open(t,'wb').write(c)
    try: os.replace(t,f)
    except PermissionError: os.remove(t)   # outro processo gravou o mesmo bloco
    return c
def grava(h,d,rep):
    os.makedirs(CACHE,exist_ok=True); X={i:(p,s) for i,p,s in parse_index(h) if i!=0xffffffff}
    comp=[i for i in rep if d[X[i][0]:X[i][0]+1]==b'\x10' and not _plano(bytes(d[X[i][0]:X[i][0]+X[i][1]]))]; r=dict(rep)
    if len(comp)>40:
        u=list({rep[i] for i in comp})   # cada bloco uma vez só: dois processos no mesmo arquivo dão erro no Windows
        with ProcessPoolExecutor(14) as x: m=dict(zip(u,x.map(_c,u,chunksize=8)))
        r.update((i,m[rep[i]]) for i in comp)
    else: r.update((i,_c(rep[i])) for i in comp)
    nh,nd,_=rebuild(h,d,r,comprimir=False,align='auto',keep_header_size=False); nh=bytearray(nh); assert set(h[len(nh):])<={0xff}; nh+=h[len(nh):]
    Y=[s for i,_,s in parse_index(nh) if i!=0xffffffff]
    v=struct.unpack_from('<I',h,0x1c)[0]; struct.pack_into('<I',nh,0x1c,max(v,(max(Y)+15)&~15)); assert len(nh)==len(h)
    B=le(bytes(nh),nd); A=le(h,d)
    assert all(B[i]==rep.get(i,A[i]) for i in A); return bytes(nh),nd

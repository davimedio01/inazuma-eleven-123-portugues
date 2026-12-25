"""literais de um CRO por referência: [(alvo ES, espaço, jp, es)]"""
import struct
from dec import *
from ie123kit.nucleo.ejecutable.cro import Cro
def pega(f):
    return (open(f'work/shared/base_3ds_update/romfs/cro/{f}.cro','rb').read(),open(f'work/shared/release_v32/es/cro/{f}.cro','rb').read())
def refs(b):
    """{referente: alvo}: relocações e ADR"""
    c=Cro(b); r={('r',x.target):x.value for x in c.relocations}; s=c.segments[0]
    for pc in range(s.offset,s.offset+s.size-3,4):
        w=c._u32(pc)
        if (w&0x0FEF0000)==0x028F0000: r['a',pc]=pc+8+c._rotimm(w)
        elif (w&0x0FEF0000)==0x024F0000: r['a',pc]=pc+8-c._rotimm(w)
    return r
z=lambda b,o:bytes(b[o:b.index(b'\0',o)]) if 0<=o<len(b) and b'\0' in b[o:o+600] else b''
def lista(f):
    A,B=pega(f); ra,rb=refs(A),refs(B); par={}
    for k,v in rb.items():
        if 0<v<len(B): par.setdefault(v,set()).add(ra.get(k))
    ini=sorted(par); out=[]
    import bisect
    for v in ini:
        s=z(B,v); js=[x for x in par[v] if x is not None]; j=z(A,js[0]) if js else b''
        if not s and not j: continue
        try: tj=j.decode('cp932'); ts=s.decode('cp932','replace')
        except Exception: continue
        if j==s and not is_jp(tj): continue
        if not is_jp(tj): continue
        p=bisect.bisect_right(ini,v); f_=ini[p] if p<len(ini) else len(B)
        fim=v+len(s)
        while fim<f_ and B[fim]==0 : fim+=1
        jf=js[0]+len(j)
        out.append((v,fim-v-1,f_-v-1,js,tj,es(s) if s!=j else None,len(s),len(j),s))
    return out
if __name__=='__main__':
    import sys
    L_=lista(sys.argv[1]); print(len(L_))
    for v,c,c2,js,j,e,n,m,s in L_: print(hex(v)[2:],c,c2 if c2<c+300 else '-',n,'' if v in js else 'MOV',j.replace('\n','/')[:44],'|',(e or '=').replace('\n','/'),'|','L' if s[:1]>b'\x80' else 'a')

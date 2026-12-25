import json,sys,collections
from base import *; from dec import *; from dlg_prep import norm
from pt_cod import *
from ie123kit.nucleo.eventos.packnum import parse_index,lz10_decompress,rebuild
from ie123kit.ie3.comun.ssd import parse_ssd
from ie123kit.ie3.comun.referencias import sustituir_tabla
class Tb:
    def decode(s,b,**k): return ''
DLG=json.load(open(L+'leg/dlg/dlg.json',encoding='utf8'))
EXC=json.load(open(L+'leg/dlg/exc.json',encoding='utf8'))
DLG.update(json.load(open(L+'leg/dlg/extra.json',encoding='utf8')))
def bloco(d,o,s):
    b=bytes(d[o:o+s]); return bytes(lz10_decompress(b)) if b[:1]==b'\x10' else b
def ie1(fa,obj,lug,log):
    out={}
    for f in('eve','mch'):
        p=f'inazuma1/data_iz/script/{f}.pkb'; d=fa.read(p); h=fa.read(p[:-1]+'h'); rep={}
        ids=collections.Counter(i for i,_,_ in parse_index(h))
        for i,o,s in parse_index(h):
            if i==0xffffffff: continue
            b=bloco(d,o,s)
            try: R=parse_ssd(b,Tb(),strict=False)[1]
            except Exception: continue
            ch={}
            for k,t in enumerate(R):
                if not t.raw: continue
                n=None
                if t.opcode==0x301d and (t.argument==1 or not KANA.search(raw(t.raw))):
                    q=norm(es(t.raw))
                    if not q: continue
                    if q not in DLG: log['fala sem tradução'].append((f,i,t.instruction,q)); continue
                    n=enc(largo(quebra(EXC.get(f'ie1|{i}|{q}',DLG[q]),34,238)))
                elif t.opcode==0x402f and t.argument==3: n=obj(t.raw)
                elif t.opcode==0x4037 and t.argument==3: n=lug(t.raw)
                if n is None: continue
                if len(n)>247: log['fala longa'].append((f,i,len(n),q)); continue
                log['ok '+hex(t.opcode)].append(1)
                if n!=t.raw: ch[k]=n
            if ch:
                assert ids[i]==1,i
                nb=sustituir_tabla(b,ch)
                assert parse_ssd(nb,Tb())[0]['code_len']==parse_ssd(b,Tb(),strict=False)[0]['code_len']
                rep[i]=nb
        nh,nd,_=rebuild(h,d,rep,align='auto'); out[p]=nd; out[p[:-1]+'h']=nh; print(p,len(d),'->',len(nd),'eventos',len(rep))
    return out
if __name__=='__main__':
    log=collections.defaultdict(list)
    o=ie1(Fa(ES),lambda b:None,lambda b:None,log)
    u={}
    for f,i,n,q in log['fala sem tradução']: u.setdefault(q,(f,i,n))
    open(L+'extra.lst','w',encoding='utf8').write('\n'.join(u))
    for k,q in enumerate(u): print(k,u[q][:2],q)

"""confere, nos arquivos montados, todos os nomes de jogador dos três jogos: nada em japonês nem em espanhol, e o nome completo na ficha"""
import re,struct,collections,pickle,sys,json,os
from base import *; from dec import *
R='work/shared/teste_pt/romfs/archive.fa'; COD=L+'lg_cod.pkl'
cod=pickle.load(open(COD,'rb'))   # gravado por monta.py
inv={ch:(g[1] if isinstance(g,tuple) else g) for g,ch in cod.items()}
import unicodedata
def le(b):
    s=b.decode('cp932','replace'); s=''.join(inv.get(c,c) for c in s); return unicodedata.normalize('NFKC',s)
def tex(b): return b.split(b'\0')[0]
p,e,j=Fa(R),Fa(ES),Fa(JP)
JAP=re.compile('[\u3041-\u30ff\u4e00-\u9fff]')
N=json.load(open(L+'leg/nomes.json',encoding='utf8')); ok={(n['jp'],n['ap_jp']):n for n in N}
for f in sorted(x for x in p.index if x.endswith('/unitbase.dat')):
    T=104 if 'inazuma3' in f else 96; a,b,c=j.read(f),p.read(f),e.read(f); r=collections.defaultdict(list); n=0
    for i in range(1,len(a)//T):
        o=i*T; A,B,C=a[o:o+T],b[o:o+T],c[o:o+T]
        if T==96: cj,nj,cp,np_,ce,ne=tex(A[:16]),tex(A[16:32]),None,tex(B[16:31]),tex(C[:16]),tex(C[16:31])
        else: cj,nj,cp,np_,ce,ne=tex(A[:28]),tex(A[28:44]),tex(B[:28]),tex(B[28:42]),tex(C[:28]),tex(C[28:42])
        J,NJ=raw(cj),raw(nj)
        if not NJ or 'ダミー' in J+NJ or J in('未定','システム予約'): r['sem uso'].append(i); continue
        n+=1; ap=le(np_).strip()
        campos=[le(x).strip() for x in (B[36:64] if B[32:35]==b'\x81\x40\0' else B[32:64]).split(b'\0')] if 'inazuma1' in f else [le(tex(B[32:59])).strip()] if T==96 else [le(cp).strip()]
        full=(campos[1] if len(campos)>1 and campos[1] and B[32:35]==b'\x81\x40\0' else campos[0]); q=ok.get((J,NJ)); topo=le(tex(B[:16])).strip() if T==96 else ''
        if JAP.search(ap+full+topo): r['japonês'].append((i,J,ap,full,topo))
        if not ap: r['sem apelido'].append((i,J,NJ))
        if B[:44]==C[:44] and ap!='???': r['igual ao espanhol'].append((i,J,ap,full))
        if q and '　' in J and full.replace(' ','')not in(q['rom'].replace(' ',''),(q.get('rom_pt') or '').replace(' ','')): r['ficha sem o nome completo'].append((i,q['rom'],full,ap,topo))
        if q and ap!=q['ap']: r['apelido encurtado'].append((q['ap'],ap))
        if not q and ap!='???': r['fora da lista de nomes'].append((i,J,NJ,ap,full))
    print('##',f,'jogadores',n); 
    for k,v in r.items():
        if k!='sem uso': print('  ',k,len(v),v[:300] if k!='apelido encurtado' else '')
    u=f.replace('unitbase','usearch')
    if u in p.index:
        S=44 if T==104 else 48; x=p.read(u); m=0; ruim=[]
        for i in range(len(x)//S):
            y=x[i*S:i*S+S]; t=le(tex(y[16:32])).strip(); z_=le(tex(y[:16])).strip()
            if JAP.search(t+(z_ if T==104 else '')) and t not in('ダミー','未定') and z_ not in('ダミー','未定'): ruim.append((i,z_,t))
            m+=1
        print('   lista/busca',m,'em japonês',len(ruim),ruim[:60])

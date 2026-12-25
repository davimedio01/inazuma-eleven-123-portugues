"""grupos de letras num só código (como a v3.2), nas três fontes, para textos com limite de bytes"""
import struct,functools,pares
from lugar_pt import *
from pt_cod import largo,estreito,enc
def estreita(m,c,n,mais=False):
    """m e w dois pontos mais estreitos, para caberem num par"""
    if c not in 'mw': return m
    if n!='FONT8':
        t=(2,6)+(9,)*mais if c=='m' else (2,7); return [[v for i,v in enumerate(l) if i not in t] for l in m]
    r=[[0]*5 for _ in m]
    for y in range(3,9): r[y]=[15,0,15,0,15]
    if c=='m': r[3]=[13,13,9,13,5]
    else: r[3]=[11,0,11,0,11]; r[8]=[4,15,4,15,4]
    return r
def medida(n,m,w):
    """grade do grupo e (folga à esquerda, largura, avanço), pela mesma regra das letras soltas da v3.2: o jogo desenha cada letra no meio da célula"""
    if n=='FONT12': return m,(-((15-w)//2),w,w)
    if n=='FONT8':
        if w<=9: m=[[0]+l[:-1] for l in m]; w+=2   # nas letras soltas há 1 coluna vazia de cada lado
        return m,(1-((11-w)//2),w,w)
    return m,(0,w,min(w+1,255))
class Ligas:
    LIM={'FONT12':15,'FONT8':11,'FONT12T':15}
    def __init__(s,fontes,ocupados=()):
        """fontes: {nome: bytearray}"""
        s.F={n:FontePT(b) for n,b in fontes.items()}; s.P={n:Placa(s.F['FONT12' if n=='FONT12T' else n]) for n in s.F}
        T=todos(); usa=set(ocupados)
        for k in T:
            for c,v in T[k].items():
                for a,b,_,_ in v: usa.update(raw(a)); usa.update(raw(b))
        s.livres=[chr(c) for c in range(0x4e00,0x9fa1) if all(c in f.cmap for f in s.F.values()) and chr(c) not in usa and sj(chr(c)) and chr(c).encode('cp932')[0]>=0x99]
        s.cod={}
    @functools.lru_cache(None)
    def ok(s,g):
        if len(g)==1: return True
        if g!=g.strip(): return False
        return all(len(s.P[n].tinta(g)[0])<=s.LIM[n] for n in s.F)
    def grupo(s,g):
        if g==' ': return '　'
        if len(g)==1: return largo(g)
        if g in s.cod: return s.cod[g]
        ch=s.livres.pop(0); s.cod[g]=ch
        for n,F in s.F.items():
            m=s.P[n].tinta(g); w=len(m[0]); W,H=F.t['cell_w'],F.t['cell_h']; m=m[:H]
            m=[l+[0]*(W-w) for l in m]+[[0]*W for _ in range(H-len(m))]; gi=F.cmap[ord(ch)]
            m,med=medida(n,m,w); F.escrever(gi,m); struct.pack_into('<bBB',F.data,F.cwdh(gi),*med)
        return s.cod[g]
    def junta(s,t,k):
        """texto sem quebras nem %s -> str com até k células, ou None"""
        n=len(t); INF=(9999,9999); d={(0,0):(0,None)}
        for i in range(n):
            for c in range(k):
                if (i,c) not in d: continue
                v=d[i,c][0]
                for m in (1,2,3,4,5):
                    g=t[i:i+m]
                    if len(g)<m or (m>1 and not s.ok(g)): continue
                    w=v+(0 if m==1 or g in s.cod else 1)
                    if (i+m,c+1) not in d or d[i+m,c+1][0]>w: d[i+m,c+1]=(w,(i,c))
        q=[(d[n,c][0],c) for c in range(k+1) if (n,c) in d]
        if not q: return None
        c=min(q)[1]; o=[]; i=n
        while i: a,b=d[i,c][1]; o.append(t[a:i]); i,c=a,b
        return ''.join(s.grupo(g) for g in reversed(o))
    def completo(s,t,k):
        """nome completo em até k códigos, com o espaço num código próprio quando couber (senão, dentro de um grupo)"""
        a,_,b=t.partition(' ')
        if b:
            for i in sorted(range(1,k-1),key=lambda i:abs(i/(k-1)-len(a)/(len(a)+len(b)))):
                if s.minimo(a)<=i and s.minimo(b)<=k-1-i: return s.junta(a,i)+'　'+s.junta(b,k-1-i)
        r=s.junta(t,k)
        if r is None and b and s.minimo(a)+s.minimo(b)<=k: r=s.junta(a,s.minimo(a))+s.junta(b,s.minimo(b))   # cinco nomes só cabem inteiros sem o espaço
        return r
    def cabe(s,t,cap):
        """menor alteração que cabe em cap bytes: larga, senão grupos; devolve bytes ou None"""
        b=enc(largo(t.replace('\n','\\n')).replace('\\n','\n'))
        if len(b)<=cap: return b
        p=re.split(r'(%\d*[sd]|\n)',t); fixo=sum(len(x) for x in p[1::2]); livre=(cap-fixo)//2
        q=p[0::2]; need=[len(x) for x in q]
        # reduz proporcionalmente do trecho maior para o menor
        def tenta(ks):
            return [s.junta(x,k) if x else '' for x,k in zip(q,ks)]
        while sum(need)>livre:
            i=max(range(len(q)),key=lambda i:need[i]/(len(q[i]) or 1)*1000+need[i]); need[i]-=1
            if need[i]<1: return None
        # confere viabilidade; desloca folga se preciso
        mn=[s.minimo(x) for x in q]
        if sum(mn)>livre: return None
        for i in range(len(q)):
            while need[i]<mn[i]:
                j=max((j for j in range(len(q)) if need[j]>mn[j]),key=lambda j:need[j]-mn[j]); need[j]-=1; need[i]+=1
        r=tenta(need); assert None not in r,(t,need,mn)
        o=''.join(a+(p[2*i+1] if 2*i+1<len(p) else '') for i,a in enumerate(r)); return o.encode('cp932')
    def par(s,g,vao=2):
        """par de letras para apelidos: na FONT8 com até 2 px entre as letras, para não destoar das vizinhas"""
        if ('par',g) in s.cod: return s.cod['par',g]
        ch=s.livres.pop(0); s.cod['par',g]=ch
        for n,F in s.F.items():
            W,H=F.t['cell_w'],F.t['cell_h']; ls=[s.P[n].letra(c) for c in g]; cab=W if n!='FONT12T' else 15
            if sum(len(l[0]) for l in ls)+1>cab: ls=[estreita(l,c,n) for l,c in zip(ls,g)]
            if n!='FONT8' and sum(len(l[0]) for l in ls)+1>cab: ls=[estreita(s.P[n].letra(c),c,n,True) for c in g]
            tot=sum(len(l[0]) for l in ls); v=min(vao,W-tot) if n=='FONT8' else 1; assert v>=1 and tot+v<=W,(g,n,tot)
            m=[ls[0][y]+[0]*v+ls[1][y] for y in range(min(H,len(ls[0])))]; w=len(m[0]); m=[l+[0]*(W-w) for l in m]+[[0]*W for _ in range(H-len(m))]; gi=F.cmap[ord(ch)]
            m,med=medida(n,m,w); F.escrever(gi,m); struct.pack_into('<bBB',F.data,F.cwdh(gi),*med)
        return ch
    def passo(s,ch):
        """avanço da casa na FONT8, na conta das placas (1 a menos que o da fonte, como nas letras soltas)"""
        F=s.F['FONT8']; return struct.unpack_from('<bBB',F.data,F.cwdh(F.cmap[ord(ch)]))[2]-1
    def apelido(s,t):
        """bytes do apelido com no máximo 6 letras/pares, ou None se já cabe ou não dá"""
        if len(t)<=6: return None
        p=s.PARES.get(t)
        if not p:
            tem={g for v in s.PARES.values() for g in v if len(g)>1}; o=pares.opcoes(t,6) or pares.opcoes(t,6,True)
            if not o: s.sem.add(t); return None
            p=s.PARES[t]=min(o,key=lambda o:(len({g for g in o if len(g)>1}-tem),sum(pares.larg(g) for g in o if len(g)>1),o))
        return b''.join(enc(estreito(x)) if len(x)==1 else s.par(x).encode('cp932') for x in p)
    PARES={}; sem=set()
    @functools.lru_cache(None)
    def minimo(s,t):
        d=[0]+[999]*len(t)
        for i in range(len(t)):
            for m in range(1,6):
                if i+m<=len(t) and (m==1 or s.ok(t[i:i+m])): d[i+m]=min(d[i+m],d[i]+1)
        return d[-1]

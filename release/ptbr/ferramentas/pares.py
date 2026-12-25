"""pares de letras num só lugar para os apelidos com mais de 6 letras (as chapas da partida só têm 6 lugares)
pares(nomes) -> {nome: [pedaços]} com o menor conjunto de pares, dando preferência a pares estreitos (com letra fina)"""
import collections
W8=dict(i=1,l=1,r=2,f=3,j=3,t=3,h=4,n=4,m=7,w=7,I=1)
def tint(g): return sum(W8.get(c,6 if c.isupper() else 5) for c in g)
def larg(g): return tint(g)+2*(len(g)-1)
ESTREITO={'ma','wa','mu','am','aw','um','me','em'}   # com m/w mais estreitos
def ok(g,cap=False):
    if cap and g in ESTREITO: return True
    return g.isalpha() and tint(g)<=(8 if g[0].isupper() else 10) and (cap or not g[0].isupper())
def opcoes(n,k=6,cap=False):
    """todas as divisões de n em até k pedaços com pares"""
    f=len(n)-k; r=[]
    def anda(i,o,falta):
        if falta==0: r.append(o+list(n[i:])); return
        if i>=len(n)-1: return
        if ok(n[i:i+2],cap): anda(i+2,o+[n[i:i+2]],falta-1)
        anda(i+1,o+[n[i]],falta)
    anda(0,[],f); return r
def pares(nomes,k=6):
    N=[n for n in sorted(nomes) if len(n)>k]; O={n:opcoes(n,k) or opcoes(n,k,True) for n in N}; ruim=[n for n in N if not O[n]]
    esc=set(); aberto={n for n in N if O[n]}
    while aberto:
        c=collections.Counter()
        for n in aberto:
            for o in O[n]:
                f={g for g in o if len(g)>1}-esc
                for g in f: c[g]+=1/len(f)**3/len(O[n])
        g=max(c,key=lambda g:(c[g]*(.3 if g in ESTREITO else 1)*(1.6 if larg(g)<=11 else 1),g)); esc.add(g)
        aberto={n for n in aberto if not any({g for g in o if len(g)>1}<=esc for o in O[n])}
    R={}
    for n in N:
        v=[o for o in O[n] if {g for g in o if len(g)>1}<=esc]
        if v: R[n]=min(v,key=lambda o:(len(set(o)&ESTREITO),sum(max(0,larg(g)-10)+1 for g in o if len(g)>1),o))
    usado={g for o in R.values() for g in o if len(g)>1}; return R,usado,ruim
if __name__=='__main__':
    import json
    from lugar_pt import L
    n=json.load(open(L+'leg/nomes.json',encoding='utf8')); A={x.get('pt_ap') or x['ap'] for x in n}
    R,u,r=pares(A); print({g:larg(g) for g in u if larg(g)>11}.__len__(),len(R),len(u),sorted(u),r); print([''.join(f'[{g}]' if len(g)>1 else g for g in R[n]) for n in R if set(R[n])&ESTREITO])

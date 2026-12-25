"""placas de lugar em português: tiras de 10 px em FONT8 (10 células), como na v3.2"""
import contextlib,io,json,collections,struct,pickle,os
from base import *; from dec import *
from pt_cod import PORT
JOG=('ie1','ie2_fire','ie2_blizzard','ie3','ie3_ogre')
def todos():
    p=L+'crus.pkl'
    if not os.path.exists(p):
        with contextlib.redirect_stdout(io.StringIO()):
            from estilo import roda; pickle.dump({k:dict(roda(k)) for k in JOG},open(p,'wb'))
    return pickle.load(open(p,'rb'))
fur=lambda t:re.sub(r'\[([^/\]]*)/[^\]]*\]',r'\1',t)
CEL,PASSO=10,10
def sj(c):
    try: return len(c.encode('shift_jis'))==2
    except Exception: return False
ABR=[('Colégio ','C. '),('Corredor','Corr.'),('Clube de ','Cl. de '),('Prédio ','Pr. '),('Hospital','Hosp.'),('Centro de ','C. de '),('Associação','Assoc.'),('Estádio','Est.'),('Entrada','Entr.'),('principal','princ.'),('Residência','Resid.'),('subterrâneo','subterr.'),('andar','and.')]
class Placa:
    def __init__(s,F): s.F=F; s.mem={}
    def letra(s,c):
        if c not in s.mem: s.mem[c]=s._letra(c)
        return s.mem[c]
    def _letra(s,c):
        c=PORT.get(c,c) if c not in '-' else '-'
        g=s.F.cmap.get(ord(c)) or s.F.cmap.get(ord(c)+0xfee0)
        if g is None: raise ValueError(c)
        m=s.F.ler(g); xs=[x for x in range(len(m[0])) if any(l[x]>=5 for l in m)]
        return [l[min(xs):max(xs)+1] for l in m]
    def tinta(s,t):
        H=s.F.t['cell_h']; r=[[] for _ in range(H)]
        for c in t:
            if c==' ': [l.extend([0]*2) for l in r]; continue
            m=s.letra(c)
            for l,n in zip(r,m): l.extend(n+[0])
        return [l[:-1] for l in r]
    def cabe(s,t):
        m=s.tinta(t); 
        return m if len(m[0])<=CEL*PASSO else None
def nome_curto(P,t):
    if P.cabe(t): return t
    for a,b in ABR:
        t=t.replace(a,b)
        if P.cabe(t): return t
    return None
CURTO=dict(x.split('=') for x in '''Loja 24h do comércio=Loja 24 h
Farmácia do comércio=Farmácia
Megaloja de esportes=Loja de esportes
Sala de computadores=Sala de informática
Fortaleza - Segurança=Fortaleza - Vigias
Recepção do hospital=Hospital - Recepção
Parque - Cervo gigante=Pq. - Cervo gigante
Naniwa Land - Brinquedos=Naniwa Land - Jogos
Campo dos Apóstolos=C. dos Apóstolos
Centro de treino - Recepção=C. treino - Recepção
Local do sorteio do FFI=Sorteio do FFI
Monte Magnitude - Entrada=M. Magnitude - Entr.
Futuro - Bairro residencial=Futuro - Residências
Sala dos revolucionários=Sala da resistência
Laboratório do Dr. Killard=Lab. do Dr. Killard
Novo centro - Recepção=N. centro - Recepção
Arredores do Toranoya=Perto do Toranoya'''.split('\n'))
def prepara(F8):
    """devolve (mapa (jogo, evento, es cru)->bytes, bytes FONT8, códigos usados)"""
    F=FontePT(F8); P=Placa(F); D=json.load(open(L+'leg/lugares.json',encoding='utf8')); T=todos()
    lug=collections.Counter(); outro=set(); jpn=set(); ev={}; seco={}
    for k in JOG:
        for c,v in T[k].items():
            for a,b,_,i in v:
                if a==b: continue
                if c=='nome de lugar':
                    j=raw(a); t=D.get(j) or D.get(fur(j)) or ('???' if set(j)<={'？'} else None)
                    if not t: continue
                    lug.update(ch for ch in raw(b) if KAN.match(ch)); ev[k,i.split('/')[0],b]=t; seco.setdefault((k,b),t)
                else: outro.update(ch for ch in raw(b) if KAN.match(ch))
                jpn.update(raw(a))
    livres=[c for c in lug if c not in outro and ord(c) in F.cmap]
    livres+=[chr(c) for c in range(0x9fa0,0x4e00,-1) if c in F.cmap and chr(c) not in lug and chr(c) not in outro and chr(c) not in jpn and sj(chr(c))]
    H=F.t['cell_h']; W=F.t['cell_w']; cod={}; mapa={}; out={}
    for t in dict.fromkeys(ev.values()):
        c=CURTO.get(t) or nome_curto(P,t); assert c,t
        m=P.tinta(c); w=len(m[0]); assert w<=100,(c,w)
        esq=(100-w)//10*10   # perto da direita, como a v3.2; em múltiplos de 10 para repetir tiras
        m=[[0]*esq+l+[0]*(100-w-esq) for l in m]; s=''
        for n in range(CEL):
            g=tuple(tuple(l[n*10:n*10+10])+(0,)*(W-10) for l in m)
            if not any(map(any,g)): s+='　'; continue
            if g not in cod:
                if not livres: raise ValueError('sem códigos livres')
                ch=livres.pop(0); cod[g]=ch; gi=F.cmap[ord(ch)]; F.escrever(gi,[list(l) for l in g]); struct.pack_into('<bBB',F.data,F.cwdh(gi),-1,10,8)
            s+=cod[g]
        s=s.rstrip('　'); out[t]=s
    for k,t in ev.items(): mapa[k]=out[t].encode('cp932')
    for (k,b),t in seco.items(): mapa[k,None,b]=out[t].encode('cp932')
    return mapa,bytes(F.data),len(cod),len(livres),out

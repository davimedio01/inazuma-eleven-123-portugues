"""imagens de interface em português, a partir de leg/uv.txt (rótulos por id de ulv.json) e leg/ui_pt.txt (frases inteiras).
gera(fa,jp) -> {(arquivo, textura): (blob CTPK, imagem)};  python img_ui.py ver N [filtro] -> folhas ui<k>.png (antes | depois)"""
import json,pickle,re,sys,collections,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from ulv import resolvido; from uil import pt; from uln import processa,arr,norm,dilata,comps; from tinta import BL,SB,AN,AB,mascara
L0='work/shared/levantamento/'; RG='C:/Windows/Fonts/segoeui.ttf'; AR='C:/Windows/Fonts/arial.ttf'
LOG=collections.Counter(); MANUAL=[]
def rotulos():
    """{textura: {'jobs': [(caixa, texto, op)], 'manual': [...]}}: só texturas representantes"""
    D,X,Z=resolvido(); P=pt(); J=json.load(open(L0+'ulv.json')); T=D['T']; job=collections.defaultdict(list); man=collections.defaultdict(list); usado=collections.defaultdict(set)
    cx=lambda c:T[J[str(c)][0]][J[str(c)][1]][0]
    def une(cs): b=[cx(c) for c in cs]; return min(u[0] for u in b),min(u[1] for u in b),max(u[2] for u in b),max(u[3] for u in b)
    ent=[]; igual={}
    for l in open(L0+'leg/uv.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        k,_,t=l.partition(' '); est=k.endswith('*'); k=k.rstrip('*')
        if '>' in k: a,b=k.split('>'); ent.append(([int(a)],t,('corta',int(b)))); ent.append(([int(b)],None,'apaga')); continue
        if '+' in k: ent.append(([int(v) for v in k.split('+')],t,'estica' if est else ''))
        else:
            a,_,b=k.partition('-'); a,b=int(a),int(b or a)
            for n,c in enumerate(range(a,b+1)):
                if t.startswith('@c') or re.fullmatch(r'@\d+',t): igual[c]=int(t.strip('@c '))+n; continue
                ent.append(([c],t,'estica' if est else ''))
    dic={e[0][0]:e for e in ent if len(e[0])==1}
    for c,o in igual.items():
        e=dic.get(o)
        if e: ent.append(([c],e[1],e[2]))
        else: LOG['@ sem alvo']+=1
    for cs,t,op in ent:
        i=J[str(cs[0])][0]
        if any(J[str(c)][0]!=i for c in cs):
            if t and t[0]=='!':
                for c in cs: usado[J[str(c)][0]].add(J[str(c)][1]); man[J[str(c)][0]].append((une([c]),t))
            else: print('texturas diferentes',cs,t)
            continue
        for c in cs: usado[i].add(J[str(c)][1])
        if t=='=': continue
        b=une(cs)
        if len(cs)>1:   # a união vale por cima do que foi reconhecido sozinho dentro dela
            for q,l in enumerate(T[i]):
                u=l[0]
                if u[0]>=b[0]-1 and u[1]>=b[1]-1 and u[2]<=b[2]+1 and u[3]<=b[3]+1: usado[i].add(q)
        if t and (t.startswith('!!') or t.startswith('@')): man[i].append((b,t)); continue
        job[i].append((b,t,op))
    auto=0
    for (i,g),es in Z.items():
        if any(q in usado[i] for q in g): continue
        t=P.get(es)
        if t is None: LOG['frase sem português '+es]+=1; continue
        if t==es: continue
        ls=t.split('|'); c=[T[i][q][0] for q in g]; auto+=1
        if len(ls)==len(g):
            for b,s in zip(c,ls): job[i].append((b,s,''))
        else: job[i].append(((min(u[0] for u in c),min(u[1] for u in c),max(u[2] for u in c),max(u[3] for u in c)),t,''))
    KK=json.load(open(L0+'ulk.json',encoding='utf8'))
    def alta(i,b,t):
        if not t: return t
        q=[l for l in T[i] if l[0][0]>=b[0]-1 and l[0][1]>=b[1]-1 and l[0][2]<=b[2]+1 and l[0][3]<=b[3]+1]; e=[KK[str(l[1])] for l in q if str(l[1]) in KK]; e=[x[0] for x in e if x[1]>=.7 and sum(c.isalpha() for c in x[0])>=4]
        if len(e)==len(q)>0 and all(x.upper()==x for x in e) and t.upper()!=t: CX.append((X[i][1],e,t)); return re.sub(r'\}(.*)$|^([^{].*)$',lambda m:('}' if m.group(1) is not None else '')+(m.group(1) or m.group(2) or '').upper(),t)
        if len(e)==len(q)>0 and all(x.upper()!=x for x in e) and t.upper()==t and sum(c.isalpha() for c in t)>4 and '{' not in t: CX.append((X[i][1],e,t)); return t[:1]+t[1:].lower()
        return t
    CX.clear()
    for i in list(job): job[i]=[(b,alta(i,b,t),o) for b,t,o in job[i]]
    exp=collections.defaultdict(list)
    mais=[]
    cop=[]; todas=[]
    for l in open(L0+'leg/ui_cx.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l and l[0]!='#':
            i,c,t=(l.split(' ',2)+[''])[:3]
            if i.endswith('*'): todas.append((int(i[:-1]),(c+' '+t).strip())); continue
            if i.endswith('+'): mais.append((int(i[:-1]),tuple(int(v) for v in c.split(',')),t)); continue
            i=int(i)
            if c=='tira': exp[i]+=[]; continue
            if c.startswith('='):
                k=int(c[1:])
                if k in exp: exp[i]=[(tuple(b),t_,o) for b,t_,o in exp[k]]
                else: cop.append((i,k))
                continue
            exp[i].append((tuple(int(v) for v in c.split(',')),t,'exato'))
    for i,v in exp.items(): job[i]=v; man[i]=[]; usado[i]|={9999}
    # texturas com as mesmas linhas recebem o mesmo tratamento
    ch=collections.defaultdict(list)
    for i,ls in T.items(): ch[tuple(l[1] for l in ls)].append(i)
    J2={}; M2={}
    for v in ch.values():
        f=[i for i in v if job[i] or man[i]]
        if not f: continue
        r=max(f,key=lambda i:(i not in exp or len(v)==1,len(usado[i]),len(job[i])))
        for i in v:
            if i in exp: J2[i]=[z for z in job[i] if z[1]!='=']; M2[i]=[]; continue
            d=[(p,q) for p,q in zip(T[r],T[i])]; m={p[0]:q[0] for p,q in d}
            mv=lambda b:next(((b[0]+q[0]-p[0],b[1]+q[1]-p[1],b[2]+q[0]-p[0],b[3]+q[1]-p[1]) for p,q in m.items() if p[0]>=b[0] and p[1]>=b[1] and p[2]<=b[2] and p[3]<=b[3]),b)
            J2[i]=[(mv(b),t,op) for b,t,op in job[r]]; M2[i]=[(mv(b),t) for b,t in man[r]]
    for i,k in cop: J2[i]=list(J2[k]); M2[i]=[]; exp[i]=J2[i]
    for i,b,t in mais:   # linhas 'N+': trocam só as caixas que tocam nesta
        J2[i]=[z for z in J2.get(i,[]) if not (z[0][0]<b[2] and z[0][2]>b[0] and z[0][1]<b[3] and z[0][3]>b[1])]+([(b,t,'exato')] if t!='=' else []); M2.setdefault(i,[])
    for i,op_ in todas: J2[i]=[(b,(op_+t.lstrip('~')) if t and t[0] not in '{^' else t,o) for b,t,o in J2.get(i,[])]
    for i in J2: J2[i]=[z for z in J2[i] if (z[1] or '').strip('~') not in ('Continuar','Cancelar','Aprender','Equipar','Repetir','Uniforme')]   # iguais nas duas línguas
    # versões comprimidas do mesmo desenho: usam as caixas da versão limpa
    nm=collections.defaultdict(list)
    for i in J2:
        if X[i][2][2]==2: nm[X[i][1],X[i][2][:2]].append(i)
    for i in list(J2):
        if X[i][2][2]!=2 and i not in exp and i not in PROP and J2[i]:
            a=np.frombuffer(X[i][3],np.uint8).reshape(-1,4).astype(int)
            for k in nm.get((X[i][1],X[i][2][:2]),[])+([FORC[i]] if i in FORC else []):
                b=np.frombuffer(X[k][3],np.uint8).reshape(-1,4).astype(int); o=(a[:,3]>99)|(b[:,3]>99)
                if J2[k] and (i in FORC or np.abs(a-b)[o].mean()<45): J2[i]=list(J2[k]); M2[i]=list(M2[k]); GEM[i]=k; break
    return D,X,J2,M2
def vaos(p):
    """vãos (início, fim) do perfil booleano p, fora as pontas"""
    x=np.flatnonzero(p)
    if len(x)<2: return []
    d=np.diff(x); return [(int(x[k])+1,int(x[k+1])) for k in np.flatnonzero(d>1)]
def corta(m,n,eixo,x0):
    """divide a máscara em n partes pelos maiores vãos no eixo; devolve [(ini,fim)]"""
    p=m.any(0) if eixo==0 else m.any(1); v=sorted(sorted(vaos(p),key=lambda g:g[0]-g[1])[:n-1]); x=np.flatnonzero(p)
    if len(v)<n-1:   # linhas coladas: corta nas menos cheias perto da divisão igual
        q=m.sum(0) if eixo==0 else m.sum(1); a,b=int(x[0]),int(x[-1])+1; e=[a]
        for k in range(1,n):
            c=a+(b-a)*k/n; r=range(int(c-(b-a)/n*.3),int(c+(b-a)/n*.3)+1); e.append(min(r,key=lambda z:(q[z],abs(z-c))))
        e.append(b); return [(x0+e[k],x0+e[k+1]) for k in range(n)]
    e=[int(x[0])]
    for g in v: e+=[g[0],g[1]]
    e.append(int(x[-1])+1); return [(x0+e[2*k],x0+e[2*k+1]) for k in range(n)]
def dist(m):
    """camadas a partir da borda (1 = encosta no fundo)"""
    d=np.zeros(m.shape,int); r=m.copy(); k=0
    while r.any() and k<8:
        k+=1; q=np.pad(r,1); e=r&q[:-2,1:-1]&q[2:,1:-1]&q[1:-1,:-2]&q[1:-1,2:]; d[r&~e]=k; r=e
    return d
def mediana(c): return tuple(int(v) for v in np.median(c,0))
def dois(q):
    """2 grupos de cor (k-médias a partir das pontas do eixo principal)"""
    q=q.astype(float); c=q-q.mean(0); u,s_,v=np.linalg.svd(c[:4000],full_matrices=False); p=c@v[0]; g=p>(p.min()+p.max())/2
    for _ in range(8):
        if g.all() or not g.any(): return None
        m0,m1=np.median(q[~g],0),np.median(q[g],0); n=np.abs(q-m1).sum(1)<np.abs(q-m0).sum(1)
        if (n==g).all(): break
        g=n
    if g.all() or not g.any(): return None
    return g,np.median(q[~g],0),np.median(q[g],0)
def grad_dentro(q,g): return perto(q,[np.array(v) for v in g.values()],30) if g else np.zeros(len(q),bool)
def grad_nao(c,tx):
    ys=np.flatnonzero(tx.any(1)); k=len(ys)//3
    if k<1: return True
    a,b=c[ys[0]:ys[k]+1][tx[ys[0]:ys[k]+1]],c[ys[-k-1]:ys[-1]+1][tx[ys[-k-1]:ys[-1]+1]]; return np.abs(np.median(a,0)-np.median(b,0)).max()<=36
def estilo(a,bg,m,fz=None):
    """a,bg: recortes RGBA; m: máscara do texto -> dict(cor, degradê, contorno, esp, base, cap, traço)"""
    H,W=m.shape; al=(a[...,3]>99)&m; c=a[...,:3]
    if al.sum()<6: return None
    q=c[al]; d=dist(al); cont=None; esp=0; tx=al; r=dois(q)
    if r is not None:
        g,m0,m1=r; G=np.zeros(m.shape,bool); G[al]=g; viz_=lambda k:(d[k]==1).mean() if k.any() else 1
        fz=(np.abs(a-bg).max(2)<=20)|(a[...,3]<=99) if fz is None else fz
        if fz.mean()>.1:   # quem encosta no fundo de verdade é o contorno
            fv=dilata(np.pad(fz,1,constant_values=True),0,1)[1:-1,1:-1]|dilata(np.pad(fz,1,constant_values=True),1,0)[1:-1,1:-1]; viz_=lambda k:fv[k].mean() if k.any() else 1
        f0,f1=viz_(al&~G),viz_(al&G); 
        if abs(f0-f1)<.12: k=(np.abs(m0).sum()>np.abs(m1).sum())   # empate: o contorno é o mais escuro
        else: k=f1>f0
        co,fi=(m1,m0) if k else (m0,m1); K=al&(G if k else ~G); F=al&~K; bo=bg[...,3][al]>99; fb=np.median(bg[...,:3][al][bo],0) if bo.mean()>.5 else None
        meio=False
        if fb is not None:   # suavização: a cor de fora fica entre o fundo e a letra
            v=fi-fb; n=(v*v).sum(); t=((co-fb)*v).sum()/n if n else 0; meio=(0<t<1 and np.abs(co-(fb+t*v)).max()<26) or np.abs(co-fb).max()<20
        halo=None
        if fb is not None:   # o claro no meio é só suavização entre letra e fundo
            v=co-fb; n=(v*v).sum(); t=((fi-fb)*v).sum()/n if n else 0; borrado=.1<t<.95 and np.abs(fi-(fb+t*v)).max()<26
        else: borrado=False
        if borrado: tx=K
        elif np.abs(co-fi).max()>45 and K.sum()>=.2*al.sum() and F.sum()>=.12*al.sum() and not meio:
            cont=tuple(int(v) for v in co); esp=1; tx=F
            if fz.any():   # outra cor por fora do contorno
                h_=alcanca(a.astype(float),dilata(np.pad(fz,2,constant_values=True),2,2)[2:-2,2:-2]&F&(d<=2),F,70); de=F&~h_
                if DEP: print('halo',h_.sum()/al.sum(),de.sum()/al.sum(),F.sum()/al.sum())
                if h_.sum()>.08*al.sum() and de.sum()>.1*al.sum() and np.abs(np.median(c[h_],0)-np.median(c[de],0)).max()>60: halo=mediana(c[h_]); tx=F=de; fi=np.median(c[de],0)
            if fz.any():
                dz=np.zeros(fz.shape,int); r_=fz.copy(); k_=0
                while k_<6 and not r_.all(): k_+=1; r2_=dilata(np.pad(r_,1,constant_values=True),1,1)[1:-1,1:-1]; dz[r2_&~r_]=k_; r_=r2_
                b_=dz[F&dilata(K,1,1)&(dz>0)]; esp=int(np.clip(np.median(b_)-1,1,3)) if len(b_)>5 else 1
                if halo is not None: esp=max(1,esp-2)
            elif ((d==2)&K).sum()>=.7*max(1,(d==2).sum()) and (d==2).sum()>al.sum()*.15: esp=2
        elif meio: tx=F
        elif fb is not None:
            v=co-fb; n=(v*v).sum(); t=((fi-fb)*v).sum()/n if n else 0
            if 0<t<1 and np.abs(fi-(fb+t*v)).max()<26: tx=K
    else: halo=None
    if tx.sum()<3: return None
    ref=np.array(cont) if cont else None; q=c[tx]; dd=np.abs(q-ref).sum(1) if cont else np.abs(q-bg[...,:3][tx]).sum(1)+255*(bg[...,3][tx]<99); base=mediana(q[dd>=np.percentile(dd,50)])
    if tx.sum()>12:
        t2=tx&(np.abs(c-np.array(base)).max(2)<=70)
        if grad_nao(c,tx) and t2.sum()>=.5*tx.sum(): tx=t2
    ys=np.flatnonzero(tx.any(1)); linhas={}
    for y in range(ys[0],ys[-1]+1):
        v=c[y][tx[y]]
        if len(v)>=2:
            e=np.abs(v-ref).sum(1) if cont else np.abs(v-bg[y,:,:3][tx[y]]).sum(1); linhas[y]=mediana(v[e>=np.percentile(e,50)])
    grad=None
    if len(linhas)>=5:
        yy=sorted(linhas); V=np.array([linhas[y] for y in yy],float); n=len(V); t=max(2,n//3); ini,fim=np.median(V[:t],0),np.median(V[-t:],0)
        if np.abs(ini-fim).max()>36:
            V2=np.array([np.median(V[max(0,k-1):k+2],0) for k in range(n)]); grad={y:tuple(int(z) for z in v) for y,v in zip(yy,V2)}
    pf=tx.sum(1).astype(float); lim=max(1.,.08*pf.max())
    if not cont:   # traço fino suavizado: soma a tinta de cada linha, não só os pixels cheios
        b0=np.where(bg[...,3:]>99,bg[...,:3],np.array(base,float)); v=np.array(base,float)-b0; n=(v*v).sum(2); w=np.where(n>0,np.clip(((c-b0)*v).sum(2)/np.maximum(n,1),0,1),a[...,3]/255.)*m; pf=w.sum(1); lim=max(.9,.05*pf.max())
    cheias=np.flatnonzero(pf>=lim); topo,pe=int(cheias[0]),int(cheias[-1])+1; q=pf[topo:pe]; n=len(q)
    if n>=8:
        for k in range(int(n*.62),n-1):   # descendentes: a base é onde o preenchimento cai de vez
            if q[k-1]>=.5*pf.max() and q[k]<=.45*q[k-1] and q[k:].max()<=.5*pf.max(): pe=topo+k; break
        for k in range(int(n*.36),0,-1):   # acento sobre maiúscula
            if q[k]>=2.6*max(q[:k].max(),.1) and k<=.22*(pe-topo)+.4 and q[:k].max()<=.2*pf.max(): topo+=k; break
    cap=max(5,pe-topo); z=np.pad(tx,1).astype(int); per=np.abs(np.diff(z,axis=0)).sum()+np.abs(np.diff(z,axis=1)).sum(); run=[2*tx.sum()/max(1,per)*1.08]
    ex=np.abs(c[al]-np.array(base)).max(1)>40; ex&=~grad_dentro(c[al],grad); ex&=(np.abs(c[al]-np.array(cont)).max(1)>40) if cont else True; aa=ex.mean()>.13
    return dict(halo=halo,aa=aa or SUAVE[0],cor=base,grad=grad,cont=cont,esp=esp,base=pe,cap=cap,traco=float(np.median(run)) if run else 1,topo=topo)
FINA=('C:/Windows/Fonts/tahoma.ttf',AR,'C:/Windows/Fonts/ARIALN.TTF')
@functools.lru_cache(None)
def nitida(f,cap):
    """fonte com ajuste à grade em que o H tem cap px"""
    n=5
    while (lambda b:b[3]-b[1])(ImageFont.truetype(f,n).getbbox('H'))<cap: n+=1
    return ImageFont.truetype(f,n)
PXL={'A':'.##.|#..#|#..#|####|#..#|#..#|#..#','T':'#####|..#..|..#..|..#..|..#..|..#..|..#..','M':'#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#','C':'.###|#...|#...|#...|#...|#...|.###','G':'.###|#...|#...|#.##|#..#|#..#|.###','O':'.##.|#..#|#..#|#..#|#..#|#..#|.##.'}
def pixels(t):
    """letras de 7 px desenhadas ponto a ponto (selos de posição)"""
    g=[[[c=='#' for c in l] for l in PXL[k].split('|')] for k in t]; r=np.zeros((7,sum(len(q[0]) for q in g)+2*(len(g)-1)),bool); x=0
    for q in g: r[:,x:x+len(q[0])]=q; x+=len(q[0])+2
    return r
def fina(t,cap,f):
    """máscara de traço de 1 px, sem suavização; linha de base em cap//3+1+cap"""
    F=nitida(f,cap); b=F.getbbox(t); h=F.getbbox('H'); im=Image.new('L',(b[2]-b[0]+4,cap+3+cap//3+3)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((2-b[0],cap//3+1+cap-h[3]),t,font=F,fill=255); a=np.asarray(im); x=np.flatnonzero(a.any(0)); return im.crop((int(x[0]),0,int(x[-1])+1,im.height)) if len(x) else im
def fontes(e):
    p=e['traco']/e['cap']
    if e['cap']>=12 and p>=.235: return ((BL,.78),(AB,.8),(AN,.58))
    if p>=.155: return ((AB,.84),(AN,.6))
    if p>=.135: return ((SB,.84),(AR,.84),(AN,.6))
    return ((RG,.85),(AR,.85),('C:/Windows/Fonts/ARIALN.TTF',.62))
def compoe(t,w,e):
    """máscara do texto em até w px e a altura usada"""
    n=None
    if e['traco']<=1.6 and e['cap']<=15 and not e['aa']:
        for cap in range(e['cap'],min(e['cap'],max(6,int(e['cap']*.8)))-1,-1):
            for f in FINA:
                m=fina(t,cap,f)
                if m.width<=w: return m,cap
        n=m.width
    fs=fontes(e)
    for cap in range(e['cap'],max(4,int(e['cap']*.72))-1,-1):
        for f in fs:
            m=mascara(t,10**6,cap,(f,))
            if m.width*f[1]<=w: return mascara(t,w,cap,(f,)),cap
    LOG['apertado']+=1; APERT.append((t,w,n or m.width)); return mascara(t,w,cap,fs[-1:]),cap
def pinta(P,m,x,y,e):
    """m: máscara L; (x,y) canto"""
    M=np.asarray(m,float)/255; f=1.2 if e['cap']<=11 else 1.05; M=np.minimum(1,M*f); r=e['esp']+1; M=np.pad(M,r); D=M.copy()
    for _ in range(e['esp']):
        q=np.pad(D,1); D=np.maximum.reduce([q[1:-1,1:-1],q[:-2,1:-1],q[2:,1:-1],q[1:-1,:-2],q[1:-1,2:]]+([q[:-2,:-2],q[2:,2:],q[:-2,2:],q[2:,:-2]] if e['cap']>9 else []))
    if e.get('halo'):
        q=np.pad(D,3); E_=q.copy()
        for _ in range(2): z_=np.pad(E_,1); E_=np.maximum.reduce([z_[1:-1,1:-1],z_[:-2,1:-1],z_[2:,1:-1],z_[1:-1,:-2],z_[1:-1,2:]])
        for yy,xx in zip(*np.nonzero(E_>=.28)):
            Y,X=y+yy-r-3,x+xx-r-3
            if 0<=Y<P.shape[0] and 0<=X<P.shape[1]: P[Y,X]=[*e['halo'],255]
    H,W=P.shape[:2]; ch=sorted(e['grad']) if e['grad'] else None
    for yy in range(M.shape[0]):
        Y=y+yy-r
        if not 0<=Y<H: continue
        c=np.array(e['grad'][min(max(Y,ch[0]),ch[-1])] if ch and min(max(Y,ch[0]),ch[-1]) in e['grad'] else e['grad'][min(ch,key=lambda k:abs(k-Y))] if ch else e['cor'],float)
        for xx in range(M.shape[1]):
            X=x+xx-r
            if not 0<=X<W: continue
            v=M[yy,xx]
            if e['cont']:
                if D[yy,xx]>=.28: k=np.array(e['cont'],float); P[Y,X]=[*np.clip(k+(c-k)*v,0,255),255]
            elif v>.06:
                b=P[Y,X]
                if b[3]>99: P[Y,X]=[*(b[:3]+(c-b[:3])*v),255]
                elif SUAVE[0]:
                    if b[3]<255*v: P[Y,X]=[*c,round(255*v)]
                elif v>=.45: P[Y,X]=[*c,255]
def perto(c,P,t):
    """c (n,3) perto de alguma cor de P"""
    if not len(P): return np.zeros(len(c),bool)
    r=np.zeros(len(c),bool)
    for p in P: r|=np.abs(c-p).max(1)<=t
    return r
def icone(A,J,b,t,T):
    """tira da caixa o botão redondo à esquerda (colunas iguais às do japonês, com contraste); '~' no texto: há botão com certeza"""
    x0,y0,x1,y1=b; certo=bool(t) and t[0]=='~'; t=t[1:] if certo else t; n=0
    if J is not None and x1-x0>=22:
        r=(np.abs(A[y0:y1,x0:x1]-J[y0:y1,x0:x1]).max(2)<=48).mean(0); f=0
        while n<x1-x0 and f<2: f=f+1 if r[n]<(.8 if certo else .86) else 0; n+=1
        n-=f; k=next((k for k in range(13,n) if r[k]<.95),n); n=k; q=A[y0:y1,x0:x0+n,:3]
        if n<9 or n>28 or n>=x1-x0-8 or q.astype(float).std(axis=(0,1)).max()<=34: n=0
    if certo and not n:   # sem japonês para comparar: maior vão depois de um bloco quase quadrado, ou a largura da altura
        g=[v for v in vaos(T[y0:y1,x0:x1].any(0)) if .6*(y1-y0)<=v[0]<=30]; n=g[0][1] if g else min(17,y1-y0)
    if n: LOG['ícone']+=1
    return (x0+n,y0,x1,y1),t
def alcanca(A,ini,dentro,passo=10):
    """pixels ligados a ini por cores que mudam pouco a pouco"""
    r=ini.copy(); v=(np.abs(A[:,1:]-A[:,:-1]).max(2)<=passo),(np.abs(A[1:]-A[:-1]).max(2)<=passo); H,W=r.shape; f=list(zip(*np.nonzero(ini)))
    while f:
        n=[]
        for y,x in f:
            for Y,X,ok in ((y,x+1,x+1<W and v[0][y,x]),(y,x-1,x>0 and v[0][y,x-1]),(y+1,x,y+1<H and v[1][y,x]),(y-1,x,y>0 and v[1][y-1,x])):
                if ok and dentro[Y,X] and not r[Y,X]: r[Y,X]=True; n.append((Y,X))
        f=n
    return r
def limpa(A,J,bg,T,b,cx,t0=''):
    """refaz fundo e máscara do texto dentro da caixa b, pelas cores do anel em volta"""
    if b in FX:   # fundo dado à mão
        x0,y0,x1,y1=b; f=FX[b]; F=A[y0:y1,f].astype(float) if isinstance(f,int) else f if isinstance(f,np.ndarray) else np.tile(np.array([*f,255.][:4],float),(y1-y0,1))
        if F.ndim==2: F=np.repeat(F[:,None],x1-x0,1)
        LOG['placa lisa']+=1
        while b in PLACA: PLACA.remove(b)
        bg[y0:y1,x0:x1]=F; T[y0:y1,x0:x1]=np.abs(A[y0:y1,x0:x1]-F).max(2)>20; s_=np.s_[y0:y1,x0:x1]; fz_=np.abs(A[s_]-bg[s_]).max(2)<=20; EX[0][s_]=T[s_]; EX[1][s_]=fz_; return
    H,W=T.shape; x0,y0,x1,y1=max(0,b[0]-2),max(0,b[1]-2),min(W,b[2]+2),min(H,b[3]+2); X0,Y0,X1,Y1=max(0,x0-3),max(0,y0-3),min(W,x1+3),min(H,y1+3)
    fora=np.zeros((H,W),bool); fora[Y0:Y1,X0:X1]=True; fora[y0:y1,x0:x1]=False
    for c in cx: fora[max(0,c[1]-1):c[3]+1,max(0,c[0]-1):c[2]+1]=False
    fora&=~T; an=A[fora]; op=an[an[:,3]>99][:,:3]; igual=J is not None and fora.any() and (np.abs(A[fora]-J[fora]).max(1)<=12).mean()>.6; P=[]
    if len(op):
        u,n=np.unique((op+8)//16*16,axis=0,return_counts=True); P=[(op[(np.abs(op-k).max(1)<=10)].mean(0) if (np.abs(op-k).max(1)<=10).any() else k,v/len(op)) for k,v in zip(u,n) if v>=3]
    s_=np.s_[b[1]:b[3],b[0]:b[2]]; z=A[s_].reshape(-1,4); op=z[:,3]>99
    sem=np.zeros((H,W),bool); e0,e1=max(0,b[0]-6),min(W,b[2]+6); sem[b[1]:b[3],e0:max(e0+1,b[0]-3)]=e0<b[0]; sem[b[1]:b[3],min(e1-1,b[2]+3):e1]=e1>b[2]; fo2=np.zeros((H,W),bool); fo2[Y0:Y1,e0:e1]=True; fo2[y0:y1,x0:x1]=False; fo2|=sem
    for c in cx: fo2[max(0,c[1]-1):c[3]+1,max(0,c[0]-1):c[2]+1]=False
    fo2&=~T   # começa pelos lados; de cima e de baixo só o que tiver as cores dos lados (evita linhas da moldura)
    qq=fo2&sem; ld=A[qq]; ld=ld[ld[:,3]>99][:,:3]
    if qq.any():
        u=np.unique((ld+8)//16*16,axis=0) if len(ld) else []; r=fora&~sem; w_=A[r]; ac=(perto(w_[:,:3],[np.array(k,float) for k in u],14)&(w_[:,3]>99))|((w_[:,3]<=99)&(A[qq][:,3]<=99).any()); r2=np.zeros((H,W),bool); r2[r]=ac; fr_=qq|r2
    else: fr_=fora
    al=alcanca(A[Y0:Y1,e0:e1],fr_[Y0:Y1,e0:e1],np.ones((Y1-Y0,e1-e0),bool)); al=al[b[1]-Y0:b[3]-Y0,b[0]-e0:b[2]-e0].reshape(-1); C=[]; plc=[]
    def junta(q,mn):
        if not len(q): return
        u,n=np.unique((q+8)//16*16,axis=0,return_counts=True)
        for k,v in zip(u,n):
            if v>=mn: g=np.abs(q-k).max(1)<=10; C.append(q[g].mean(0) if g.any() else k)
    junta(z[al&op][:,:3],max(4,.02*len(z))); tm=T[s_].reshape(-1)&op; ba=al&op&~tm
    if tm.sum()>9 and ba.any(): C=[c for c in C if not ((v:=perto(z[tm][:,:3],[c],20).mean())>.15 and v>2.5*perto(z[ba][:,:3],[c],20).mean())]   # cor da letra, não do fundo
    cob=(perto(z[:,:3],C,14)&op).mean() if C else 0
    al2=al.reshape(b[3]-b[1],b[2]-b[0]); dn=al2[3:-3,3:-3]
    q4=A[s_]; an4=np.zeros(q4.shape[:2],bool); an4[:2]=an4[-2:]=an4[:,:2]=an4[:,-2:]=True
    moldura=J is None or (np.abs(q4-J[s_]).max(2)<=16)[an4&((q4[...,3]>99)|(J[s_][...,3]>99))].mean()>.6; solto=len(an)>0 and (an[:,3]<=99).mean()>.8 and not moldura
    if solto: C=[]; al[:]=False; al|=~op
    if not solto and op.mean()>.85 and cob<.4 and dn.size and dn.mean()<.05 and t0 not in ('sem placa',):   # balão ou placa: a cor de dentro que encosta na moldura também é fundo
        z3=A[s_]; livre_=~(perto(z,[(*c,255) for c in C],20)&op).reshape(al2.shape)&(z3[...,3]>99); bo=np.pad(~livre_,1,constant_values=True); viz1=bo[:-2,1:-1]|bo[2:,1:-1]|bo[1:-1,:-2]|bo[1:-1,2:]; q=z3[livre_&dilata(viz1,1,1)][:,:3]
        if len(q):
            u,n=np.unique((q+8)//16*16,axis=0,return_counts=True); k=u[n.argmax()]; g=np.abs(z[:,:3]-k).max(1)<=12
            if (g&op).sum()>=.25*len(z): C.append(z[g&op][:,:3].mean(0)); LOG['cor de dentro']+=1; PLACA.append(b); plc=[C[-1]]
    m=T[s_].copy()
    if solto: m=q4[...,3]>99
    if m.mean()>.75 and C and not igual: m[:]=True; LOG['refeito']+=1
    if C:
        m2=m&~perto(A[s_][...,:3].reshape(-1,3),C,14).reshape(m.shape)
        if m2.sum()>=.12*m.sum(): m=m2
    T[s_]=m; fz_=perto(A[s_][...,:3].reshape(-1,3),C,20).reshape(m.shape)|(A[s_][...,3]<=99); nf=~fz_; m=nf if (C or solto) and not plc and nf.mean()<.97 and .6*m.sum()<=nf.sum()<=2*m.sum() else m; EX[0][s_]=m; EX[1][s_]=fz_; e=estilo(A[s_],bg[s_],m,fz_)
    if not e: return
    tc=[np.array(v,float) for v in ([e['cont']] if e['cont'] and not perto(np.array([e['cont']]),plc,26)[0] else [])+(list(e['grad'].values()) if e['grad'] else [e['cor']])]
    tz=[np.array(v,float) for v in ([e['cont']] if e['cont'] else [])+(list(e['grad'].values()) if e['grad'] else [e['cor']])]
    if DEP: print(b,'C',[tuple(np.round(c).astype(int).tolist()) for c in C],'tc',[tuple(v.astype(int).tolist()) for v in tc][:3],'cont',e['cont'],'alc',al.mean(),'m',m.mean(),'igual',igual)
    P=[p for p,f in P if all(np.abs(p-k).max()>26 for k in tc)]+C
    R=A[y0:y1,x0:x1]; z=R.reshape(-1,4); ok=perto(z[:,:3],[p for p in P if all(np.abs(p-k).max()>26 for k in tc)],20)&(z[:,3]>99)
    q=np.zeros((H,W),bool); q[s_]=al.reshape(m.shape); q=q[y0:y1,x0:x1].reshape(-1); ok|=q&(z[:,3]>99); ok|=perto(z[:,:3],plc,20)&(z[:,3]>99)
    
    if len(an) and (an[:,3]<=99).mean()>.15: ok|=z[:,3]<=99
    ok=ok.reshape(R.shape[:2])
    if igual: ok&=np.abs(A[y0:y1,x0:x1]-J[y0:y1,x0:x1]).max(2)<=20
    d=~ok; vz=np.zeros(ok.shape,bool); n5=perto(z[:,:3],P,6).reshape(ok.shape)&(R[...,3]>99); n5|=R[...,3]<=2
    d|=dilata(d,1,1)&~n5
    if igual:   # o que é igual ao japonês e está longe do texto fica como está (ícones ao lado)
        lon=~dilata(T[y0:y1,x0:x1],3,3); d&=~(lon&~perto(z[:,:3],tc,40).reshape(ok.shape))
    if d.mean()>.93 and len(P)==0 and (an[:,3]<=99).sum()<.5*len(an): LOG['fundo desconhecido']+=1; return
    fr=A.copy(); D=np.zeros((H,W),bool); D[y0:y1,x0:x1]=d
    for c in cx: 
        q=np.zeros((H,W),bool); q[max(0,c[1]-1):c[3]+1,max(0,c[0]-1):c[2]+1]=True; q[y0:y1,x0:x1]=False; D|=q&T
    from uln import viz
    c=[viz(fr[Y0:Y1,X0:X1],D[Y0:Y1,X0:X1],ax,r) for ax in(1,0) for r in(False,True)]; V=np.stack([v for v,_ in c]); S=np.stack([s_ for _,s_ in c]).astype(float); ig=np.zeros(S.shape)
    for p in range(4):
        for q in range(4):
            if p!=q: ig[p]+=(np.abs(V[p]-V[q]).max(2)<=16)&(S[q]<9000)
    ig[0]+=.5*(np.abs(V[0]-V[1]).max(2)<=16); ig[1]+=.5*(np.abs(V[0]-V[1]).max(2)<=16)
    nota=ig*1000-S-np.array([0,0,3,3])[:,None,None]; nota[S>9000]=-1e9; k=nota.argmax(0); N=np.take_along_axis(V,k[None,...,None],0)[0]; i0,j0=y0-Y0,x0-X0; N=N[i0:i0+y1-y0,j0:j0+x1-x0]
    bg[y0:y1,x0:x1]=np.where(d[...,None],N,A[y0:y1,x0:x1]); T[y0:y1,x0:x1]=d&(np.abs(A[y0:y1,x0:x1]-N).max(2)>20)
    # placa lisa na horizontal: cada linha tem a mesma cor dos dois lados do texto
    out=np.zeros((H,W),bool)
    for c in cx: out[c[1]:c[3],c[0]:c[2]]=True
    F=np.zeros((y1-y0,4)); n_=dn_=so1=0
    for y in range(y0,y1):
        def lado(a_,b_,fora_):   # cor da placa ao lado do texto nesta linha
            q=[x for x in range(a_,b_) if not out[y,x]]
            if len(q)>=4:
                v=np.median(A[y,q],0); return v if v[3]>99 and (np.abs(A[y,q]-v).max(1)<=14).mean()>=.6 else None
            return A[y,fora_].astype(float) if A[y,fora_,3]>99 and (not out[y,fora_] or b[0]<=fora_<b[2]) and min(b[0],W-b[2])<8 else None
        u,v=lado(max(0,b[0]-8),max(0,b[0]-1),max(0,b[0]-8)),lado(min(W,b[2]+1),min(W,b[2]+8),min(W-1,b[2]+7))
        if u is None and v is not None: u=v; so1+=1
        elif v is None and u is not None: v=u; so1+=1
        if u is not None and np.abs(u-v).max()<=14: F[y-y0]=(u+v)/2; n_+=1; dn_+=(np.abs(A[y,b[0]:b[2]]-F[y-y0]).max(1)<=16).mean()>=.05
    if DEP: print('placa',b,n_,dn_,y1-y0)
    if b in FX:   # coluna indicada à mão: cada linha tem a cor dela
        y0,y1,x0,x1=b[1],b[3],b[0],b[2]; F=A[y0:y1,FX[b]].astype(float) if isinstance(FX[b],int) else FX[b] if isinstance(FX[b],np.ndarray) else np.tile(np.array([*FX[b],255.][:4],float),(y1-y0,1)); n_=dn_=H
    if n_>=.8*(y1-y0) and dn_>=(.6 if so1>.3*n_ else .3)*n_:
        LOG['placa lisa']+=1
        while b in PLACA: PLACA.remove(b)
        for y in range(y0,y1):
            if 1:
                if b not in FX and not F[y-y0,3]: F[y-y0]=F[min((k for k in range(len(F)) if F[k,3]),key=lambda k:abs(k-y+y0))]
                bg[y,x0:x1]=F[y-y0]; T[y,x0:x1]=np.abs(A[y,x0:x1]-F[y-y0]).max(1)>20
        fz_=np.abs(A[s_]-bg[s_]).max(2)<=20; EX[0][s_]=T[s_]; EX[1][s_]=fz_
def larg_livre(b,bg,T,ocup,W,lim=None):
    """até onde a linha pode crescer: mesmo fundo, sem outro texto"""
    x0,y0,x1,y1=b
    def anda(x,p):
        ref=bg[y0:y1,x0 if p<0 else x1-1]; n=0
        while 0<=(z:=x-1 if p<0 else x)<W:
            if ocup[y0:y1,z].any() or np.where((bg[y0:y1,z,3:]<=8)&(ref[:,3:]<=8),0,np.abs(bg[y0:y1,z]-ref)).max()>30: break
            x+=p
        return x
    return anda(x0,-1),anda(x1,1)
LIMC=1.05; PROP={2083,2084,2085,1060,1061}; GEM={}; FORC={1045:3225,1096:3673,1031:3301,1035:3309}; BT=set(); FX={}; EX=[None,None]; JPN=[None]; DEP=False; SUAVE=[False]; TZ=[None]; EST=[None,[]]
def faixas(a,bg,m,fz=None):
    """linhas de texto dentro da máscara: [(ini,fim)] (só as de altura parecida)"""
    e=estilo(a,bg,m,fz); H=len(m)
    if not e or H<18: return [(0,H)]
    F=m&(perto(a[...,:3].reshape(-1,3).astype(float),[np.array(v) for v in (list(e['grad'].values()) if e['grad'] else [e['cor']])],45).reshape(m.shape)); p=F.sum(1); on=p>max(0,.04*p.max()); z=np.flatnonzero(np.diff(np.concatenate(([0],on.astype(int),[0])))); g=[(int(u),int(v)) for u,v in zip(z[::2],z[1::2])]
    if not g: return [(0,H)]
    mx=max(v-u for u,v in g); g=[(u,v) for u,v in g if v-u>=max(6,.55*mx)]
    if len(g)<2: return [(0,H)]
    r=[0]+[(g[k][1]+g[k+1][0])//2 for k in range(len(g)-1)]+[H]; return [(r[k],r[k+1]) for k in range(len(g))]
def iguala(E):
    """linhas da mesma imagem com letra quase igual ficam com a mesma altura e espessura"""
    r=[dict(e) if e else None for e in E]; feito=set()
    for i,e in enumerate(E):
        if not e or i in feito: continue
        g=[k for k,f in enumerate(E) if f and k not in feito and abs(f['cap']-e['cap'])<=max(1,.36*e['cap']) and bool(f['cont'])==bool(e['cont']) and np.abs(np.array(f['cor'])-np.array(e['cor'])).max()<=60]; feito|=set(g)
        c=sorted(E[k]['cap'] for k in g)[min(len(g)-1,int(len(g)*.65))]; tr=float(np.median([E[k]['traco'] for k in g])); aa=np.mean([E[k]['aa'] for k in g])>=.5; es=int(np.median([E[k]['esp'] for k in g]))
        for k in g: r[k].update(cap=c,traco=tr,aa=aa,esp=es)
    por=collections.defaultdict(list)
    for e in r:
        if e and e.get('t'): por[e['t']].append(e)
    for v in por.values():   # a mesma palavra em botões de cores diferentes: mesma altura
        c=min(e['cap'] for e in v)
        if len(v)>1 and max(e['cap'] for e in v)<=2*c:
            tr=min(e['traco'] for e in v)
            for e in v:
                if e['cap']>c: e['base']-=(e['cap']-c)//2; e['cap']=c; e['traco']=max(tr,min(e['traco'],tr*1.6))
    return r
def escreve(im,bg,a,T,b,t,op,ocup,irmas):
    """desenha t no lugar do texto da caixa b"""
    x0,y0,x1,y1=b; H,W=T.shape; fo_={}
    if t.startswith('{'):
        z_,t=t[1:].split('}',1); fo_=dict(v.split('=') for v in z_.split(',')); hx=lambda v:None if v in('-','0') else tuple(int(v[k:k+2],16) for k in (0,2,4)); fo_={k:hx(v) if k in ('cor','cont','halo','px','fd','deg') else v if k=='alin' or v[0] in 'minjg' else 0 if v=='a' else float(v) if k=='traco' else int(v) for k,v in fo_.items()}
    if 'px' in fo_:
        m=pixels(t) if '/' not in t else np.concatenate([np.pad(pixels(k),((0,1),(0,5-pixels(k).shape[1]))) for k in t.split('/')]); y=y0+(y1-y0-m.shape[0])//2; x=x0+(x1-x0-m.shape[1])//2; im[y0:y1,x0:x1]=bg[y0:y1,x0:x1]; im[y:y+m.shape[0],x:x+m.shape[1]][m]=[*fo_['px'],255]; return
    if t.startswith('_'):
        q=corta(T[y0:y1,x0:x1],2,1,y0); y0=q[1][0]; return escreve(im,bg,a,T,(x0,y0,x1,y1),t[1:],op,ocup,irmas)
    if '|' in t:
        ls=t.split('|'); q=corta(T[y0:y1,x0:x1],len(ls),1,y0); cs=[]
        for (u,v),s in zip(q,ls):
            xs=np.flatnonzero(T[u:v,x0:x1].any(0)); cs.append((x0+int(xs[0]),u,x0+int(xs[-1])+1,v) if len(xs) else (x0,u,x1,v))
        for c,s in zip(cs,ls): escreve(im,bg,a,T,c,s,op,ocup,cs)
        return
    if '&' in t:
        cs=t.split('&'); q=corta(T[y0:y1,x0:x1],len(cs),0,x0)
        for (u,v),s in zip(q,cs):
            if s!='=': escreve(im,bg,a,T,(u,y0,v,y1),s,op,ocup,[])
        return
    if t=='=': return
    if t=='#': im[y0:y1,x0:x1]=bg[y0:y1,x0:x1]; return
    if t.startswith('~'):   # botão redondo à esquerda: fica
        g=[v for v in vaos(T[y0:y1,x0:x1].any(0)) if v[0]>=.6*(y1-y0)]
        if g: x0+=g[0][1]
        t=t[1:]
    m=T[y0:y1,x0:x1]
    if not m.any(): LOG['caixa sem texto']+=1; return
    im[max(0,y0-1):y1+1,max(0,x0-1):x1+1]=np.where(dilata(T,1,1)[max(0,y0-1):y1+1,max(0,x0-1):x1+1,None],bg[max(0,y0-1):y1+1,max(0,x0-1):x1+1],im[max(0,y0-1):y1+1,max(0,x0-1):x1+1])
    m0=m&TZ[0](y0,y1,x0,x1) if TZ[0] else m; so=m0.sum()>=.5*m.sum() and m0.any()   # o que mudou do japonês para o espanhol
    ys=np.flatnonzero((m0 if so else m).any(1)); dy=int(ys[0]); y0,y1=y0+dy,y0+int(ys[-1])+1; m=(m0 if so else m)[dy:dy+y1-y0]
    mm=EX[0][y0:y1,x0:x1]; mm=mm if mm.sum()>=.3*m.sum() else m; fz=EX[1][y0:y1,x0:x1]
    uma=len(faixas(a[y0:y1,x0:x1],bg[y0:y1,x0:x1],mm,fz))
    if uma>1 and ' ' in t and op!='inteiro':
        fx=faixas(a[y0:y1,x0:x1],bg[y0:y1,x0:x1],mm,fz); u,v=max(fx,key=lambda f:m[f[0]:f[1]].sum()); e=estilo(a[y0+u:y0+v,x0:x1],bg[y0+u:y0+v,x0:x1],mm[u:v],fz[u:v])
        if e and mascara(t,10**6,e['cap'],(fontes(e)[0],)).width>x1-x0:   # não cabe numa linha só: reparte como o original
            w_=t.split(' '); n_=min(uma,len(w_)); import itertools
            ls=min((['|'.join(' '.join(w_[p:q]) for p,q in zip((0,)+c,c+(len(w_),))) for c in itertools.combinations(range(1,len(w_)),n_-1)]),key=lambda z:max(map(len,z.split('|')))); return escreve(im,bg,a,T,(x0,y0,x1,y1),ls,op,ocup,irmas)
    if uma>1:
        fx=faixas(a[y0:y1,x0:x1],bg[y0:y1,x0:x1],mm,fz); u,v=max(fx,key=lambda f:m[f[0]:f[1]].sum()); e=estilo(a[y0+u:y0+v,x0:x1],bg[y0+u:y0+v,x0:x1],mm[u:v],fz[u:v])
        if e:
            e['base']=round((y1-y0+e['cap'])/2)
            if e['grad']: q=sorted(e['grad']); y_=e['base']-e['cap']; o=min(q); e['grad']={k-o+y_:c for k,c in e['grad'].items()}
    else: e=estilo(a[y0:y1,x0:x1],bg[y0:y1,x0:x1],mm,fz)
    def fo2_(e):
        if fo_ and e:
            e=dict(e); e.update({k:v for k,v in fo_.items() if k not in ('alin','cap','base','fx','fd','deg','ln')})
            if 'cor' in fo_: e['grad']=None
            if 'deg' in fo_:   # degradê: em cada linha, a cor mais distante do contorno
                e['cont']=fo_['deg']; e['halo']=None; e['aa']=True; g_={}
                for y in range(y0,y1):
                    v=a[y,x0:x1]; v=v[v[:,3]>200][:,:3].astype(float)
                    if len(v)<3: continue
                    z=np.abs(v-np.array(fo_['deg'],float)).sum(1)
                    if z.max()>90: g_[y-y0]=np.median(v[z>=.86*z.max()],0)
                e['grad']={k:tuple(int(q) for q in v) for k,v in g_.items()} or None; e['cor']=e['grad'][max(e['grad'])] if e['grad'] else e['cor']; e.setdefault('esp',1); e['esp']=max(1,e['esp'])
            if 'traco' in fo_ and fo_['traco']<=1.6: e['aa']=False
            if 'cap' in fo_: e['base']+=(fo_['cap']-e['cap'])//2; e['cap']=fo_['cap']
            if 'base' in fo_: e['base']=fo_['base']
        return e
    if e and b in BT:   # botões do 3: letra fina clara com contorno
        q=a[y0:y1,x0:x1,:3].astype(float); g=np.abs(q-bg[y0:y1,x0:x1,:3]).max(2)>18
        if g.sum()>20:
            v=q[g]; l=v.sum(1); fi=np.median(v[l>=np.percentile(l,82)],0); r=v[np.abs(v-fi).max(1)>40]
            if len(r)>.2*len(v) and fi.sum()>np.median(bg[y0:y1,x0:x1,:3].reshape(-1,3).sum(1))-20: l=r.sum(1); e.update(cor=tuple(int(k) for k in fi),grad=None,halo=None,cont=tuple(int(k) for k in np.median(r[l<=np.percentile(l,60)],0)),esp=1,aa=False,traco=1.2)
    e=fo2_(e)
    if e: e['t']=t
    if EST[0] is None: EST[1].append(e)
    else:
        k=EST[0].pop(0)
        if k: e=fo2_(dict(k))
    if not e: LOG['sem estilo']+=1; return
    if e['grad']: e['grad']={k+y0:v for k,v in e['grad'].items()}
    if t is None: return
    oc=ocup.copy(); oc[y0-1 if y0 else 0:y1+1,max(0,x0-1):x1+1]=False; l0,l1=larg_livre((x0,y0,x1,y1),bg,T,oc,W)
    if (bg[y0:y1,x0:x1,3]<=99).mean()>.8:   # desenho solto: só até onde ia o texto japonês (o recorte do jogo pode acabar ali)
        jl,jr=x0,x1; A_=a
        if JPN[0] is not None:
            op_=(a[y0:y1,:,3]>99).any(0); op_[max(0,x0-1):x1+1]=False; q_=np.flatnonzero(op_); ea=max([int(v) for v in q_ if v<x0],default=-1); da=min([int(v) for v in q_ if v>=x1],default=W); ea=0 if ea<0 else (ea+x0)//2+1; da=W if da==W else (da+x1)//2
            q_=np.flatnonzero((JPN[0][y0:y1,ea:da,3]>99).any(0)); jl,jr=(ea+int(q_[0]),ea+int(q_[-1])+1) if len(q_) else (x0,x1)
        l0=max(l0,min(x0-1,jl-1)); l1=min(l1,max(x1+1,jr+1))
    for p in PLACA:
        if p[0]<=x0 and p[2]>=x1 and p[1]<=y0 and p[3]>=y1: l0,l1=max(l0,p[0]+2),min(l1,p[2]-2)
    fo=1 if l0>0 or bg[y0:y1,0,3].max()<99 else 0
    esq=x0-l0; dirt=l1-x1; alin='c'; ir=[c for c in irmas if c!=b and abs((c[2]-c[0])-(x1-x0))>6 and abs(c[1]-y0)<90]
    ne=sum(abs(c[0]-x0)<=1 for c in ir); nd=sum(abs(c[2]-x1)<=1 for c in ir); nc=sum(abs(c[0]+c[2]-x0-x1)<=5 for c in ir); solto=(bg[y0:y1,x0:x1,3]<=99).mean()>.8
    if max(ne,nd,nc)>0: alin='c' if nc>=max(ne,nd) else 'e' if ne>=nd else 'd'
    elif solto: alin='c'
    elif esq<=5 and dirt>=14: alin='e'
    elif dirt<=5 and esq>=14 and esq>3*dirt: alin='d'
    alin=fo_.get('alin',alin)
    mg=min(3,max(1,min(esq,dirt))) if min(esq,dirt)>0 else 0
    if alin=='c': meio=(x0+x1)/2; w=2*min(meio-l0-(mg if l0>0 else 0),l1-(mg if l1<W else 0)-meio); w=max(w,x1-x0)
    elif alin=='e': w=l1-mg-x0
    else: w=x1-l0-mg
    w=min(w,l1-l0)-2*e['esp']; w=max(6,int(w)); mk,cap=compoe(t,w,e)
    base=y0+e['base']-(e['cap']-cap)//2; y=base-(cap//3+1+cap)
    x={'c':round((x0+x1-mk.width)/2),'e':x0+e['esp'],'d':x1-mk.width-e['esp']}[alin]
    if alin=='c': x=max(l0+e['esp'],min(x,l1-e['esp']-mk.width))
    cel=celula(a,x0,y0,x1,y1) if solto else None
    if cel:   # recorte do jogo: o texto não pode encostar no rótulo de cima nem no de baixo
        q_=np.flatnonzero((np.asarray(mk)>70).any(1)); q_=q_ if len(q_) else np.array([0]); cima=y+int(q_[0])-e['esp']; baixo=y+int(q_[-1])+1+e['esp']; dy=0
        if baixo>cel[1]: dy=-min(baixo-cel[1],max(0,cima-cel[0]))
        elif cima<cel[0]: dy=min(cel[0]-cima,max(0,cel[1]-baixo))
        if dy: LOG['célula: deslocado']+=1
        fora=max(cel[0]-cima-dy,baixo+dy-cel[1])
        if fora==1:
            ant=im.copy(); pinta(im,mk,x,y+dy,e); im[:cel[0]]=ant[:cel[0]]; im[cel[1]:]=ant[cel[1]:]; LOG['célula: aparado']+=1; return
        y+=dy
    pinta(im,mk,x,y,e)
def celula(a,x0,y0,x1,y1):
    H=a.shape[0]
    for d in (0,8):
        c0=(y0-d)//16*16+d; c1=c0+16
        if c0<0 or y1>c1 or c1>H: continue
        ok=True
        for A in (a,JPN[0]):
            if A is None: continue
            t=A[:,max(x0,0):x1,3]>99
            for c in (c0,c1):
                if 0<c<H and (t[c-1]&t[c]).any(): ok=False
        if ok: return c0,c1
    return None
CX=[]; APERT=[]; TB=[]; PLACA=[]
def sem_jp(a,js):
    """fundo quando não há a versão japonesa: dentro das caixas, prolonga as beiradas"""
    bg=a.copy(); T=np.zeros(a.shape[:2],bool); H,W=T.shape
    for b in js:
        x0,y0,x1,y1=max(0,b[0]-1),max(0,b[1]-1),min(W,b[2]+1),min(H,b[3]+1); e=a[y0:y1,max(0,x0-1)]; d=a[y0:y1,min(W-1,x1)]; t=a[max(0,y0-1),x0:x1]; p=a[min(H-1,y1),x0:x1]
        if np.abs(t-p).max(1).mean()<np.abs(e-d).max(1).mean()-2: bg[y0:y1,x0:x1]=np.linspace(0,1,y1-y0)[:,None,None]*(p-t)[None]+t[None]
        else: bg[y0:y1,x0:x1]=np.linspace(0,1,x1-x0)[None,:,None]*(d-e)[:,None]+e[:,None]
        T[y0:y1,x0:x1]=np.abs(a[y0:y1,x0:x1]-bg[y0:y1,x0:x1]).max(2)>28
    return bg,T
FIXO=('coluna','ícone','cor de dentro','refeito','fundo desconhecido')
def regioes(op):
    """caixas das ilhas de pixels opacos, com a parte cheia"""
    H,W=op.shape; lab=np.zeros((H,W),int); r=[]; pai=[0]
    def raiz(k):
        while pai[k]!=k: pai[k]=pai[pai[k]]; k=pai[k]
        return k
    ant=[]
    for y in range(H):
        z=np.flatnonzero(np.diff(np.concatenate(([0],op[y].astype(int),[0])))); at=[]
        for u,v in zip(z[::2],z[1::2]):
            k=0
            for a,b,l in ant:
                if a<v and b>u:
                    l=raiz(l)
                    if not k: k=l
                    elif k!=l: pai[l]=k
            if not k: k=len(pai); pai.append(k)
            at.append((u,v,k)); r.append((y,int(u),int(v),k))
        ant=at
    g={}
    for y,u,v,k in r:
        k=raiz(k); q=g.setdefault(k,[u,y,v,y+1,0]); q[0]=min(q[0],u); q[2]=max(q[2],v); q[3]=y+1; q[4]+=v-u
    return [(a,b,c,d,n/((c-a)*(d-b))) for a,b,c,d,n in g.values()]
def na_placa(b,rg):
    """recorta a caixa para dentro da moldura do botão em que ela está"""
    for p in rg:
        if p[4]>.86 and 14<=p[3]-p[1]<=40 and 26<=p[2]-p[0]<=170 and p[0]-2<=b[0] and p[1]-2<=b[1] and p[2]+2>=b[2] and p[3]+2>=b[3]:
            n=(max(b[0],p[0]+3),max(b[1],p[1]+3),min(b[2],p[2]-3),min(b[3],p[3]-4))
            if n!=tuple(b) and n[2]-n[0]>=10 and n[3]-n[1]>=8: LOG['recortada']+=1; return n
    return b
def coluna(A,b,nota=False,p=None):
    """coluna limpa da placa perto da caixa: em cada linha, a cor mais comum do botão (p) ou da caixa"""
    x0,y0,x1,y1=b; H,W=A.shape[:2]; q=A[y0:y1].astype(float); r=[]; e,d=(max(x0-3,p[0]+3),min(x1+12,p[2]-3)) if p else (max(0,x0-3),min(W,x1+3))
    for x in range(max(0,x0-3),min(W,x1+3)):
        c=q[:,x]
        if (c[:,3]<=99).any(): continue
        ig=(np.abs(q[:,e:d]-c[:,None]).max(2)<=14).mean(1); r.append((1-ig.mean()+1.5*np.maximum(0,.15-ig).mean()+np.abs(np.diff(c,axis=0)).sum()/6000,x))
    if p:   # prefere as colunas fora da palavra
        f=[v for v in r if not x0<=v[1]<x1 and p[0]+3<=v[1]<p[2]-3]; k=min(f) if f else (9,x0); return k if k[0]<min(r)[0]+.12 or not r else min(r)
    if nota: return min(r) if r else (1e9,x0)
    return min(r)[1] if r else x0
CB=[(k,f) for k,f in ((0x416294,0xFFFFFF),(0x416294,0xD5E6F6),(0x83B4FF,0xFFFFFF),(0x183973,0xACB4D5),(0xFFA441,0xFFFFFF),(0x200000,0xFFFFFF),(0x316229,0xFFFFFF),(0x183973,0xFFFFFF))]
def cor_botao(A,b,t):
    """texto dos botões: mesma cor de letra e de contorno do original"""
    if not t or t=='=' or t=='#' or '&' in t or '|' in t: return t
    pre=t[0] if t[0] in '<^~' else ''; r=t[len(pre):]; m=re.match(r'\{([^}]*)\}',r)
    if m and re.search(r'\b(cor|cont|px|deg|halo)=',m.group(1)): return t
    q=A[b[1]:b[3],b[0]:b[2]].reshape(-1,4).astype(int); q=q[q[:,3]>99][:,:3]; best=None
    if len(q)<60: return t
    for k,f in CB:
        c=lambda v:(np.abs(q-[v>>16,v>>8&255,v&255]).max(1)<=9).mean()
        n,l=c(k),c(f)
        if n>=.14 and l>=.09 and n+l>.3 and (best is None or n+l>best[0]): best=(n+l,k,f)
    if not best: return t
    o=f'cor={best[2]:06X},cont={best[1]:06X}'; LOG['cor de botão']+=1
    return pre+('{'+m.group(1)+','+o+'}'+r[m.end():] if m else '{'+o+'}'+r)
def faz(a):
    x,reg,js,todas=a; js=sorted(js,key=lambda j:(j[0][1],j[0][0])); LOG.clear(); APERT.clear(); PLACA.clear(); EST[:]=[None,[]]
    if x[1].endswith('_mpd_m01.tga'):
        import caneta; return caneta.desenha(arr(x,4).astype(np.uint8) if x[4] else np.load(L0+'caneta_es.npy'),[np.load(L0+'caneta_es.npy')]).tobytes(),{},[]
    if re.match(r'ie03_gmap_b_(map|name)',x[1]):
        import mapa_img; A=arr(x,3).copy(); return mapa_img.faz(A,arr(x,4) if x[4] else None,[(b,t) for b,t,_ in js if t],pinta,compoe,SUAVE).tobytes(),{},[]
    if x[4] is None: A=norm(arr(x,3)); bg,T=sem_jp(A,[j[0] for j in js]+todas)
    else:
        A,bg,T,_=processa(x,reg)
    A=arr(x,3).copy(); a_=A[...,3]; SUAVE[0]=x[2][2]!=2 and ((a_>20)&(a_<235)).sum()>.1*(a_>=235).sum(); Jp=arr(x,4) if x[4] else None; JPN[0]=Jp; bg=bg.astype(np.int16).copy(); T=T.copy(); T0=dilata(T,1,1)
    js=[(b,t,op) if (t and (t[0] in '<^' or '&' in t)) or op=='apaga' or (op=='exato' and not (t or '').startswith('~')) else (*icone(A,Jp,b,t,T),op) for b,t,op in js]; cx=[j[0] for j in js]; EX[:]=[T.copy(),np.zeros(T.shape,bool)]; EX[1][:]=(np.abs(A-bg).max(2)<=20)|(A[...,3]<=99)
    rg=regioes(A[...,3]>99); js=[(na_placa(b,rg) if op=='' else b,t,op) for b,t,op in js]; cx=[j[0] for j in js]
    js=[(b,cor_botao(A,b,t) if op in('','exato','estica') else t,op) for b,t,op in js]
    FX.clear(); FX.update({j[0]:coluna(A,j[0]) if m_.group(1)=='a' else int(m_.group(1)) for j in js if j[1] and (m_:=re.match(r'\{[^}]*\bfx=(\d+|a)',j[1]))}); FX.update({j[0]:tuple(int(m_.group(1)[k:k+2],16) for k in(0,2,4)) for j in js if j[1] and (m_:=re.match(r'\{[^}]*\bfd=(\w{6})',j[1]))}); FX.update({j[0]:(0,0,0,0) for j in js if j[1] and re.match(r'\{[^}]*\bfd=0[,}]',j[1])})
    for j in js:   # fx=i: apaga as letras claras (e o contorno, r pixels) por preenchimento
        m_=re.match(r'\{[^}]*\bfx=([in])(\d?)',j[1] or '')
        if m_:
            import cv2; x0,y0,x1,y1=j[0]; X0,Y0,X1,Y1=max(0,x0-8),max(0,y0-8),min(A.shape[1],x1+8),min(A.shape[0],y1+8); q=A[Y0:Y1,X0:X1].astype(np.uint8); l=q[...,:3].astype(float).mean(2); den=np.zeros(l.shape,bool); den[y0-Y0:y1-Y0,x0-X0:x1-X0]=True
            r_=int(m_.group(2) or 2); k=dilata(((l>.62*l[den].max()) if m_.group(1)=='i' else den&(l<.78*np.percentile(l[den],80)))&(q[...,3]>99),r_,r_); g=cv2.inpaint(q[...,:3].copy(),k.astype(np.uint8),4,cv2.INPAINT_TELEA); F=q.astype(float); F[...,:3]=np.where(k[...,None],g,q[...,:3]); FX[j[0]]=F[y0-Y0:y1-Y0,x0-X0:x1-X0]
    for j in js:   # fx=jN: coluna N da versão japonesa; fx=gCIMA-BAIXO@Y: duas cores, mudando na linha Y
        if j[1] and (m_:=re.match(r'\{[^}]*\bfx=j(\d+)',j[1])): FX[j[0]]=Jp[j[0][1]:j[0][3],int(m_.group(1))].astype(float)
        if j[1] and (m_:=re.match(r'\{[^}]*\bfx=g(\w{6})-(\w{6})@(\d+)',j[1])): FX[j[0]]=np.array([[*bytes.fromhex(m_.group(1) if y<int(m_.group(3)) else m_.group(2)),255] for y in range(j[0][1],j[0][3])],float)
    for j in js:   # fx=m: em cada linha, a mediana do que não é letra
        if j[1] and re.match(r'\{[^}]*\bfx=m',j[1]):
            x0,y0,x1,y1=j[0]; F=np.zeros((y1-y0,4)); x0,x1=max(0,x0-4),x1+4
            for y in range(y0,y1):
                q=A[y,x0:x1].astype(float); l=q[:,:3].mean(1); k=~dilata(T,2,2)[y,x0:x1]; k&=l>60; F[y-y0]=np.median(q[k],0) if k.sum()>=4 else np.nan
            for c in range(4):
                v=F[:,c]; n=np.isnan(v); 
                if n.any() and not n.all(): v[n]=np.interp(np.flatnonzero(n),np.flatnonzero(~n),v[~n])
            FX[j[0]]=F
    gr=collections.defaultdict(list); BT.clear()
    for b,t,op in js:   # botões: fundo pela coluna limpa ao lado da palavra; os da mesma fileira têm o mesmo fundo
        rp=next((p for p in rg if p[4]>.86 and 14<=p[3]-p[1]<=40 and 26<=p[2]-p[0]<=170 and p[0]<=b[0] and p[1]<=b[1] and p[2]>=b[2] and p[3]>=b[3]),None)
        if op=='' and b not in FX and rp: gr[rp[1],rp[3]].append((b,coluna(A,b,True,rp)))
    for v in gr.values():
        def nota_(b,x_): q=A[b[1]:b[3],b[0]:b[2]].astype(float); c=A[b[1]:b[3],x_].astype(float); g_=(np.abs(q-c[:,None]).max(2)<=14).mean(1); return 1-g_.mean()+1.5*np.maximum(0,.15-g_).mean()+np.abs(np.diff(c,axis=0)).sum()/6000
        dentro=lambda x_:.25*any(q_[0]<=x_<q_[2] for q_,_ in v)
        for b,n_ in v:
            m_=min((nota_(b,k[1])+dentro(k[1]),k[1]) for _,k in v if k[0]<9)if n_[0]<9 or len(v)>1 and any(k[0]<9 for _,k in v) else n_
            if m_[0]<LIMC: FX[b]=m_[1]; LOG['coluna']+=1; BT.update([b] if x[1].startswith('ie03') else [])
    for b in [j[0] for j in js]: limpa(A,Jp,bg,T,b,[j[0] for j in js if j[0]!=b])
    for b,t,_ in js:   # ln=Y: refaz a linha tracejada (3 cheios, 2 vazios)
        if t and (m_:=re.match(r'\{[^}]*\bln=(\d+)',t)):
            for q_ in range(b[0],b[2]):
                if (q_-178)%5<3: bg[int(m_.group(1)),q_]=(255,148,0,255)
    im=A.copy().astype(float); H,W=T.shape; TZ[0]=lambda a_,b_,c_,d_:T0[a_:b_,c_:d_]; ocup=np.zeros((H,W),bool)
    ocup|=T&(np.abs(A-bg).max(2)>20)
    # apaga tudo antes de escrever
    cx=[j[0] for j in js]
    im0=im.copy()
    for passada in (0,1):
        if passada: EST[0]=iguala(EST[1]); im=im0; k_=(dict(LOG),list(APERT)); LOG.clear(); LOG.update({k:v for k,v in k_[0].items() if k in FIXO}); APERT.clear()
        for b,t,op in js:
            try:
                if op=='estica':   # cresce até a palavra inteira
                    x0,y0,x1,y1=b; p=T[y0:y1].any(0); 
                    while x0>0 and p[max(0,x0-10):x0].any(): x0=max(0,x0-10)+int(np.flatnonzero(p[max(0,x0-10):x0])[0])
                    while x1<W and p[x1:x1+10].any(): x1=x1+int(np.flatnonzero(p[x1:x1+10])[-1])+1
                    b=(x0,y0,x1,y1)
                if t and t[0] in '<^':
                    s=t[0]; x0,y0,x1,y1=b; g=(lambda z:z[:,::-1]) if s=='<' else (lambda z:np.rot90(z,1)) ; v=(lambda z:z[:,::-1]) if s=='<' else (lambda z:np.rot90(z,-1))
                    TZ[0]=lambda a_,b_,c_,d_,z=g(T0):z[a_:b_,c_:d_]
                    if s=='<': nb=(W-x1,y0,W-x0,y1)
                    else: nb=(y0,W-x1,y1,W-x0)
                    ex=list(EX); EX[:]=[g(z) for z in ex]; jp_=JPN[0]; JPN[0]=None if jp_ is None else g(jp_); q=g(im).copy(); escreve(q,g(bg),g(A),g(T),nb,t[1:],'',g(ocup),[]); im=v(q).copy(); EX[:]=ex; JPN[0]=jp_; TZ[0]=lambda a_,b_,c_,d_:T0[a_:b_,c_:d_]
                elif isinstance(op,tuple):
                    x0,y0,x1,y1=b; wb=next((c for c,tt,o in js if o=='apaga' and abs(c[1]-y0)<200),None); lw=x1-x0+(wb[2]-wb[0] if wb else 0); q=np.concatenate([im,np.repeat(im[:,-1:],lw,1)],1); z=lambda k:np.concatenate([k,np.repeat(k[:,-1:],lw,1)],1)
                    e=estilo(A[y0:y1,x0:x1],bg[y0:y1,x0:x1],T[y0:y1,x0:x1]); im[y0:y1,x0:x1]=bg[y0:y1,x0:x1]; mk=mascara(t,lw,e['cap'],fontes(e)); c0=(lw-mk.width)//2; q=im[:, :].copy(); m1=mk.crop((0,0,max(1,x1-x0-c0),mk.height)); pinta(q,m1,x0+c0,y0+e['base']-(e['cap']//3+1+e['cap']),e); im=q
                    if wb: X0,Y0,X1,Y1=wb; im[Y0:Y1,X0:X1]=bg[Y0:Y1,X0:X1]; q=im.copy(); m2=mk.crop((x1-x0-c0,0,mk.width,mk.height)); pinta(q,m2,X0,Y0+e['base']-(e['cap']//3+1+e['cap']),e); im=q
                elif op=='apaga': pass
                else: escreve(im,bg.astype(float),A,T,b,t,op,ocup,[c for c in cx if c!=b])
            except Exception as ex:
                import traceback; TB.append(traceback.format_exc())
                LOG['erro '+type(ex).__name__+' '+str(ex)[:60]]+=1
    im=np.clip(im,0,255).round().astype(np.uint8); import limpa_restos; im=limpa_restos.limpa(np.frombuffer(x[3],np.uint8).reshape(im.shape),im)[0]; return im.tobytes(),dict(LOG),list(APERT)
def tudo(filtro=None):
    from concurrent.futures import ProcessPoolExecutor
    D,X,J,M=rotulos(); R=pickle.load(open(L0+'uir.pkl','rb')); K=[i for i in sorted(J,key=lambda i:(X[i][1],i)) if J[i] and not re.search(r"_cldn|_tt\d",X[i][1]) and (not filtro or re.search(filtro,X[i][1]))]
    with ProcessPoolExecutor(8) as p: r=list(p.map(faz,[(X[i],R[i],J[i],[]) for i in K],chunksize=8))
    tot=collections.Counter(); ap=[]
    for i,(b,l,q) in zip(K,r):
        for k,v in l.items(): tot[k]+=v
        ap+=[(X[i][1],*z) for z in q]
    return X,M,{i:b for i,(b,_,_) in zip(K,r)},tot,ap,J
def gera(fa,jp):
    from ie123kit.nucleo.graficos.texturas import iter_ctpk
    X,M,I,tot,ap,J=tudo(); print(dict(tot)); o={}
    for i,b in I.items():
        x=X[i]
        if b==x[3]: continue
        im=Image.frombytes('RGBA',x[2][:2],b)
        for p,n in x[7]: o[p,n]=im
    import logos
    for i in logos.IDS:
        x=X[i]; im=Image.fromarray(logos.xs(i,np.frombuffer(x[3],np.uint8).reshape(x[2][1],x[2][0],4)).clip(0,255).round().astype(np.uint8),'RGBA')
        for p,n in x[7]: assert (p,n) not in o,(i,p,n); o[p,n]=im
    import chaves
    from lanc_ver import img
    for i in (*chaves.IE1,*chaves.IE3):
        x=X[i]; E=np.frombuffer(x[3],np.uint8).reshape(x[2][1],x[2][0],4); k=x[7][0]
        r=chaves.ie1(i,E,np.asarray(o.get(k,Image.fromarray(E,'RGBA')))) if i<100 else chaves.ie3(i,E,None,np.asarray(img(next(t.blob for t in iter_ctpk(jp.read(k[0])) if t.nombre==k[1])).convert('RGBA')))
        for k in x[7]: o[k]=Image.fromarray(np.nan_to_num(r).clip(0,255).round().astype(np.uint8),'RGBA')
    por=collections.defaultdict(set); z={}
    for p,n in o: por[p].add(n)
    for p,ns in por.items():
        for t in iter_ctpk(fa.read(p)):
            if t.nombre in ns: z[p,t.nombre]=(t.blob,o[p,t.nombre])
    import img_extras
    z.update(img_extras.logos_extras(fa))
    return z
if __name__=='__main__':
    X,M,I,tot,ap,J=tudo(sys.argv[2] if len(sys.argv)>2 else None); print(len(I),'texturas',dict(tot),'manuais',sum(map(len,M.values()))); open(L0+'ui_apert.txt','w',encoding='utf8').write('\n'.join(map(str,ap)))
    ini=int(sys.argv[1]); f=ImageFont.truetype('arial.ttf',11); W,H=1900,1500; n=0; vis=set(); im=None
    def nova():
        global im,d,x,y,lh
        im=Image.new('RGB',(W,H),(75,85,110)); d=ImageDraw.Draw(im); x=y=lh=0
    nova()
    for i,b in I.items():
        if b in vis: continue
        vis.add(b); t=X[i]; a=Image.frombytes('RGBA',t[2][:2],t[3]); c=Image.frombytes('RGBA',t[2][:2],b); js=[j[0] for j in J[i]]; q=(max(0,min(u[0] for u in js)-30),max(0,min(u[1] for u in js)-4),min(a.width,max(u[2] for u in js)+30),min(a.height,max(u[3] for u in js)+4)); a=a.crop(q); c=c.crop(q); z=2 if a.width<=460 and a.height<=700 else 1; a=a.resize((a.width*z,a.height*z),0); c=c.resize(a.size,0)
        w=a.width*2+10; h=a.height+16
        if x+w>W: x=0; y+=lh; lh=0
        if y+h>H:
            im.save(L0+f'ui{n:02d}.png'); n+=1; nova()
        d.text((x,y),f'{i} {t[1][:-4]}',(255,255,0),f); im.paste(a,(x,y+13),a); im.paste(c,(x+a.width+3,y+13),c); x+=w; lh=max(lh,h)
    im.save(L0+f'ui{n:02d}.png'); print(n+1,'folhas')

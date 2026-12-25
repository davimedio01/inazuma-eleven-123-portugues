"""páginas de ajuda dos três jogos (texturas *_tt*): apaga os textos em espanhol dos painéis e escreve os de leg/ajuda.txt.
gera(fa,jp) para img_junta.py; python img_ajuda.py ver [i,i..] -> aj_*.png (espanhol | português)"""
import re,sys,functools,itertools
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import ajuda_let as LT
L0='work/shared/levantamento/'; RG='C:/Windows/Fonts/segoeui.ttf'; SBd='C:/Windows/Fonts/seguisb.ttf'; NG='C:/Windows/Fonts/ariblk.ttf'; AB='C:/Windows/Fonts/arialbd.ttf'
@functools.lru_cache(None)
def fo(f,n): return ImageFont.truetype(f,n)
def le():
    r={}
    for l in open(L0+'leg/ajuda.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        c=[x.strip() for x in l.split('|')]; 
        for i in c[0].split(','): r[int(i)]=c[1:]
    return r
def glossario(A):
    """quadros verdes do glossário: faixa do título, linha clara e corpo"""
    m=np.median(A[...,:3].astype(int)[:,10:310],1); m[:42]=0; m[236:]=0; v=(m[:,1]>=125)&(m[:,0]<150)&(m[:,1]-m[:,0]>40); o=[]; y=42
    while y<236:
        if not v[y]: y+=1; continue
        z=y
        while z<236 and (m[z,1]>=125): z+=1
        if z-y>24: o.append((7,y,312,z,'gramado'))
        y=z
    return o
def paineis(A):
    """caixas (x0,y0,x1,y1,tipo) dos painéis de texto, de cima para baixo"""
    a=A[...,:3].astype(int); r,g,b=a[...,0],a[...,1],a[...,2]; op=A[...,3]>99
    T={'claro':(abs(r-226)<12)&(abs(g-226)<12)&(b>240),
       'azul':(r>=24)&(r<=78)&(g>=62)&(g<=112)&(b>=84)&(b<=136)&(b-r>30)&(b-g>=8)&(b-g<=40),
       'verde':(r<=92)&(g>=84)&(g<=150)&(b>=52)&(b<=122)&(g-r>=44)&(g-b>=22)&(b-r>=4),
       'cinza':(abs(r-g)<16)&(abs(g-b)<16)&(r>=24)&(r<=104)}
    o=[]
    for t,m in T.items():
        m=(m&op).astype(np.uint8); m[:40]=0; m[:,320:]=0; m[240:]=0
        k=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,13),np.uint8)); k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((13,61),np.uint8))
        n,_,s,_=cv2.connectedComponentsWithStats(k,connectivity=4)
        for x,y,w,h,ar in s[1:]:
            y2=y+h; x2=x+w
            while y>41 and m[y-1,x+8:x2-8].mean()>.5: y-=1
            while y2<240 and m[y2,x+8:x2-8].mean()>.5: y2+=1
            while x>0 and m[y+6:y2-6,x-1].mean()>.6: x-=1
            while x2<320 and m[y+6:y2-6,x2].mean()>.6: x2+=1
            w,h=x2-x,y2-y; ar=max(ar,m[y:y2,x:x2].sum()) if ar>=.8*w*h or w*h<1.3*ar else ar
            if w>=100 and h>=16 and ar>=.8*w*h and m[y:y+h,x:x+w].mean()>=(.3 if t!='cinza' else .45): o.append((int(x),int(y),int(x+w),int(y+h),t))
    o=[p for p in o if not any(q is not p and q[0]<=p[0]+3 and q[1]<=p[1]+3 and q[2]>=p[2]-3 and q[3]>=p[3]-3 and (q[2]-q[0])*(q[3]-q[1])>(p[2]-p[0])*(p[3]-p[1]) for q in o)]
    return sorted(o,key=lambda p:(p[1],p[0]))
COR={'claro':((24,48,80),None),'azul':((206,238,255),(24,56,78)),'verde':((214,240,248),(12,60,40)),'gramado':((255,255,255),(30,96,20)),'cinza':((255,255,255),(24,24,24)),'marrom':((60,40,24),None),'amarelo':((255,236,70),(12,60,40)),'faixa':((255,244,220),None),'tira':((228,248,250),(8,48,36)),'tiraa':((255,222,30),(8,48,36)),'tirac':((120,228,232),(8,48,36))}
def mao(A,p):
    """caixa do ícone da mão (rosa) no canto do painel claro"""
    x0,y0,x1,y1=max(0,p[0]-6),max(0,p[1]-10),min(320,p[0]+46),min(240,p[1]+30); a=A[y0:y1,x0:x1,:3].astype(int); m=(a[...,0]>200)&(a[...,1]<120)&(a[...,2]>80)&(a[...,2]<180); ys,xs=np.nonzero(m)
    if len(xs): k=xs<xs.min()+17; ys,xs=ys[k],xs[k]
    return (x0+int(xs.min())-2,y0+int(ys.min())-6,x0+int(xs.max())+3,y0+int(ys.max())+3) if len(xs)>12 else None
def apaga(im,A,p,fica):
    """tira o texto do painel; fica = caixas que não mudam"""
    x0,y0,x1,y1,t=p; q=A[y0:y1,x0:x1,:3].astype(np.uint8); l=q.astype(int).mean(2); f=np.zeros(l.shape,bool)
    for a,b,c,d in fica: f[max(0,b-y0):max(0,d-y0),max(0,a-x0):max(0,c-x0)]=True
    if t[:4]=='tira': im[y0:y1,x0:x1,:3]=q[0]; return
    if t=='claro': m=(l<212)|(q.min(2)>246)
    elif t=='marrom': m=l<np.median(l)-14
    else: m=l>np.median(l)+(9 if t=='amarelo' else 22)
    bd=np.zeros(l.shape,bool); bd[:2]=bd[-2:]=True; bd[:,:2]=bd[:,-2:]=True
    m&=~bd; m&=~f; m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8),iterations=1 if t in('claro','gramado') else 3 if t in('amarelo','marrom') else 2)&(~bd).astype(np.uint8)&(~f).astype(np.uint8)
    if t in('claro','gramado'): g=q.copy(); cor=np.median(q[(l>220) if t=='claro' else (l<np.median(l)+8)],0); g[m>0]=cor
    elif t=='marrom':
        g=q.copy()
        for y in range(len(g)):
            k=l[y]>=np.percentile(l[y],70); g[y][~f[y]]=np.median(q[y][k],0)
    else: g=cv2.inpaint(q,m,3,cv2.INPAINT_TELEA)
    im[y0:y1,x0:x1,:3]=g
class Linha:
    """texto com pedaços copiados <x0,y0,x1,y1> e destaques *assim*"""
    def __init__(s,t,f,n,A):
        s.p=[]; F=fo(f,n)
        for u in re.split(r'(<[\d,]+>|\*[^*]+\*)',t):
            if not u: continue
            if u[0]=='<': c=tuple(map(int,u[1:-1].split(','))); s.p.append(('i',c,c[2]-c[0]+1))
            elif u[0]=='*' and u[-1]=='*' and len(u)>2: s.p.append(('d',u[1:-1],fo(SBd,n).getlength(u[1:-1])))
            else: s.p.append(('t',u,F.getlength(u)))
        s.w=sum(q[2] for q in s.p)
def quebra(t,f,n,larg,A,mx):
    """reparte em linhas parecidas que caibam na largura"""
    if '/' in t: 
        r=[re.sub(r'^ {2,}',lambda m:m.group(0),z) for z in re.split(r'/',t)]; r=[z if z.startswith('  ') else z.strip() for z in r]
        return r if len(r)<=mx and all(Linha(z,f,n,A).w<=larg for z in r) else None
    w=t.split(' '); L=lambda a,b:Linha(' '.join(w[a:b]),f,n,A).w
    for k in range(1,mx+1):
        # programação dinâmica: k linhas com a maior largura mínima possível
        m={0:(0,[])}
        for z in range(k):
            m2={}
            for a,(c,cs) in m.items():
                for b in range(a+1,len(w)+1):
                    v=L(a,b)
                    if v>larg: break
                    d=c+(larg-v)**2
                    if b not in m2 or d<m2[b][0]: m2[b]=(d,cs+[b])
            m=m2
        if len(w) in m:
            cs=[0]+m[len(w)][1]; return [' '.join(w[a:b]) for a,b in zip(cs,cs[1:])]
    return None
def poe(im,l,f,n,x,y,cor,som,A):
    """escreve uma linha com a linha de base em y"""
    for k,v,w in l.p:
        if k=='i':
            c=v; h=c[3]-c[1]; yy=y-round(n*.36)-h//2; q=A[c[1]:c[3],c[0]:c[2]]; im[yy:yy+h,round(x):round(x)+q.shape[1]]=q
        else:
            M=Image.new('L',(im.shape[1],im.shape[0])); ImageDraw.Draw(M).text((x,y),v,font=fo(SBd if k=='d' else f,n),fill=255,anchor='ls'); m=np.asarray(M).astype(float)/255; c=(232,40,40) if k=='d' and som is None else (255,190,60) if k=='d' else cor
            if som:
                s=np.zeros_like(m); s[1:,1:]=m[:-1,:-1]; im[...,:3]=np.where((s>0)[...,None],im[...,:3]*(1-.7*s[...,None])+np.array(som)*.7*s[...,None],im[...,:3])
            im[...,:3]=np.where((m>0)[...,None],im[...,:3]*(1-m[...,None])+np.array(c)*m[...,None],im[...,:3])
        x+=w
def texto(im,A,p,t,fica,n0=15,F=RG):
    x0,y0,x1,y1,tp=p; al='c'
    if t.startswith('{e}'): al='e'; t=t[3:]
    cor,som=COR[tp]; esq=x0+6; dir_=x1-6
    for a,b,c,d in fica:
        if c-a>18 or b>y0+12: esq=max(esq,c+4)
    alt=y1-y0-4
    for n in range(n0,8,-1):
        lh=round(n*1.28); mx=max(1,(alt+lh-n)//lh)
        ls=quebra(t,F,n,dir_-esq,A,mx)
        if ls: break
    else: print('NÃO COUBE',p,t); return
    # o ícone da mão só atrapalha as linhas que passam por ele
    H=lh*(len(ls)-1)+round(n*.72); y=y0+(y1-y0-H)//2+round(n*.72)
    if al=='e': e_=min(esq+max(0,(dir_-esq-max(Linha(z,F,n,A).w for z in ls))/2),esq+20)
    for k,z in enumerate(ls):
        l=Linha(z,F,n,A); b=y+k*lh; ee,dd=esq,dir_
        for a_,b_,c_,d_ in fica:
            if b-n*.75<d_ and b+n*.2>b_ and c_+3>ee and c_<(x0+x1)/2: ee=c_+3
        x=e_ if al=='e' else max(ee,min((x0+x1-l.w)/2 if (x0+x1-l.w)/2>=ee else ee+(dd-ee-l.w)/2,dd-l.w)) 
        if x+l.w>x1-1: x=max(ee,x1-2-l.w)
        poe(im,l,F,n,round(max(x,ee)),b,cor,som,A)
def gramado(im,A,p,t):
    """glossário: 'TÍTULO:texto' num quadro verde com uma linha separando"""
    x0,y0,x1,y1,_=p; a=A[...,:3].astype(int); c,_,d=t.partition(':'); m=np.median(a[y0:y1,10:310],1)
    ln=next(y for y in range(9,24) if np.percentile(a[y0+y,20:300,1],12)>=172); H=np.median(a[y0+2:y0+ln-1,300:308].reshape(-1,3),0); q=a[y0+ln+2:y1-3,12:308].reshape(-1,3); B=np.median(q[q[:,0]<90],0)
    im[y0-4:y0+2,11:306,:3]=A[y0-4:y0+2,306:307,:3]; im[y0+2:y0+ln,11:309,:3]=H; im[y0+ln:y0+ln+2,11:306,:3]=A[y0+ln:y0+ln+2,306:307,:3]; im[y0+ln+2:y1-2,11:309,:3]=B; im[y1-2:y1+1,11:306,:3]=A[y1-2:y1+1,306:307,:3]
    for x in (*range(x0-1,11),*range(309,x1+1)):     # letras que encostam na borda
        for y in range(y0+ln+3,y1-3):
            if a[y,x].min()>95: im[y,x,:3]=B
    poe(im,Linha(c,AB,13,A),AB,13,x0+13,y0+ln-3,(255,255,255),(24,80,16),A)
    alt=y1-y0-ln-4
    for n in range(14,8,-1):
        lh=round(n*1.2); mx=max(1,int((alt+lh-n*1.05)//lh)); ls=quebra(d,RG,n,x1-x0-12,A,mx)
        if ls: break
    else: print('NÃO COUBE',p,t); return
    h=lh*(len(ls)-1)+n; y=y0+ln+1+(alt-h)//2+round(n*.86)
    for k,z in enumerate(ls): poe(im,Linha(z,RG,n,A),RG,n,x0+6,y+k*lh,(255,255,255),(30,96,20),A)
def titulo(im,A,i,jogo,sub,tit,mod):
    """faixa do alto: subtítulo, título e o número da página (fica)"""
    if jogo==3: y0,y1=1,37; ini=0
    else: y0,y1=6,39; ini=6
    a=A[...,:3].astype(int)
    if jogo!=3:
        while y1>28 and not (np.median(a[y1-1,300:314,2])>150 and np.median(a[y1-1,300:314,0])<110): y1-=1
    op=slice(y0,y1)
    # número da página: último grupo claro à direita, separado por um vão
    cl=(a[op].min(2)>150) if jogo==3 else ((a[op][...,2]>200)&(a[op][...,0]>130)); cl[:14]=False
    c=cl[:,250:316].any(0); xs=np.flatnonzero(c); pg=316
    if len(xs) and xs[-1]>50:
        z=xs[-1]
        while z>0:
            if not c[max(0,z-4):z].any(): break
            z-=1
        w=xs[-1]-z
        if pagina(i): pg=250+max(0,xs[-1]-{1:36,2:32,3:28}[jogo])
        if i in (498,500): pg-=8
    if jogo==3: im[y0:y1,ini:pg,:3]=mod[y0:y1,ini:pg,:3]
    else:
        q=A[y0:y1,ini:pg,:3].astype(np.uint8); d=q.astype(int); m=(d.max(2)<70)|(d[...,0]>90)|((d[...,2]<150)); m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))
        for y in range(q.shape[0]):
            k=m[y]==0; q[y]=np.median(q[y][k],0) if k.sum()>6 else q[y-1] if y else (40,80,208)
        im[y0:y1,ini:pg,:3]=q
    e=ini; base=(y1-8+(2 if y1<37 else 0)) if jogo!=3 else 30
    if sub:
        n=13 if jogo==3 else 12
        while fo(RG,n).getlength(sub)>92 and n>10: n-=1
        poe(im,Linha(sub,RG,n,A),RG,n,(28 if jogo==3 else 9),base+(3 if jogo==3 else 1),(255,255,255) if jogo!=3 else (214,226,255),None if jogo==3 else (20,40,110),A); e=(28 if jogo==3 else 9)+fo(RG,n).getlength(sub)+5
    d=pg-4 if pg<316 else 312; E=4
    if tit=='StreetPass' and jogo==1: return
    n=22; f=fo(NG if jogo!=1 else NG,n*E); w=f.getlength(tit)/E+4
    while w*.74>d-e and n>15: n-=1; f=fo(NG,n*E); w=f.getlength(tit)/E+4
    asc=round(n*1.15); W=int(w+6); M=Image.new('L',(W*E,40*E)); S=M.copy(); ImageDraw.Draw(M).text((4*E,30*E),tit,font=f,fill=255,anchor='ls'); ImageDraw.Draw(S).text((4*E,30*E),tit,font=f,fill=255,anchor='ls',stroke_width=2*E,stroke_fill=255)
    lw=min(W,int(d-e)); M=np.asarray(M.resize((lw,40),Image.BOX)).astype(float)/255; S=np.asarray(S.resize((lw,40),Image.BOX)).astype(float)/255; S=np.clip(S*1.4,0,1)
    x=int(e+(d-e-lw)/2) if sub or pg<316 else (320-lw)//2; 
    if not sub and pg<316: x=max(ini,min((320-lw)//2,d-lw))
    y=base-30+(1 if jogo==3 else 0)
    for m,c in ((S,(0,0,0)),(M,(255,255,255))):
        a0=max(0,-y); v=im[y+a0:y+40,x:x+lw,:3]; mm=m[a0:a0+v.shape[0],:v.shape[1],None]; v[:]=v*(1-mm)+np.array(c)*mm
PG=set()
def pagina(i): return i not in SEM
SEM={42,44,46,48,50,52,54,56,58,60,62,64,66,67,68,69,70,72,73,74,75,77,78,79,81,82,83,84,85,87,112,114,116,118,101,476-0,493,497,501,502,503,528,530,531,885,887,888,897,2000,2029,2032,2034,2035,2070,2071,2076,2030-0}-{476,2030}
def capa(im,A,t,jogo,mod=None):
    """página GUIA"""
    im[...,:3]=A[...,:3]; y0,y1=(90,142) if jogo!=3 else (94,142); x0,x1=(100,222) if jogo!=3 else (96,218)
    q=A[y0:y1,x0:x1,:3].astype(np.uint8); d=q.astype(int); m=(d.min(2)>150)|(d.max(2)<70)|((d[...,1]>120)&(d[...,2]>180)&(d[...,0]<140) if jogo!=3 else False); m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)
    for y in range(q.shape[0]):
        k=m[y]==0; q[y][m[y]>0]=np.median(q[y][k],0) if k.sum()>6 else q[y-1][0]
    im[y0:y1,x0:x1,:3]=q; E=4; n=32; f=fo(NG,n*E); w=int(f.getlength(t)/E)+16; M=Image.new('L',(w*E,60*E)); z=(8*E,42*E); ls=[]
    for s,c in (((5,(90,214,255)),(3,(16,40,130)),(0,(255,255,255))) if jogo!=3 else ((3,(0,0,0)),(0,(255,255,255)))):
        K=M.copy(); ImageDraw.Draw(K).text(z,t,font=f,fill=255,anchor='ls',stroke_width=s*E,stroke_fill=255); ls.append((np.asarray(K.resize((w,60),Image.BOX)).astype(float)/255,c))
    x=(320-w)//2; y=(y0+y1)//2-31
    for m,c in ls: v=im[y:y+60,x:x+w,:3]; v[:]=v*(1-m[...,None])+np.array(c)*m[...,None]
def faz(i,A,t,mod,nome):
    jogo=3 if 'ie03' in nome else 2 if 'ie02' in nome else 1; im=A.astype(float).copy(); sub,tit=t[0],t[1]
    if tit.startswith('='): capa(im,A,tit[1:],jogo); return np.clip(im,0,255).round().astype(np.uint8),[],0
    if tit: titulo(im,A,i,jogo,sub,tit,mod)
    ps=manual(i) or (glossario(A) if 102<=i<=110 or 515<=i<=523 else paineis(A)); ts=t[2:]
    for p,x in zip(ps,ts):
        if x=='-': continue
        if p[4]=='faixa':
            q=im[p[1]:p[3],p[0]:p[2],:3]; q[:]=np.median(A[p[1]:p[3],8:24,:3].astype(float),1)[:,None]; n=19
            while fo(AB,n).getlength(x[3:])>p[2]-p[0]-8: n-=1
            M=Image.new('L',(im.shape[1],im.shape[0])); S=M.copy(); z=((p[0]+p[2])//2,p[3]-6); ImageDraw.Draw(S).text(z,x[3:],font=fo(AB,n),fill=255,anchor='ms',stroke_width=2,stroke_fill=255); ImageDraw.Draw(M).text(z,x[3:],font=fo(AB,n),fill=255,anchor='ms')
            for m,c in ((S,(70,40,16)),(M,COR['faixa'][0])): m=np.asarray(m).astype(float)[...,None]/255; im[...,:3]=im[...,:3]*(1-m)+np.array(c)*m
            continue
        if p[4]=='gramado': gramado(im,A,p,x); continue
        fica=[]
        if p[4] in ('claro','cinza'):
            m=mao(A,p)
            if m: fica.append(m)
        fica+=FICA.get(i,[]) if p[4]!='x' else []
        fica=[f for f in fica if f[0]<p[2] and f[2]>p[0] and f[1]<p[3] and f[3]>p[1]]
        apaga(im,A,p,fica); texto(im,A,p,x,fica,F=SBd if p[4][:4]=='tira' else RG)
    return np.clip(im,0,255).round().astype(np.uint8),ps,len(ts)
MAN={}; FICA={}
def ajustes():
    MAN.clear(); FICA.clear()
    for l in open(L0+'leg/ajuda_cx.txt',encoding='utf8'):   # "p ids x0,y0,x1,y1,tipo ..." painéis à mão; "f ids x0,y0,x1,y1 ..." o que fica
        c=l.split()
        if not c or c[0] not in 'pf': continue
        for i in c[1].split(','):
            for b in c[2:]:
                v=b.split(','); (MAN if c[0]=='p' else FICA).setdefault(int(i),[]).append(tuple(int(z) for z in v[:4])+((v[4],) if c[0]=='p' else ()))
def manual(i): return MAN.get(i)
def tudo(sel=None):
    import img_ui as U
    D,X,J,M=U.rotulos(); t=le(); ajustes(); mod=U.arr(X[2057],3).astype(np.uint8); r={}
    for i in t:
        if sel and i not in sel: continue
        A=U.arr(X[i],3).astype(np.uint8); o,ps,n=faz(i,A,t[i],mod,X[i][1])
        if len(ps)!=n: print(i,X[i][1],'painéis',len(ps),'textos',n,ps)
        o=LT.aplica(i,o)
        r[i]=(A,o,ps)
    return X,r
def gera(fa,jp):
    from ie123kit.nucleo.graficos.texturas import iter_ctpk
    X,r=tudo(); o={}; z={}; por={}
    for i,(A,b,_) in r.items():
        im=Image.fromarray(b,'RGBA')
        for p,n in X[i][7]: o[p,n]=im; por.setdefault(p,set()).add(n)
    for p,ns in por.items():
        for t in iter_ctpk(fa.read(p)):
            if t.nombre in ns: z[p,t.nombre]=(t.blob,o[p,t.nombre])
    return z
if __name__=='__main__':
    X,r=tudo(set(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 else None); K=list(r)
    for n in range(0,len(K),15):
        o=Image.new('RGB',(5*325,3*254),(60,0,60)); d=ImageDraw.Draw(o)
        for k,i in enumerate(K[n:n+15]): im=Image.fromarray(r[i][1],'RGBA').crop((0,0,320,240)); x,y=k%5*325,k//5*254; o.paste(im,(x,y+12),im); d.text((x,y),f'{i} {X[i][1]}',fill=(255,255,0))
        o.save(L0+f'ap{n//15:02d}.png')
    print(len(K))

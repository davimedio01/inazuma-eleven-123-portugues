"""linhas de texto das texturas de interface -> uln.pkl: {'L':[...], 'T':{i:[(caixa, nº único, região, livre)]}}
fundo(): textura espanhola sem o texto (onde ES e JP diferem, completa com a cor vizinha)"""
import pickle,hashlib,sys
import numpy as np
from PIL import Image
L0='work/shared/levantamento/'
def arr(x,k): return np.frombuffer(x[k],np.uint8).reshape(x[2][1],x[2][0],4).astype(np.int16)
def norm(a):
    a=a.copy(); a[a[...,3]<8]=0; return a
def dilata(m,dx,dy):
    m=m.copy()
    for _ in range(dx): n=m.copy(); n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]; m=n
    for _ in range(dy): n=m.copy(); n[1:]|=m[:-1]; n[:-1]|=m[1:]; m=n
    return m
def dif(a,b,t=20): return np.abs(a-b).max(2)>t
def viz(a,d,ax,rev):
    """valor do pixel fora de d mais próximo no eixo ax (sentido rev) e distância"""
    A=np.moveaxis(a,ax,0); D=np.moveaxis(d,ax,0)
    if rev: A=A[::-1]; D=D[::-1]
    v=np.zeros_like(A); s=np.full(D.shape,9999); cv=np.zeros(A.shape[1:],A.dtype); cs=np.full(D.shape[1:],9999)
    for k in range(A.shape[0]):
        ok=~D[k]; cv=np.where(ok[:,None],A[k],cv); cs=np.where(ok,0,cs+1); v[k]=cv; s[k]=np.minimum(cs,9999)
    if rev: v=v[::-1]; s=s[::-1]
    return np.moveaxis(v,0,ax),np.moveaxis(s,0,ax)
def fundo(a,j):
    d=dif(a,j) if j is not None else a[...,3]>8
    if j is None: return np.zeros_like(a),d
    d=dilata(d,1,1)
    c=[viz(a,d,ax,r) for ax in(1,0) for r in(False,True)]
    V=np.stack([v for v,_ in c]); S=np.stack([s for _,s in c]).astype(float)
    ig=np.zeros(S.shape)
    for p in range(4):
        for q in range(4):
            if p!=q: ig[p]+=(np.abs(V[p]-V[q]).max(2)<=16)&(S[q]<9000)
    nota=ig*1000-S-np.array([0,0,3,3])[:,None,None]; nota[S>9000]=-1e9
    k=nota.argmax(0); b=np.take_along_axis(V,k[None,...,None],0)[0]
    b=np.where(d[...,None],b,a); return b.astype(np.int16),d
def comps(m):
    """caixas dos componentes conexos (8) da máscara"""
    h,w=m.shape; pai=[]
    def ach(x):
        while pai[x]!=x: pai[x]=pai[pai[x]]; x=pai[x]
        return x
    ant=[]; R=[]
    for y in range(h):
        l=np.flatnonzero(np.diff(np.concatenate(([0],m[y].astype(np.int8),[0])))); at=[]
        for x0,x1 in zip(l[::2],l[1::2]):
            c=len(pai); pai.append(c); R.append([int(x0),y,int(x1),y+1])
            for (u0,u1,k) in ant:
                if u0<=x1 and u1>=x0:
                    r=ach(k); s=ach(c)
                    if r!=s: pai[s]=r
            at.append((x0,x1,c))
        ant=at
    B={}
    for c,b in enumerate(R):
        r=ach(c); q=B.get(r)
        if q: q[0]=min(q[0],b[0]); q[1]=min(q[1],b[1]); q[2]=max(q[2],b[2]); q[3]=max(q[3],b[3])
        else: B[r]=list(b)
    return list(B.values())
def linhas(T,bordas):
    """T: máscara do texto; bordas: x das divisões entre regiões [(x,y0,y1)]"""
    m=dilata(T,2,0)
    for x,y0,y1 in bordas:
        for z in (x-1,x):   # só separa onde a divisão passa por um vão
            if 0<=z<m.shape[1]:
                f=T[y0:y1,max(0,x-1):x+1]
                if not f.any(): m[y0:y1,z]=False
    C=[]
    for x0,y0,x1,y1 in comps(m):
        t=T[y0:y1,x0:x1]
        if not t.any(): continue
        ys=np.flatnonzero(t.any(1)); xs=np.flatnonzero(t.any(0)); C.append([x0+int(xs[0]),y0+int(ys[0]),x0+int(xs[-1])+1,y0+int(ys[-1])+1])
    # acentos, pingos e cedilhas: junta a peça baixinha à letra mais próxima acima ou abaixo
    C.sort(key=lambda c:c[3]-c[1]); D=[]; big=[c for c in C if c[3]-c[1]>=6]
    for c in C:
        h=c[3]-c[1]; best=None
        if h<=5 or (h<=9 and c[2]-c[0]<=9):
            for o in big:
                if o is c or o[3]-o[1]<=h*1.3 or min(o[2],c[2]+2)-max(o[0],c[0]-2)<=0: continue
                g=max(o[1]-c[3],c[1]-o[3]); lim=max(2,.22*(o[3]-o[1]))
                if g<=lim: 
                    n=max(g,0)+(0 if c[3]<=o[1]+3 else .5)
                    if best is None or n<best[0]: best=(n,o)
        if best: o=best[1]; o[0]=min(o[0],c[0]); o[1]=min(o[1],c[1]); o[2]=max(o[2],c[2]); o[3]=max(o[3],c[3])
        else: D.append(c)
    C=D
    mudou=True
    while mudou:
        mudou=False; C.sort()
        for p in range(len(C)):
            a=C[p]
            for q in range(len(C)):
                if p==q: continue
                b=C[q]
                if b[0]<a[0]: continue
                ha,hb=a[3]-a[1],b[3]-b[1]; ov=min(a[3],b[3])-max(a[1],b[1]); gap=b[0]-a[2]; H=max(ha,hb)
                if ov<.5*min(ha,hb): continue
                lim=.5*H if H<30 else .4*H
                if a[2]-a[0]<=1.1*ha and b[2]-b[0]<=1.1*hb: lim=1.2*H
                if gap<=lim and not any(a[2]<=x<=b[0] and y0<=max(a[1],b[1])+1 and y1>=min(a[3],b[3])-1 for x,y0,y1 in bordas):
                    C[p]=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]; del C[q]; mudou=True; break
            if mudou: break
    return [c for c in C if T[c[1]:c[3],c[0]:c[2]].sum()>=6]
def livre(b,T,c,reg):
    """até onde dá para escrever na horizontal: fundo igual ao da borda do texto e sem outro texto"""
    x0,y0,x1,y1=c; h,w=T.shape; lx0,lx1=(reg[0],reg[2]) if reg else (0,w)
    def anda(x,p,lim):
        ref=b[y0:y1,min(max(x if p<0 else x-1,0),w-1)]
        while x!=lim:
            z=x-1 if p<0 else x
            if T[y0:y1,z].any() and not(x0<=z<x1): break
            if np.abs(b[y0:y1,z]-ref).max()>24: break
            x+=p
        return x
    return anda(x0,-1,min(lx0,x0)),anda(x1,1,max(lx1,x1))
def processa(x,R):
    a=norm(arr(x,3)); j=norm(arr(x,4)) if x[4] else None; b,d=fundo(a,j); T=d&dif(a,b,28); h,w=T.shape
    R=[(max(0,p),max(0,q),min(w,r),min(h,s)) for p,q,r,s in R]
    bd=set()
    for p,q,r,s in R:
        for z in(p,r):
            if 0<z<w: bd.add((z,q,s))
    out=[]
    for c in linhas(T,sorted(bd)):
        F=[r for r in R if r[0]<=c[0]+1 and r[1]<=c[1]+2 and r[2]>=c[2]-1 and r[3]>=c[3]-2]
        reg=min(F,key=lambda r:(r[2]-r[0])*(r[3]-r[1])) if F else None
        out.append((tuple(c),reg,livre(b,T,c,reg)))
    return a,b,T,out
if __name__=='__main__':
    U=pickle.load(open(L0+'ui.pkl','rb')); R=pickle.load(open(L0+'uir.pkl','rb')); L=[]; N={}; S={}
    for i,r in R.items():
        x=U[i]
        if x[2][0]*x[2][1]>512*512+1: print('grande',i,x[1],x[2][:2])
        a,b,T,o=processa(x,r); s=[]
        for c,reg,lv in o:
            p=a[c[1]:c[3],c[0]:c[2]].astype(np.uint8); h=hashlib.md5(p.tobytes()+repr(p.shape).encode()).digest()
            if h not in N:
                N[h]=len(L); m=2; z=a[max(0,c[1]-m):c[3]+m,max(0,c[0]-m):c[2]+m].astype(np.uint8); L.append((z.tobytes(),(z.shape[1],z.shape[0]),i,c))
            s.append((c,N[h],reg,lv))
        S[i]=s
    pickle.dump({'P':L,'T':S},open(L0+'uln.pkl','wb')); print(len(L),'linhas únicas',sum(map(len,S.values())))

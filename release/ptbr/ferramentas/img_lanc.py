"""menu inicial da coletânea (menu/*.arc, passing.arc) em português, a partir de leg/lanc.txt. python img_lanc.py -> lan_*.png"""
import re,sys
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from lanc_ver import AR,img
from base import *; from ie123kit.nucleo.graficos.texturas import iter_ctpk
F_='C:/Windows/Fonts/'; AB=F_+'arialbd.ttf'; SG=F_+'seguisb.ttf'; L0='work/shared/levantamento/'
def le():
    r={}; k=None
    for l in open(L0+'leg/lanc.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        if l[0]=='@': c=l[1:].split(); k=c[0]; r[k]=[c[1:],[]]
        else: r[k][1].append(l)
    for k,v in r.items():
        if v[0][0][0]=='=': r[k]=r[v[0][0][1:]]
    return r
def lum(a): return a[...,:3].astype(float).mean(2)
def linhas(m):
    p=m.any(1); y=0; o=[]
    while y<len(p):
        if not p[y]: y+=1; continue
        z=y
        while z<len(p) and p[z]: z+=1
        o.append([y,z]); y=z
    i=0
    while i<len(o):      # acentos e pingos soltos voltam para a linha deles
        if o[i][1]-o[i][0]<6:
            if i+1<len(o) and o[i+1][0]-o[i][1]<=3: o[i+1][0]=o[i][0]; o.pop(i); continue
            if i and o[i][0]-o[i-1][1]<=3: o[i-1][1]=o[i][1]; o.pop(i); continue
            o.pop(i); continue
        i+=1
    return o
def mede(t,f,n): return ImageFont.truetype(f,n).getlength(t.replace('~',''))
def tinta(t,f,n,w,E=4):
    """máscaras (texto, destaque) em E vezes, com largura w final"""
    fo=ImageFont.truetype(f,n*E); W=int(fo.getlength(t.replace('~','')))+8*E; a=Image.new('L',(W,2*n*E)); b=a.copy(); x=4*E
    for i,u in enumerate(t.split('~')): ImageDraw.Draw(b if i%2 else a).text((x,round(1.4*n*E)),u,font=fo,fill=255,anchor='ls'); x+=fo.getlength(u)
    return [np.asarray(v.resize((round(w)+8,2*n),Image.BOX)).astype(float)/255 for v in(a,b)]
def mistura(im,x,y,m,cor):
    """pinta a máscara com cor, cuidando do alfa"""
    H,W=im.shape[:2]; y0,x0=max(0,-y),max(0,-x); m=m[y0:H-y,x0:W-x]; v=im[max(0,y):max(0,y)+m.shape[0],max(0,x):max(0,x)+m.shape[1]]
    a=v[...,3]/255; r=m+a*(1-m); k=r>0
    for c in range(3): v[...,c][k]=((cor[c]*m+v[...,c]*a*(1-m))[k]/r[k])
    v[...,3]=r*255
def borda(m,r): return np.clip(cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))),(3,3),.5)*1.15,0,1)
def escreve(im,t,f,n,cx,base,maxw,cor,som=None,cont=None,al='c',x0=0,dest=None):
    w=mede(t,f,n)
    while w*.88>maxw and n>8: n-=1; w=mede(t,f,n)
    w=min(w,maxw); a,b=tinta(t,f,n,w); x=round(cx-w/2)-4 if al=='c' else x0-4; y=base-round(1.4*n)
    if cont is not None: mistura(im,x,y,borda(np.maximum(a,b),1),cont)
    if som is not None: s=np.zeros_like(a); s[1:,1:]=np.maximum(a,b)[:-1,:-1]; mistura(im,x,y,s,som)
    mistura(im,x,y,a,cor)
    if dest is not None: mistura(im,x,y,b,dest)
def cores(A,m,claro):
    """(cor do texto, sombra) pelos pixels do texto"""
    q=A[m][:,:3].astype(float); l=q.mean(1); k=l>=np.percentile(l,70) if claro else l<=np.percentile(l,30); return np.median(q[k],0)
def limpa(im,A,b,modo,am=None):
    """apaga o texto da caixa: devolve (diferença de brilho para o fundo, máscara do que era letra). o fundo vem das bordas da caixa, linha a linha"""
    x0,y0,x1,y1=b; q=A[y0:y1,x0:x1]
    if modo=='t': m=q[...,3]>40; im[y0:y1,x0:x1]=0; return np.where(m,lum(q),0),m
    if modo=='e': m=lum(q)>60; im[y0:y1,x0:x1]=np.median(A[y0:y1,x0:x1].reshape(-1,4).astype(float),0); return lum(q),m
    c=A[y0:y1,...,:3].astype(float); e=np.median(c[:,x0:x0+3] if am is None else c[:,am:am+4],1); d=np.median(c[:,x1-3:x1],1) if am is None else e
    f=np.linspace(0,1,x1-x0)[None,:,None]; g=e[:,None]*(1-f)+d[:,None]*f; df=q[...,:3]-g; m=np.abs(df).max(2)>20
    k=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)>0
    im[y0:y1,x0:x1,:3]=np.where(k[...,None],g,q[...,:3]); return df.mean(2),m
def faz(n,A,sp,LOG=[]):
    im=A.astype(float).copy(); H,W=A.shape[:2]; c=sp[0]; modo=c[0]; N=next((int(v[2:]) for v in c if v.startswith('n=')),13); f=SG if 'sg' in c else AB; ls=sp[1]; ct=next((tuple(bytes.fromhex(v[3:])) for v in c if v.startswith('ct=')),None)
    if re.match(r'\d+,\d+,',ls[0]):
        for l in ls:
            b,_,t=l.partition(' '); x0,y0,x1,y1=map(int,b.split(',')); x1=min(x1,W); y1=min(y1,H); op=re.match(r'\{(.*?)\}',t); op=op.group(1).split(',') if op else []; t=re.sub(r'^\{.*?\}','',t); nn=next((int(v[2:]) for v in op if v.startswith('n=')),N)
            q=A[y0:y1,x0:x1]; al='e' if 'e' in op else 'c'
            if modo=='b': botao(im,A,(x0,y0,x1,y1),t); continue
            if 'v' in op or 'k' in op:      # letras vermelhas/pretas com contorno claro, sobre transparente
                im[y0:y1,x0:x1]=0; z=(168,24,24); pr=(24,24,24); br=(240,236,232)
                if 'k' in op: escreve(im,t,AB,11,(x0+x1)/2,y0+11,x1-x0-4,pr,cont=br,dest=z)
                else:
                    T=np.zeros((x1-x0,y1-y0,4)); escreve(T,t,AB,11,(y1-y0)/2,11,y1-y0-4,z,cont=br); im[y0:y1,x0:x1]=np.rot90(T,-1)
                continue
            am=next((int(v[3:]) for v in op if v.startswith('am=')),None); df,m=limpa(im,A,(x0,y0,x1,y1),'t' if modo=='t' else 'e' if modo=='e' else 'p',am); esc='o' in op
            mt=m if modo in 'te' else (df<-30) if esc else (df>30); mt=mt if mt.any() else m
            cor=cores(q,mt,not esc); L_=linhas(m); top=L_[0][0] if L_ else np.flatnonzero(m.any(1))[0]
            cap=round(-ImageFont.truetype(AB,nn).getbbox('H',anchor='ls')[1]); xs=np.flatnonzero(mt.any(0)); cen=x0+(xs[0]+xs[-1]+1)/2; me=min(cen-x0,x1-cen)*2 if al=='c' else x1-x0-4
            dk=q[df<-12][:,:3] if not esc and modo=='p' else []; cont=np.median(dk[np.argsort(lum(dk[None])[0])[:max(8,len(dk)//3)]],0) if len(dk)>25 else None; top+=cont is not None
            escreve(im,t,AB,nn,cen,y0+top+cap,me-2,cor,cont=cont,al=al,x0=x0+xs[0])
        return im
    x0,y0,x1,y1=map(int,c[1].split(',')); q=A[y0:y1,x0:x1]; l=lum(q)
    m=q[...,3]>90 if modo=='t' else l<140 if modo=='c' else l>150; R=linhas(m)
    if len(R)!=len(ls): print(n,'linhas',len(R),'textos',len(ls),R)
    if modo=='t': 
        for r,t in zip(R,ls):
            if t!='=': im[y0+max(0,r[0]-2):y0+r[1]+2,x0:x1]=0
        im[y0:y1,x0:x1]=np.where(True,im[y0:y1,x0:x1],0) if '=' in ls else 0
    else:
        k=cv2.dilate((m|((l>90) if modo=='e' else False)).astype(np.uint8),np.ones((3,3),np.uint8),iterations=4 if f==SG else 2)
        for r,t in zip(R,ls):
            if t=='=': k[max(0,r[0]-2):r[1]+2]=0
        g=q[...,:3].copy()
        if modo=='c':
            for y in range(len(g)):
                s=k[y]==0; g[y][k[y]>0]=np.median(q[y][s][:,:3],0) if s.sum()>5 else g[y-1][0]
        else:
            g=cv2.inpaint(g,k,3,cv2.INPAINT_TELEA)
        im[y0:y1,x0:x1,:3]=g
    for r,t in zip(R,ls):
        if t=='=': continue
        op=re.match(r'\{n=(\d+)\}',t); nn=int(op.group(1)) if op else N; t=re.sub(r'^\{.*?\}','',t); mm=m[r[0]:r[1]]; xs=np.flatnonzero(mm.any(0)); cen=(xs[0]+xs[-1]+1)/2+x0
        cor=cores(q[r[0]:r[1]],mm,modo!='c'); cap=-ImageFont.truetype(f,nn).getbbox('H',anchor='ls')[1]
        larg=2*min(cen,W-cen)-6 if modo in 'tc' else 2*min(cen-x0,x1-cen)-6
        escreve(im,t,f,nn,cen,y0+r[0]+cap,larg,cor,som=(10,14,30) if f==SG else None,cont=ct)
    return im
def botao(im,A,b,t):
    """botões A/B em pixels: letra branca com contorno escuro"""
    x0,y0,x1,y1=b; q=A[y0:y1,x0:x1].astype(float); l=lum(q); cl=q[...,:3][l>=np.percentile(l,96)].mean(0); es=q[...,:3][l<=np.percentile(l,6)].mean(0); par=l.mean()>165
    g=A[y0:y1,x0:x1,:3].copy()
    for y in range(len(g)):
        r=A[y0+y,x0:x1,:3].astype(int); d=np.abs(r-es).max(1); c=np.abs(r-cl).max(1); s=(d>60)&(c>40)
        if s.sum()>3: g[y]=np.median(r[s],0)
    im[y0:y1,x0:x1,:3]=g; w=x1-x0-2; escreve(im,t,F_+'arialn.ttf' if False else AB,12,(x0+x1)/2,y1-6,w-2,cl,cont=es)
def tudo(so=None):
    E,J=Fa(ES),Fa(JP); S=le(); r={}
    import logos
    for p in AR:
        for t in iter_ctpk(E.read(p)):
            n=t.nombre[5:-4]
            if so and not re.search(so,n): continue
            A=np.asarray(img(t.blob)); im=None
            if n in S: im=faz(n,A,S[n])
            im=logos.lanc(n,A,im)
            if im is not None: r[p,t.nombre]=(t.blob,Image.fromarray(np.clip(im,0,255).round().astype(np.uint8),'RGBA'),A)
    f=set(S)-{n[5:-4] for _,n in r}
    if f and not so: print('faltam',f)
    return r
def gera(fa,jp): return {k:v[:2] for k,v in tudo().items()}
if __name__=='__main__':
    r=tudo(sys.argv[1] if len(sys.argv)>1 else None); x=y=h=0; o=Image.new('RGB',(1640,6000),(70,70,100)); d=ImageDraw.Draw(o)
    for (p,n),(b,im,A) in r.items():
        a=Image.fromarray(A,'RGBA'); w=a.width*2+4 if a.width<500 or 1 else a.width
        if x+w>1640: x=0; y+=h; h=0
        d.text((x,y),n[5:],fill='yellow'); o.paste(a,(x,y+12),a); o.paste(im,(x+a.width+4,y+12),im); x+=w+6; h=max(h,a.height+16)
    H=y+h; print(len(r),H)
    for k in range(0,H,1500): o.crop((0,k,1640,min(H,k+1500))).save(L0+f'lan{k//1500}.png')

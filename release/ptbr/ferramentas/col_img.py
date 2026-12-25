"""tarjas amarelas da galeria (ie03*_collection_*_cldn*): apaga o título com ajuda da versão japonesa e escreve em português"""
import numpy as np,cv2,json,re
FORCA=[False]; DUAS=(1170,1237,1393)
LX=[172,130]
L0='work/shared/levantamento/'
def viz(m,n): return cv2.dilate(m.astype(np.uint8),np.ones((2*n+1,2*n+1),np.uint8))>0
def textos():
    g=json.load(open(L0+'leg/golpes.json',encoding='utf8')); r={}
    for l in open(L0+'leg/col_pt.txt',encoding='utf8'):
        k,n,t=l.rstrip('\n').split(' ',2)
        t=t[1:] if t[0]=='=' and t[1:] not in g else g[t.lstrip('=')] if k=='S' or t[0]=='=' else t
        for i in n.split(','): r[int(i)]=({'P':'Personagens','S':'Supertécnicas'}.get(k),t)
    return r
def lum(a): return a[...,:3].astype(float)@np.array([.4,.5,.1])
def faz(A,J,par,pinta,compoe,SUAVE):
    H0,W=A.shape[0],320; im=A.copy().astype(np.uint8); SUAVE[0]=False
    la,lj=lum(A),lum(J if J is not None else A); duas=False
    # segunda linha: tarja amarela também em y 28..36
    f=A[30:36,1:4].astype(int); duas=bool((f[...,0]>200).all() and (f[...,2]<120).all()) or FORCA[0]
    h=41 if duas else 25; dif=(la-lj)
    es=np.zeros(la.shape,bool); es[:h,:W]=dif[:h,:W]<-22; jp=np.zeros(la.shape,bool); jp[:24,:W]=dif[:24,:W]>22
    if duas:
        es[24:]=False; es[:,LX[1]:]=False; jp[:]=False; k=np.ones((7,7),np.uint8); q=cv2.morphologyEx(la.astype(np.float32),cv2.MORPH_CLOSE,k); es[23:39,2:LX[0]]|=((q-la)[23:39,2:LX[0]]>45)&(la[23:39,2:LX[0]]<140)
    o=np.argwhere(es[4:21]); xs=np.flatnonzero(es[5:20].sum(0)>0); xs=xs[xs<290]
    m=viz(es,1); m[h:]=False
    y0=0
    if J is not None and not duas:
        r=m&(lj>la+4); im[r]=J[r]
    elif J is not None: r=m&(lj>la+4); r[22:]=False; im[r]=J[r]; 
    l2=lum(im); z=viz(es|jp,2); z[h-1:]=False; k=np.ones((7,7),np.uint8); q=cv2.morphologyEx(l2.astype(np.float32),cv2.MORPH_CLOSE,k)
    f2=z&((q-l2)>14)
    if duas: f2[22:]|=m[22:]
    f2=viz(f2,1)&z; f2[h-2:]=False; f2[:2]=False
    if f2.any(): p=im[:h+4,:W,:3].copy(); v=cv2.inpaint(p,f2[:h+4,:W].astype(np.uint8),3,cv2.INPAINT_TELEA); im[:h+4,:W,:3][f2[:h+4,:W]]=v[f2[:h+4,:W]]
    im=im.astype(float); c,t=par
    x2=int(xs.max()) if len(xs) else 180
    def poe(s,x,base,mx,cap=10):
        e=dict(halo=None,aa=True,cor=(24,24,0),grad=None,cont=None,esp=0,base=0,cap=cap,traco=1.35); mk,cp=compoe(s,mx,e); e['cap']=cp
        x=x if x>=0 else -x-mk.width; pinta(im,mk,max(3,x),base-cp-(cp//3+1)+1,e); return mk.width
    if duas:
        ln=es[24:38]; u=np.flatnonzero(ln.any(0)); fim=int(u.max()) if len(u) else 170
        a_,b_=(c+' -',t) if c else (t.rsplit(' - ',1)+[''])[:2]; a_=a_+(' -' if not c and b_ else '')
        poe(a_,3,17,200); poe(b_,-min(max(fim,100),136)-1 if len(b_)<19 else 3,33,185)
    else: poe((c+' - ' if c else '')+t,3,18,max(x2+34,230))
    return np.clip(im,0,255).round().astype(np.uint8)
if __name__=='__main__':
    import sys,img_ui as U
    from PIL import Image,ImageDraw
    D,X,J,M=U.rotulos(); T=textos(); f=sys.argv[1] if len(sys.argv)>1 else ''
    ks=[i for i in T if not f or str(i) in f.split(',')]; o=Image.new('RGB',(1840,46*56),(75,85,110)); d=ImageDraw.Draw(o); n=0; pg=0
    for i in ks:
        FORCA[0]=i in DUAS; LX[:]=[195 if i==1310 else 172,290 if i==1170 else 130]
        b=faz(U.arr(X[i],3),U.arr(X[i],4) if X[i][4] else None,T[i],U.pinta,U.compoe,U.SUAVE)
        x=n//46*460; y=n%46*56; o.paste(Image.fromarray(b[:44,:290,:3].copy()).resize((430,54),2),(x+28,y)); d.text((x+1,y+12),str(i),fill=(255,255,255)); n+=1
        if n==184 or i==ks[-1]: o.save(L0+f'cp{pg}.png'); pg+=1; n=0; o.paste((75,85,110),(0,0,*o.size))

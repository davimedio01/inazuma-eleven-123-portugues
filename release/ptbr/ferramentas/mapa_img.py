"""letreiros laranja com borda branca dos mapas do 3 (ie03_gmap_*): apaga pela cor, refaz o fundo com a versão japonesa ou por preenchimento e escreve em português"""
import numpy as np,cv2
def viz(m,n):
    k=np.ones((2*n+1,2*n+1),np.uint8); return cv2.dilate(m.astype(np.uint8),k)>0
def texto(A):
    a=A.astype(int); o=(a[...,3]>99)&(a[...,0]>190)&(a[...,1]>70)&(a[...,1]<175)&(a[...,2]<110)&(a[...,0]-a[...,1]>70)
    b=(a[...,3]>99)&(a[...,:3].min(2)>190); return o|(b&viz(o,1))
def fundo(A,J,js):
    """A: imagem espanhola; J: japonesa ou None; js: caixas -> fundo sem os letreiros das caixas"""
    H,W=A.shape[:2]; c=np.zeros((H,W),bool)
    for b in js: c[max(0,b[1]-3):b[3]+3,max(0,b[0]-3):b[2]+3]=True
    m=texto(A)&c; m|=viz(m,2)&c&(A[...,:3].min(2)>150)&(A[...,3]>99); bg=A.copy(); r=m.copy()
    if J is not None:
        mj=viz(texto(J),1); ok=m&~mj; bg[ok]=J[ok]; r&=mj
    if r.any():
        op=(bg[...,3]>99)&~r; n=cv2.boxFilter(op.astype(np.float32),-1,(9,9),normalize=False); t=cv2.boxFilter((~r).astype(np.float32),-1,(9,9),normalize=False); vz=r&(n<=.5*t)
        q=bg.copy(); q[vz]=0; r2=r&~vz; f=cv2.inpaint(q[...,:3].astype(np.uint8).copy(),(r2|((q[...,3]<=99)&viz(r2,3))).astype(np.uint8),3,cv2.INPAINT_TELEA); q[r2,:3]=f[r2]; q[r2,3]=255; bg=q
    return bg
def faz(A,J,js,pinta,compoe,SUAVE):
    W=A.shape[1]; H=A.shape[0]; im=fundo(A,J,[b for b,_ in js]).astype(float); SUAVE[0]=False; T=texto(A)
    for b,t in js:
        t=t.strip('~_'); ls=t.split('|'); cap0=7; o=np.argwhere(T[b[1]:b[3],b[0]:b[2]])
        if len(o)>20:   # centra no letreiro original, não na caixa (que junta o japonês)
            q=np.percentile(o,(1,99),axis=0); b=(b[0]+q[0][1],b[1]+q[0][0],b[0]+q[1][1]+1,b[1]+q[1][0]+1)
        hh=max(b[3]-b[1],11*len(ls)); c_=(b[1]+b[3])/2; b=(b[0],c_-hh/2,b[2],c_+hh/2); h=hh/len(ls)
        for n,s in enumerate(ls):
            e=dict(halo=None,aa=True,cor=(255,115,0),grad=None,cont=(255,255,255),esp=1,base=0,cap=cap0,traco=1.7); mk,cap=compoe(s,W-4,e); cy=b[1]+h*(n+.5); y=round(cy-cap/2)-(cap//3+1); x=round((b[0]+b[2]-mk.width)/2); x=max(2,min(x,W-2-mk.width)); y=max(1-(cap//3+1),min(y,H-1-(cap//3+1+cap)-1)); e['cap']=cap; pinta(im,mk,x,y,e)
    return np.clip(im,0,255).round().astype(np.uint8)

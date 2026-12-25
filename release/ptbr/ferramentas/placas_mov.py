"""lousa do am0601 e cartaz do a3m31a: acompanha o movimento da câmera por homografia e troca o texto"""
import cv2,numpy as np,sys
from placas_pt import rot,V,lê; from PIL import Image,ImageDraw,ImageFont
E=4; F='C:/Windows/Fonts/'
def segue(a,i0,i1,ref,cx,erro=2.):
    """H de ref -> quadro i, pelos pontos dentro da caixa cx do quadro de referência"""
    s=cv2.SIFT_create(4000,contrastThreshold=.01); up=lambda f:cv2.resize(cv2.cvtColor(np.ascontiguousarray(f),cv2.COLOR_RGB2GRAY),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    m=np.zeros((480,640),np.uint8); x0,y0,x1,y1=[2*v for v in cx]; m[y0:y1,x0:x1]=255; k0,d0=s.detectAndCompute(up(a[ref]),m); r={}
    for i in range(i0,i1):
        k,d=s.detectAndCompute(up(a[i]),None); g=[p for p,q in ([z for z in cv2.BFMatcher().knnMatch(d0,d,2) if len(z)==2] if d is not None else []) if p.distance<.75*q.distance]
        if len(g)<8: r[i]=None; continue
        H,q=cv2.estimateAffine2D(np.float32([k0[p.queryIdx].pt for p in g]),np.float32([k[p.trainIdx].pt for p in g]),ransacReprojThreshold=erro)
        n=int(q.sum()) if q is not None else 0; S=np.diag([.5,.5,1]); r[i]=(S@np.vstack([H,[0,0,1]])@np.diag([2,2,1]),n) if n>=8 else None
    return r
def pinta(f,H,cam):
    """camada RGBA (E vezes, coordenadas do quadro de referência) por cima do quadro"""
    M=H@np.diag([1/E,1/E,1]); w=cv2.warpAffine(cam,(M@np.array([[1,0,.5-E/2],[0,1,.5-E/2],[0,0,1]]))[:2] if 0 else M[:2],(320,240),flags=cv2.INTER_AREA if abs(M[0,0])>.5 else cv2.INTER_LINEAR); al=w[...,3:]; return (f*(1-al)+w[...,:3]).clip(0,255)
def camada(): return np.zeros((240*E,320*E,4),np.float32)
def poe(c,m,cor):
    m=m[...,None].astype(np.float32); c[...,:3]=c[...,:3]*(1-m)+np.float32(cor)*m; c[...,3:]=c[...,3:]*(1-m)+m
def suave(c): return cv2.GaussianBlur(c,(0,0),1.8)
def texto(t,f,n,cx,cy,incl,esp=0,larg=None):
    im=Image.new('L',(320*E,240*E)); fo=ImageFont.truetype(F+f,round(n*E)); d=ImageDraw.Draw(im); d.text((160*E,120*E),t,font=fo,fill=255,anchor='mm',stroke_width=esp); w=fo.getlength(t)/E; s=min(1,larg/w) if larg else 1
    M=np.float32([[s,0,cx*E-160*E*s],[incl*s,1,cy*E-120*E-incl*s*160*E]]); return cv2.warpAffine(np.asarray(im),M,im.size).astype(np.float32)/255
def poli(p): m=np.zeros((240*E,320*E),np.float32); cv2.fillPoly(m,[np.int32(np.float32(p)*E)],1.); return m
def cenas(a): d=[np.abs(a[i,::4,::4].astype(int)-a[i-1,::4,::4]).mean() for i in range(1,len(a))]; return [i+1 for i,v in enumerate(d) if v>25]
if __name__=='__main__':
    for n,k,ref,cx in (('inazuma1-am0601.moflex','es_',150,(120,40,280,170)),('inazuma3_ogre-a3m31a.moflex','jp_',319,(60,60,320,195))):
        a=rot(lê(V+k+n)); print(n,cenas(a)); c=[x for x in cenas(a)+[0,len(a)]]; i0=max(x for x in c if x<=ref); i1=min(x for x in c if x>ref); r=segue(a,i0,i1,ref,cx); print(i0,i1,[(i,v and (v[1],round(v[0][0,0],3),round(v[0][0,2],1),round(v[0][1,2],1))) for i,v in r.items()][::4])

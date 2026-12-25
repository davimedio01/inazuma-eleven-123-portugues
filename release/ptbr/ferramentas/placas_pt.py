"""troca o espanhol desenhado dentro dos vídeos (logotipos das prévias, lousa, cartaz) -> video/pl/pt_*.yuv -> video/pt/"""
import sys,cv2,numpy as np
from placas_ver import lê,V; import logos
from PIL import Image
rot=lambda a:np.rot90(a,1,(1,2)); vol=lambda a:np.rot90(a,-1,(1,2))
def ref(a,k=10): return np.median(a[-k-2:-2],0).astype(np.float32)
def acha(a,t):
    q=cv2.matchTemplate(a.astype(np.float32),t,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(q); return p,round(v,3)
def soma(a,R,N,b):
    """aplica N-R em cada quadro com o ganho medido na caixa b alargada (o logotipo aparece com um clarão)"""
    x0,y0,x1,y1=b; bb=(max(0,x0-4),max(0,y0-14),min(320,x1+4),y1+3); s=np.s_[bb[1]:bb[3],bb[0]:bb[2]]; r=R[s]-R[s].mean((0,1)); D=(N-R)[s]; o=a.copy(); G=[]
    for i in range(len(a)):
        f=a[i][s].astype(np.float32); g=float(((f-f.mean((0,1)))*r).sum()/(r*r).sum()); c=float(np.corrcoef(f.ravel(),R[s].ravel())[0,1]); g=min(1,max(0,g)) if c>.6 else 0; g=1. if g>.93 else g; G.append(g)
        if g>0: o[i][s]=(f+D*g).clip(0,255).round()
    return o,G
def logo(n,T={}):
    a=rot(lê(V+'es_'+n)); R=ref(a); q='ogre' if 'ogre' in n else 'spark' if n[-8]=='f' else 'bomber'; im=np.dstack([R,np.full(R.shape[:2],255.,np.float32)]).astype(float)
    if 'a2y' in n: b=(61,161,118,173); A=im.copy(); logos.tapa(im,(60,161,119,173),A); logos.peq(im,A,'blizzard',(58,160,121,174),1.2,0,ap=False,esp=.5)
    else:
        k='ogre' if q=='ogre' else 'n'
        if k not in T:
            z=rot(lê(V+('es_inazuma3_ogre-a3y01f.moflex' if k=='ogre' else 'es_inazuma3-a3y01b.moflex'))); T[k]=ref(z)[36:58,212:290].copy()
        (x,y),v=acha(R,T[k]); dx,dy=x-212,y-36; b={'bomber':(217,61,290,76),'spark':(220,61,283,76),'ogre':(222,64,297,75)}[q]; b=(b[0]+dx,b[1]+dy,b[2]+dx,b[3]+dy); print(n,q,dx,dy,v,b); A=im.copy()
        if q=='ogre': logos.tapa(im,b,A); logos.peq(im,A,'ogre',(b[0]+3,b[1]-1,b[2]-8,b[3]+1),1.2,.5,(150,40,140),ap=False,esp=.5)
        else: logos.tapa(im,b,A); logos.peq(im,A,q,(b[0]+2,b[1]-1,b[2]-2,b[3]+1),1.3,0,ap=False,esp=.6)
    o,G=soma(a,R,im[...,:3].astype(np.float32),b); return a,o,G,b
NL=['inazuma2_blizzard-a2y01','inazuma2_blizzard-a2y02','inazuma2_blizzard-a2y03','inazuma3-a3y01b','inazuma3-a3y01f','inazuma3-a3y02b','inazuma3-a3y02f','inazuma3-a3y03b','inazuma3-a3y03f','inazuma3_ogre-a3y01f','inazuma3_ogre-a3y02f','inazuma3_ogre-a3y03f','inazuma3_ogre-a3y04f']
if __name__=='__main__':
    o=Image.new('RGB',(1440,13*160)); 
    for k,n in enumerate(NL):
        a,p,G,b=logo(n+'.moflex'); print([round(g,2) for g in G[30:60:3]],sum(g>0 for g in G)); np.save(V+'pt_'+n+'.npy',p); x0=min(200,max(0,b[0]-20)); y0=max(0,b[1]-45); m=next(i for i,g in enumerate(G) if g>0)
        for q,f in enumerate((a[-3],p[-3],p[min(len(p)-1,m+2)])): o.paste(Image.fromarray(f[y0:y0+80,x0:x0+120]).resize((480 if 0 else 240,160),0),(q*245+(k%2)*0,k*160))
    o.save('work/shared/levantamento/pv0.png')

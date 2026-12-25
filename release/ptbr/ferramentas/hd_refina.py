"""nas etiquetas de até 16 pontos de altura a IA troca letras ("e" vira "o"): volta à ampliação simples com nitidez.
python hd_refina.py <pacote> <archive.fa> ; mexe só nas imagens afetadas e marca as conferidas em hd_refina.txt"""
import re,sys,os,pickle,cv2,numpy as np,time; from base import Fa; from ctx import decode; from ie123kit.nucleo.compresion import sszl; from multiprocessing import Pool
nome=lambda k: f'tex1_{k[2]}x{k[3]}_{k[0]:016X}_{k[1]}.png'
ROT=lambda p,k: bool(re.search(r'/a_(menu|game|event)/|^menu/[^/]*$',p)) and k[1] in (0,2,3,4)
def cheia(q):
    v=q[...,3]>8
    if not v.all():
        _,lb=cv2.distanceTransformWithLabels((~v).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t=np.zeros((lb.max()+1,3),np.uint8); t[lb[v]]=q[v][:,:3]; q=q.copy(); q[...,:3]=t[lb]
    return q[...,:3].astype(np.float32),v
def refina(orig,m,rot=False):
    """orig BGRA no tamanho do jogo, m BGR(A) 4x; devolve (nova, fração trocada)"""
    g,v=cheia(orig); h,w=v.shape
    if h>16 and not rot: return None,0.          # nos desenhos a IA fica melhor; rot: folhas de rótulos e botões dos menus
    f=m[...,:3].astype(np.float32); p=np.ones((h,w),np.float32)
    if h>16: e=np.abs(cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA)-g).max(2)*v; e=cv2.GaussianBlur(np.maximum(e-14,0),(0,0),1.6); p=np.clip(e/9,0,1); p[e<1.5]=0
    if p.max()<.25: return None,0.
    l=cv2.resize(g,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); l=l+1.3*(l-cv2.GaussianBlur(l,(0,0),2.6)); a=cv2.dilate(cv2.erode(g,np.ones((3,3))),np.ones((1,1))); b=cv2.dilate(g,np.ones((3,3)))
    l=np.clip(l,cv2.resize(a,(w*4,h*4),interpolation=0),cv2.resize(b,(w*4,h*4),interpolation=0))
    p=cv2.resize(p,(w*4,h*4),interpolation=cv2.INTER_LINEAR)[...,None]; r=m.copy(); r[...,:3]=(f*(1-p)+l*p).round(); return r,float(p.mean())
_f=None
def um(a):
    global _f
    p,ls,D,A=a; _f=_f or Fa(A); x=_f.read(p); x=bytes(sszl.unwrap(x)) if x[:4]==b'SSZL' else x; r=[]
    for k,i in ls:
        n=nome(k)
        if not os.path.exists(D+n): continue
        q,t=refina(cv2.cvtColor(np.array(decode(x[i:]).convert('RGBA')),cv2.COLOR_RGBA2BGRA),cv2.imread(D+n,-1),ROT(p,k))
        if q is not None: cv2.imwrite(D+n+'.p.png',q,[cv2.IMWRITE_PNG_COMPRESSION,4]); os.replace(D+n+'.p.png',D+n)
        r.append((n,t))
    return r
if __name__=='__main__':
    D=sys.argv[1].rstrip('/')+'/'; o=pickle.load(open('work/shared/levantamento/hd_lista.pkl','rb')); M=D+'../hd_refina.txt'; ok={x.split()[0] for x in open(M)} if os.path.exists(M) else set(); por={}
    for k,(p,n,i,mp) in o.items():
        if (k[3]<=16 or ROT(p,k)) and nome(k) not in ok: por.setdefault(p,[]).append((k,i))
    t0=time.time(); c=s=0
    with Pool(6) as pool, open(M,'a') as h:
        for r in pool.imap_unordered(um,[(p,por[p],D,sys.argv[2]) for p in sorted(por)]):
            for n,t in r: h.write(f'{n} {t:.3f}\n'); c+=1; s+=t>0
            h.flush()
    print('conferidas',c,'ajustadas',s,round(time.time()-t0),'s')

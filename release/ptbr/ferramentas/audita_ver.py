"""folhas de contato das texturas de aud_img.pkl com diferença visível em relação ao japonês"""
import pickle,sys,os,numpy as np,collections
from concurrent.futures import ProcessPoolExecutor
from ctx import decode
from PIL import Image,ImageDraw
L='work/shared/levantamento/'
def f(a):
    p,n,x,j=a
    try: e=decode(x)
    except Exception as z: return p,n,None,repr(z)
    if j is None: return p,n,(e.size,e.tobytes()),'novo'
    d=decode(j)
    if d.size!=e.size: return p,n,(e.size,e.tobytes()),'tamanho'
    A,B=(np.asarray(q).astype(int) for q in (e,d)); A=A[...,:3]*A[...,3:]//255; B=B[...,:3]*B[...,3:]//255; m=np.abs(A-B).max(2)>60
    if m.sum()<12: return p,n,None,'igual'
    y,x_=np.nonzero(m); b=(max(0,x_.min()-6),max(0,y.min()-6),min(e.width,x_.max()+7),min(e.height,y.max()+7)); c=e.crop(b); return p,n,(c.size,c.tobytes()),'dif'
if __name__=='__main__':
    r=pickle.load(open(L+'aud_img.pkl','rb'))
    with ProcessPoolExecutor(10) as x: o=list(x.map(f,r,chunksize=16))
    print(collections.Counter(q[3] if q[3] in('novo','tamanho','igual','dif') else 'erro' for q in o)); c=collections.Counter((q[3],q[0].rsplit('/',1)[0]) for q in o if q[2]); print(*c.most_common(60),sep='\n')
    v=set(); u=[]
    for q in o:
        if q[2] and q[2] not in v: v.add(q[2]); u.append(q)
    print('distintas',len(u)); pickle.dump(u,open(L+'aud_ver.pkl','wb'))

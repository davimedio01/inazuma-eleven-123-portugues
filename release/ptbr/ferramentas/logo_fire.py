"""troca o logotipo japonês dos vídeos a2y01-03 do IE2 Fire pelo que o jogo já usa na tela de título"""
import sys,os,subprocess,numpy as np,cv2; from base import *; from hd_lista import OUT; from ctx import decode; from ie123kit.nucleo.compresion import sszl
P='work/shared/levantamento/video/pl/'; Y,H,W=105,95,140
def arte():
    x=Fa(OUT).read('inazuma2/data_iz/a_title/title_t.arc'); x=bytes(sszl.unwrap(x)) if x[:4]==b'SSZL' else x
    f=lambda o:np.array(decode(x[o:]).convert('RGBA')).astype(np.float32)
    return f(529280),f(660480)[32:]
def corta(m):
    k,q,t,_=cv2.connectedComponentsWithStats((m[...,3]>40).astype(np.uint8)); m=m.copy(); m[...,3]*=np.isin(q,[i for i in range(1,k) if t[i,4]>300 or t[i,3]>12]); y,x=np.where(m[...,3]>40); print(x.max()-x.min(),y.max()-y.min()); return m[y.min():y.max()+1,x.min():x.max()+1]
def poe(d,m,x,y,w,h):
    a=m[...,3:]/255; q=np.dstack([m[...,2::-1]*a,a]); q=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA); d[y:y+h,x:x+w]=d[y:y+h,x:x+w]*(1-q[...,3:])+q[...,:3]
def ref_nova(r,lg,fi):
    n=r.copy(); m=np.zeros((H,W),np.uint8); m[53:76,50:96]=255; m[31:54,26:104]=255; m[24:52,101:124]=255
    n=cv2.inpaint(n.astype(np.uint8),m,4,cv2.INPAINT_TELEA).astype(np.float32); poe(n,lg,13,19,118,39); poe(n,fi,48,54,50,23); return n
def video(k,lg,fi):
    src=P+f'jp_inazuma2-a2y0{k}.moflex'
    if not os.path.exists(src): open(src,'wb').write(Fa(JP).read(f'inazuma2/data_iz/movie/a2y0{k}.moflex'))
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-vf','transpose=2','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout,np.uint8).reshape(-1,240,320,3).copy()
    r=v[80][Y:Y+H,:W].astype(np.float32); n=ref_nova(r,lg,fi); dif=np.abs(n-r).max(2)>3
    a=cv2.GaussianBlur(cv2.dilate(dif.astype(np.float32),np.ones((3,3))),(0,0),.7)[...,None]; g=lambda q:cv2.GaussianBlur(q,(0,0),3)
    for i in range(40,len(v)):
        f=v[i][Y:Y+H,:W].astype(np.float32); u=255-r; w=np.clip(g((f-r)*u)/(g(u*u)+1),0,1) if i<48 else 0
        v[i][Y:Y+H,:W]=np.clip(f*(1-a)+(n*(1-w)+255*w)*a,0,255).round()
    return v
if __name__=='__main__':
    lg,fi=map(corta,arte()); R=[]; z=lambda m,s:cv2.resize(m[Y:Y+H,:W],None,fx=s,fy=s,interpolation=3)
    for k in '123':
        v=video(k,lg,fi); np.save(P+f'pt_inazuma2-a2y0{k}.npy',v[...,::-1])
        R.append(np.hstack([z(v[i],1.7) for i in (40,41,42,43,44,46,60,121)])); R.append(z(v[100],4)) 
    L=R[0].shape[1]; g=np.hstack(R[1::2]); cv2.imwrite('work/shared/levantamento/z.png',np.vstack(R[::2]+[cv2.resize(g,(L,g.shape[0]*L//g.shape[1]))]))

"""letreiros dentro das figuras das páginas de ajuda. leg/ajuda_let.txt: ids|x0,y0,x1,y1|estilo opções|texto
estilo: v vermelho com contorno claro; b azul com contorno claro; w cor lisa; o claro com contorno escuro; - só apaga
opções: f=N fundo da coluna N em cada linha; f=M cor mais comum da caixa; f=i preenche só onde havia letra; f=0 nada | n=tamanho | al=e,c,d
 | cor=,cont= | t=Y,b=Y,l=X,r=X não desenha acima/abaixo/à esquerda/direita | k deixa os círculos desenhados por cima | B negrito R normal | ce=Y centro vertical | esp=N"""
import functools,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
L0='work/shared/levantamento/'; F={'B':'C:/Windows/Fonts/arialbd.ttf','R':'C:/Windows/Fonts/arial.ttf','K':'C:/Windows/Fonts/ariblk.ttf'}
AP=[]
@functools.lru_cache(None)
def fo(f,n): return ImageFont.truetype(f,n)
@functools.lru_cache(None)
def le():
    r={}
    for l in open(L0+'leg/ajuda_let.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l.strip() or l[0]=='#': continue
        c=l.split('|',3); o={}
        for z in c[2].split()[1:]:
            k,_,v=z.partition('='); o[k]=v or True
        for i in c[0].split(','): r.setdefault(int(i),[]).append((tuple(map(int,c[1].split(','))),c[2].split()[0],o,c[3] if len(c)>3 else ''))
    return r
def comum(q):
    q=q.reshape(-1,3); k=(q//12).astype(int); u,n=np.unique(k,axis=0,return_counts=True); m=(k==u[n.argmax()]).all(1); return np.median(q[m],0)
def cores(q,bg,e):
    """cor da letra e do contorno, tiradas do original"""
    p=q.reshape(-1,3); s=p.sum(1); claro=np.median(p[s>=np.percentile(s,95)],0); esc=np.median(p[s<=np.percentile(s,5)],0)
    if e=='v':
        z=p[:,0]-np.maximum(p[:,1],p[:,2]); c=np.median(p[z>=np.percentile(z,94)],0); y=p.min(1); return c,np.median(p[y>=np.percentile(y,95)],0)
    if e=='b':
        z=p[:,2]-p[:,0]; m=s<np.percentile(s,60); c=np.median(p[m][z[m]>=np.percentile(z[m],90)],0); return c,claro
    d=np.abs(p-bg.reshape(-1,3)).sum(1); c=np.median(p[d>=np.percentile(d,94)],0)
    return (claro,esc) if e=='o' else (c,None)
def mascara(t,f,n,w,esp):
    E=4; T=fo(F[f],round(n*E)); tw=T.getlength(t); W=int(tw+4*n*E); K=[]
    for s in ((0,esp) if esp else (0,)):
        m=Image.new('L',(W,3*round(n*E))); ImageDraw.Draw(m).text((2*n*E,2*n*E),t,font=T,fill=255,anchor='ls',stroke_width=round(s*E)); K.append(m)
    r=min(1,(w-2*esp)/(tw/E)); 
    if r<.72: AP.append((t,round(r,2)))
    lw=max(1,round(W/E*r)); K=[np.asarray(m.resize((lw,3*n),Image.BOX)).astype(float)/255 for m in K]
    return K,tw/E*r
def aplica(i,im):
    im=im.astype(float).copy(); ori=im.copy()
    for (x0,y0,x1,y1),e,o,t in le().get(i,[]):
        f=o.get('f',str(x1)); o=dict(o)
        if e in 'vb' and f=='i': o.setdefault('ce',(y0+y1)/2); y0-=3   # pontas do contorno acima da caixa
        q=im[y0:y1,x0:x1,:3].copy(); bor=np.concatenate([q[0],q[-1],q[:,0],q[:,-1]])
        if f=='M': bg=np.broadcast_to(comum(q),q.shape).copy()
        elif f=='0': bg=q.copy()
        elif f=='i':
            u=q
            if e=='v': m=(q[...,0]>105)&(np.abs(q[...,1]-q[...,2])<45)&(q[...,0]-q[...,2]>-60)
            else: m=np.abs(q-np.median(bor,0)).max(2)>float(o.get('lim',45))
            m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)); X0,Y0=max(0,x0-4),max(0,y0-4); g=im[Y0:y1+4,X0:x1+4,:3].clip(0,255).astype(np.uint8); M=np.zeros(g.shape[:2],np.uint8); M[y0-Y0:y1-Y0,x0-X0:x1-X0]=m
            bg=cv2.inpaint(g,M,4,cv2.INPAINT_TELEA)[y0-Y0:y1-Y0,x0-X0:x1-X0].astype(float)
        else: bg=np.repeat(im[y0:y1,int(f):int(f)+1,:3],x1-x0,1).copy()
        ant=im.copy(); im[y0:y1,x0:x1,:3]=bg
        if e!='-' and t:
            c,k=cores(q,bg,e); h=lambda v:np.array([int(v[z:z+2],16) for z in (0,2,4)],float)
            if 'cor' in o: c=h(o['cor'])
            if 'cont' in o: k=h(o['cont'])
            ls=t.split('/'); n=int(o.get('n',13 if len(ls)==1 else 10)); esp=float(o.get('esp',1 if k is not None else 0)); ft='R' if 'R' in o else 'K' if 'K' in o else 'B' if 'B' in o or e!='w' else 'R'
            al=o.get('al','e' if e in 'vbw' else 'c'); lh=round(n*1.02); cy=float(o.get('ce',(y0+y1)/2)); b0=cy+n*.36-lh*(len(ls)-1)/2; s=im.copy()
            for j,z in enumerate(ls):
                K,w=mascara(z,ft,n,x1-x0-2,esp); W=K[0].shape[1]; cx={'e':x0+1+esp+w/2,'c':(x0+x1)/2,'d':x1-1-esp-w/2}[al]; X=round(cx-W/2); Y=round(b0+j*lh)-2*n
                for a,cor in ((K[1],k),(np.clip(K[0]*1.25,0,1),c)) if esp else ((np.clip(K[0]*1.25,0,1),c),):
                    for yy in range(a.shape[0]):
                        if 0<=Y+yy<240:
                            a0=max(0,-X); a1=min(W,320-X); v=s[Y+yy,X+a0:X+a1,:3]; v[:]=v+(cor-v)*a[yy,a0:a1,None]
            t0,b1,l0,r1=int(o.get('t',0)),int(o.get('b',240)),int(o.get('l',0)),int(o.get('r',320)); im[t0:b1,l0:r1]=s[t0:b1,l0:r1]
        if 'k' in o:
            a=ant[max(0,y0-3):y1+3,x0-3:x1+3,:3]; C=((a[...,2]>150)&(a[...,1]>120)&(a[...,2]-a[...,0]>70)&(a[...,1]-a[...,0]>35))|((a[...,0]>200)&(a[...,1]>105)&(a[...,1]<185)&(a[...,2]<115)&(a[...,0]-a[...,1]>60)); im[max(0,y0-3):y1+3,x0-3:x1+3][C]=ant[max(0,y0-3):y1+3,x0-3:x1+3][C]
    return im.clip(0,255).round().astype(np.uint8)

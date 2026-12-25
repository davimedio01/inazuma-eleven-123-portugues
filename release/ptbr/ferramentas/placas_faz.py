from placas_mov import *
def lousa():
    n='inazuma1-am0601.moflex'; a=rot(lê(V+'es_'+n)); r=segue(a,107,179,150,(120,40,280,170)); X=np.array([(i,v[0][0,2]) for i,v in r.items() if v]); q=np.polyfit(X[:,0],X[:,1],1); c=camada(); f=a[150].astype(np.float32)
    P=[(222,87),(270.5,95.5),(270.5,115),(222,110)]; box=f[88:112,222:270]; l=box.sum(2); cor=np.median(box[l<np.percentile(l,35)],0); print('lousa',cor)
    # fundo: a cor da própria lousa, com a variação da esquerda para a direita
    yy,xx=np.mgrid[88:112,222:270]; k=l<np.percentile(l,45); B=np.stack([xx[k],yy[k],np.ones(k.sum())],1); W=np.linalg.lstsq(B,box[k],rcond=None)[0]; Y,X_=np.mgrid[:240*E,:320*E]/E; g=np.stack([X_,Y,np.ones_like(X_)],2)@W
    m=cv2.GaussianBlur(poli(P),(0,0),3); c[...,:3]=g*m[...,None]; c[...,3]=m
    poe(c,cv2.GaussianBlur(texto('Teikoku','segoepr.ttf',14.5,246.5,102,.17,esp=1,larg=43),(0,0),1.5)*.86,(205,232,228))
    o=a.copy(); 
    for i in range(107,len(a)): o[i]=pinta(a[i].astype(np.float32),np.array([[1,0,np.polyval(q,i)],[0,1,0],[0,0,1.]]),c).round()
    return n,a,o,(112,140,176)
def ecc(f,x,d0,b=(134,124,218,172)):
    """desloca a caixa b (cartaz) do quadro de referência para o quadro x, com precisão de fração de pixel"""
    G=lambda z:cv2.cvtColor(np.ascontiguousarray(z).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32); T=G(f)[b[1]:b[3],b[0]:b[2]]; X=G(x); me=(-1,None)
    X2=cv2.matchTemplate(X[max(0,b[1]+int(d0[1])-12):b[3]+int(d0[1])+12,max(0,b[0]+int(d0[0])-12):b[2]+int(d0[0])+12],T,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(X2); ox=max(0,b[0]+int(d0[0])-12)+p[0]; oy=max(0,b[1]+int(d0[1])-12)+p[1]
    W=np.float32([[1,0,ox],[0,1,oy]])
    try: _,W=cv2.findTransformECC(T,X,W,cv2.MOTION_TRANSLATION,(3,60,1e-5),None,3)
    except cv2.error: pass
    return np.float32([[1,0,W[0,2]-b[0]],[0,1,W[1,2]-b[1]]])
def cartaz():
    n='inazuma3_ogre-a3m31a.moflex'; a=rot(lê(V+'jp_'+n)); r=segue(a,312,334,319,(60,60,320,195)); c=camada(); f=a[319].astype(np.float32); s=np.s_[130:168,138:214]; q=f[s]; mx=q.max(2); sat=mx-q.min(2)
    m=np.zeros((240,320),np.uint8); m[s]=((mx<150)&(sat<60)); m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=2); m[:, :141]=0; m[:,215:]=0
    br=np.median(q[(mx>190)&(sat<30)],0); print('papel',br); M=cv2.warpAffine(m.astype(np.float32),np.float32([[E,0,0],[0,E,0]]),(320*E,240*E),flags=cv2.INTER_LINEAR); poe(c,cv2.GaussianBlur(M,(0,0),2),br)
    tx=cv2.GaussianBlur(texto('GOUENJI','segoeprb.ttf',17,175.5,149.5,-.055,esp=2,larg=62),(0,0),1.4)
    C=pinta(f,np.eye(3),c)
    poe(c,cv2.GaussianBlur(texto('GOUENJI','segoeprb.ttf',17,175.5,149.5,-.055,esp=2,larg=62),(0,0),1.4),(28,26,34))
    o=a.copy(); fr=[i for i,v in r.items() if v and v[1]>25]; print(fr,[r[i][1] for i in fr])
    R=f; N=pinta(f,np.eye(3),c); G=[]
    hp=lambda z:z-cv2.GaussianBlur(z,(0,0),5); bx=np.s_[118:178,130:222]; D0=hp(C-R); fx=(np.abs(C-R).max(2)>20).astype(np.float32); fx=cv2.dilate(fx,np.ones((3,3),np.uint8))
    for i in fr:
        if 319<=i<=325: o[i]=pinta(a[i].astype(np.float32),np.vstack([ecc(f,a[i],r[i][0][:2,2]),[0,0,1]]),c).round(); continue
        # fusão de cenas: tira as letras escuras pelo fechamento do papel e escreve com a força da fusão
        g={314:.17,315:.33,316:.5,317:.67,318:.92,326:.83,327:.67,328:.5,329:.33,330:.17}[i]; H=r[i][0]; H=np.array([[1,0,(H@np.array([175,149,1]))[0]-175],[0,1,(H@np.array([175,149,1]))[1]-149],[0,0,1.]]); M=H[:2].astype(np.float32)
        z=a[i].astype(np.float32); pp=np.zeros((240,320),np.float32); cv2.fillPoly(pp,[np.int32([(142,134),(210,130),(211,162),(143,167)])],1.); w=cv2.GaussianBlur(cv2.warpAffine(pp,M,(320,240)),(0,0),1)[...,None]
        lp=cv2.GaussianBlur(cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8)),(0,0),2); z=z*(1-w)+np.minimum(lp,z.max())*w; t=cv2.warpAffine(tx,(H@np.diag([1/E,1/E,1]))[:2],(320,240),flags=cv2.INTER_AREA)[...,None]*g; o[i]=(z*(1-t)+np.float32((28,26,34))*t).clip(0,255).round()
    print(G)
    return n,a,o,(fr[2],fr[3],fr[-3])
if __name__=='__main__':
    im=Image.new('RGB',(1920,980)); y=0
    for g in (lousa,cartaz):
        n,a,o,fs=g(); np.save(V+'pt_'+n[:-7]+'.npy',o)
        for q,i in enumerate(fs): im.paste(Image.fromarray(o[i][25:210]).resize((640,370),0),(q*640,y))
        y+=375
    im.save('work/shared/levantamento/pv0.png')

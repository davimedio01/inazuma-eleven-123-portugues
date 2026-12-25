"""a3m46a: painel 'Campeões do FFI' no final do IE3. Fundo limpo = ES e JP combinados; letras PT por cima, seguindo a câmera"""
from placas_mov import *
N='inazuma3_ogre-a3m46a.moflex'; BR=(240,232,240); VM=(205,45,75)
def letras():
    c=camada()
    def linha(t,f,n,x,y,inc,larg,esp,cor=BR,bor=VM):
        poe(c,texto(t,f,n,x,y,inc,esp=esp,larg=larg),bor); poe(c,texto(t,f,n,x,y,inc,esp=2,larg=larg),cor)
    # coordenadas do quadro 290
    linha('Parabéns,','segoeprb.ttf',16,54,48,-.13,76,5,bor=(48,52,110)); linha('Inazuma Japan!!','ariblk.ttf',36,176,57,-.13,236,9)
    linha('CAMPEÕES DO FFI!!','ariblk.ttf',16,153,166,0,190,7); return suave(c)
def faixa(H,y0,y1): z=np.zeros((240,320),np.uint8); cv2.fillPoly(z,[np.int32(cv2.transform(np.float32([[[-50,y0],[370,y0],[370,y1],[-50,y1]]]),H[:2].astype(np.float32))[0])],1); return z>0
def limpo(e,j,H):
    """tira as letras de um quadro usando o outro; devolve o fundo sem texto"""
    e,j=e.astype(np.float32),j.astype(np.float32); k=H[0,0]; ker=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1))
    d=np.abs(e-j).max(2)>30; br=lambda z:(z.min(2)>125)|((z[...,0]>95)&(z[...,0]-z[...,1]>50)&(z[...,1]<95)&(z[...,2]<120)&(z[...,2]>z[...,1])); dl=lambda m,n:cv2.dilate(m.astype(np.uint8),ker(max(1,int(round(n*k)))))>0
    mj=dl(d&br(j)&(j.sum(2)>e.sum(2)-60),2.2); me=dl(d&br(e)&(e.sum(2)>j.sum(2)-60),2.2); alto=faixa(H,-60,83); r=np.where((mj&alto)[...,None],e,j)
    X=np.arange(320)[None]>H[0,0]*240+H[0,2]; r=np.where((faixa(H,150,164)&X&dl(d,1.5))[...,None],e,r)
    r=np.where((faixa(H,163,215)&dl(d,1))[...,None],e,r)
    fal=(mj&me&alto).astype(np.uint8); r=cv2.inpaint(r.clip(0,255).astype(np.uint8),fal,4,cv2.INPAINT_TELEA).astype(np.float32) if fal.any() else r
    return r,d
def cabeca(f):
    """silhueta (cabeça) na frente do painel: tons escuros de oliva e marrom ligados à parte de baixo"""
    f=f.astype(np.float32); m=((f.max(2)<115)&(f[...,0]>f[...,2]+4)&(f[...,1]>f[...,2]-2)&(f[...,0]<f[...,1]*2)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(m); z=np.zeros((240,320),np.uint8)
    for i in range(1,n):
        if st[i,4]>600 and st[i,1]+st[i,3]>195: z|=(l==i).astype(np.uint8)
    return cv2.GaussianBlur(z.astype(np.float32),(0,0),.8)[...,None]
if __name__=='__main__':
    e=rot(lê(V+'es_'+N)); j=rot(lê(V+'jp_'+N)); o=e.copy(); c=letras()
    r=segue(e,163,435,290,(5,34,315,205),3.)
    # segunda cena: referência 620, ligada ao 290
    q=segue(np.concatenate([e[290:291],e[616:646]]),1,31,0,(5,34,315,205),3.); r2=segue(e,597,646,612,(0,30,320,150),2.5)
    pts=np.float64([[100,150,1],[200,150,1],[150,180,1]]).T; A=np.median([(np.linalg.inv(r2[616+k-1][0])@q[k][0]@pts)[:2] for k in range(1,16)],0); m612=np.vstack([np.linalg.lstsq(pts.T,A.T,rcond=None)[0].T,[0,0,1]]); print(m612)
    dif=[np.abs(e[i].astype(int)-j[i]).max(2)[35:200].__gt__(40).sum() for i in range(len(e))]; print([(i,int(v)) for i,v in enumerate(dif) if v>150 and not 163<=i<435][::3])
    for i in range(597,646):
        H=r2[i][0]@m612; b,_=limpo(e[i],j[i],H); w=pinta(b,H,c); h=cabeca(j[i]); o[i]=(w*(1-h)+j[i]*h).round().clip(0,255); o[i][:30]=0; o[i][210:]=0
    P=np.array([[r[i][0][0,0],r[i][0][0,2],r[i][0][1,2]] for i in range(163,435)])
    for k,i in enumerate(range(163,435)):
        H=np.array([[P[k,0],0,P[k,1]],[0,P[k,0],P[k,2]],[0,0,1]]); b,_=limpo(e[i],j[i],H); o[i]=pinta(b,H,c).round()
        o[i][:30]=0; o[i][210:]=0
    np.save(V+'pt_'+N[:-7]+'.npy',o); im=Image.new('RGB',(1920,1480)); H=np.eye(3)
    im.paste(Image.fromarray(o[290][30:215]).resize((960,555),1),(0,0)); im.paste(Image.fromarray(limpo(e[290],j[290],H)[0].astype(np.uint8)[30:215]).resize((960,555),1),(960,0))
    for q_,i in enumerate((170,230,420,597,603,610)): im.paste(Image.fromarray(o[i][30:215]).resize((640,370),1),((q_%3)*640,560+q_//3*375))
    im.save('work/shared/levantamento/pv0.png')

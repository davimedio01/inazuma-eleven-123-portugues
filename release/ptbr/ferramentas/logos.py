"""subtítulos dos logotipos: Fire, Blizzard, Spark, Bomber, The Ogre e "A lenda de Endou Mamoru", no lugar dos espanhóis"""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
IM='C:/Windows/Fonts/impact.ttf'; CB='C:/Windows/Fonts/comicbd.ttf'
FOGO=((255,250,215),(255,196,70)); GELO=((255,255,255),(150,205,250)); RAIO=((255,255,235),(205,232,60)); OGRO=((255,255,255),(238,150,190)); VERM=((255,120,60),(225,30,20)); AZUL=((255,255,255),(60,150,235)); BRANCO=((255,255,255),(255,255,255)); CEU=((255,255,255),(214,240,255))
def letra(t,h,cores,cont,r1,fora=None,r2=0,inc=.14,f=IM,larg=None,maior=1.22,esp=0,E=6):
    """imagem RGBA do letreiro: iniciais maiores, inclinado, contorno r1 (e outro r2 por fora). h = altura das maiúsculas"""
    n=round(h*E/.79) if f==IM else round(h*E/.74); a=ImageFont.truetype(f,n); b=ImageFont.truetype(f,round(n/maior)); pal=t.split(' '); x=0; ps=[]
    for p in pal:
        for i,c in enumerate(p): fo=a if i==0 else b; ps.append((x,c,fo)); x+=fo.getlength(c)+esp*E
        x+=n*.2
    m=(r1+r2+2)*E; W=round(x+2*m+h*E*inc*1.5); H=round(h*E*1.25+2*m); M=Image.new('L',(W,H)); d=ImageDraw.Draw(M); base=round(m+h*E)
    for x,c,fo in ps: d.text((m+x,base),c,font=fo,fill=255,anchor='ls')
    M=M.transform((W,H),Image.AFFINE,(1,inc,-inc*base,0,1,0),Image.BICUBIC); M=np.asarray(M)
    el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*round(r*E)+1,)*2)
    C1=cv2.dilate(M,el(r1)); C2=cv2.dilate(C1,el(r2)) if r2 else None
    ys=np.clip((np.arange(H)-m)/(h*E),0,1)[:,None,None]; g=np.array(cores[0])*(1-ys)+np.array(cores[1])*ys; o=np.zeros((H,W,4))
    for K,cor in ((C2,fora),(C1,cont),(M,g)):
        if K is None: continue
        k=K[...,None]/255.; al=k+o[...,3:]*(1-k); o[...,:3]=np.where(al>0,(np.broadcast_to(np.asarray(cor,float),(H,W,3))*k+o[...,:3]*o[...,3:]*(1-k))/np.maximum(al,1e-6),0); o[...,3:]=al
    o[...,:3]*=o[...,3:]; ys,xs=np.nonzero(o[...,3]>.02); o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]
    w=o.shape[1]/E; hh=o.shape[0]/E; w=min(w,larg) if larg else w; q=cv2.resize(o,(max(1,round(w)),max(1,round(hh))),interpolation=cv2.INTER_AREA); al=q[...,3:]; q[...,:3]=np.where(al>0,q[...,:3]/np.maximum(al,1e-6),0); q[...,3:]*=255; return q
def cola(im,q,cx,cy):
    x=round(cx-q.shape[1]/2); y=round(cy-q.shape[0]/2); x=max(0,min(x,im.shape[1]-q.shape[1])); y=max(0,min(y,im.shape[0]-q.shape[0])); v=im[y:y+q.shape[0],x:x+q.shape[1]]; m=q[...,3:]/255; a=v[...,3:]/255; r=m+a*(1-m)
    v[...,:3]=np.where(r>0,(q[...,:3]*m+v[...,:3]*a*(1-m))/np.maximum(r,1e-6),v[...,:3]); v[...,3:]=r*255
def tapa(im,b,A,claro=200):
    """apaga letras claras de contorno escuro sobre desenho"""
    x0,y0,x1,y1=b; q=im[y0-2:y1+2,x0-2:x1+2,:3].clip(0,255).astype(np.uint8); m=np.zeros(q.shape[:2],np.uint8); m[2:-2,2:-2]=1; im[y0:y1,x0:x1,:3]=cv2.inpaint(q,m,4,cv2.INPAINT_TELEA)[2:-2,2:-2]
ESC=(18,18,30)
VER={'fire':('FIRE',FOGO),'blizzard':('BLIZZARD',GELO),'spark':('SPARK',RAIO),'bomber':('BOMBER',FOGO),'ogre':('THE OGRE',OGRO)}
def peq(im,A,qual,b,r1=1.4,r2=0,fora=None,folga=0,ap=True,esp=.6,maior=1.2):
    """letreiro que ocupa a caixa inteira do antigo (b), esticando até 1,35x"""
    if ap: tapa(im,b,A)
    t,c=VER[qual]; w=b[2]-b[0]; H=b[3]-b[1]; h=H-2*(r1+r2)-1; q=letra(t,h,c,ESC,r1,fora,r2,maior=maior,esp=esp)
    e=min(1.35,(w+folga)/q.shape[1]); g=q.copy(); g[...,:3]*=g[...,3:]/255; g=cv2.resize(g,(round(q.shape[1]*e),H),interpolation=cv2.INTER_CUBIC if e>1 else cv2.INTER_AREA).clip(0,255); al=g[...,3:]/255; g[...,:3]=np.where(al>.02,g[...,:3]/np.maximum(al,.02),0).clip(0,255)
    cola(im,g,(b[0]+b[2])/2,(b[1]+b[3])/2)
_W=[]
def limpo(im,b,s,x,y,col=None):
    """refaz a caixa b com o W sem letreiro (textura ie03_title_logo01 do The Ogre) na escala s em (x,y); fora dele, a cor da coluna col ou transparente"""
    if not _W:
        import img_ui as U; X=U.rotulos()[1]; _W.append(U.arr(X[3703],3).astype(np.uint8)[90:256,:300].astype(np.float32))
    w=_W[0].copy(); w[...,:3]*=w[...,3:]/255; w=cv2.resize(w,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); x0,y0,x1,y1=b
    for yy in range(y0,y1):
        for xx in range(x0,x1):
            v=w[yy-y,xx-x] if 0<=yy-y<w.shape[0] and 0<=xx-x<w.shape[1] else np.zeros(4); a=v[3]/255
            im[yy,xx]=(*(v[:3]+(1-a)*im[yy,col,:3]),255) if col is not None else (*(v[:3]/max(a,.01)).clip(0,255),v[3])
def ogro(im,A,b,b2,*w): limpo(im,b,*w); peq(im,A,'ogre',b2,1.3,.9,(150,40,140),ap=False,esp=.9)
def xs(i,A):
    """logotipos dentro dos jogos (números do img_ui)"""
    im=A.astype(float).copy()
    if i==879:
        im[:]=0; peq(im,A,'blizzard',(0,3,112,27),1.6,1.3,(170,215,250),ap=False,esp=1.2); peq(im,A,'fire',(20,35,102,60),1.6,1.3,(255,235,170),ap=False,esp=1.6)
    elif i==1134:
        im[:]=0; peq(im,A,'bomber',(50,3,204,36),2.2,1.4,(250,160,20),ap=False,esp=1.6); peq(im,A,'spark',(62,53,194,86),2.2,1.4,(190,215,20),ap=False,esp=2)
    elif i==3704:
        im[:,46:]=0; peq(im,A,'ogre',(48,8,228,34),1.9,1.3,(130,20,130),ap=False,esp=2.2)
    elif i in(3164,3165,3169): ogro(im,A,*(((286,51,398,68),(290,51,378,67),.545,259,2,412) if i==3169 else ((39,57,160,75),(44,57,140,74),.61,4,0,177)))
    return im
IDS=(879,1134,3704,3164,3165,3169)
def lenda(im,cx,cy,h,esc=1.):
    a=letra('A lenda de',h,CEU,(20,70,170),1.3*esc,(40,170,245),2.6*esc,.06,CB,maior=1.0); b=letra('Endou Mamoru',h*1.08,CEU,(20,70,170),1.3*esc,(40,170,245),2.6*esc,.06,CB,maior=1.05)
    cola(im,a,cx-6*esc,cy-h*.8); cola(im,b,cx+2*esc,cy+h*.72)
    # letras de novo por cima dos contornos vizinhos
    for t,k,x,y in (('A lenda de',h,cx-6*esc,cy-h*.8),('Endou Mamoru',h*1.08,cx+2*esc,cy+h*.72)):
        q=letra(t,k,CEU,(20,70,170),1.3*esc,None,0,.06,CB,maior=1.0 if t[0]=='A' else 1.05); cola(im,q,x,y)
def lanc(n,A,im):
    if n not in('title_plogo2_b01','title_plogo1_b01','title_logo1_t01','content_res_thumbnail_b01','common_loading_mes_t01'): return im
    if im is None: im=A.astype(float).copy()
    if n=='title_plogo2_b01':
        for y,y1,t,f in ((57,90,'fire',(255,255,255)),(160,194,'blizzard',(255,255,255))):
            im[y:y1+4,362:484]=0; c=dict(fire=VERM,blizzard=AZUL)[t]; q=letra(VER[t][0],23,c,f,1.1,ESC,1.5,larg=104,maior=1.1,esp=.8); cola(im,q,420,(y+y1)/2)
    elif n=='title_plogo1_b01':
        for t,b in (('spark',(147,40,221,55)),('bomber',(138,133,223,149)),): peq(im,A,t,b)
        ogro(im,A,(145,214,240,232),(147,215,221,230),.45,122,175)
    elif n=='title_logo1_t01':
        im[172:220,0:134]=0; lenda(im,66,196,13.6)
    elif n=='content_res_thumbnail_b01':
        for t,b,b2 in (('fire',(16,103,76,124),(17,104,75,124)),('blizzard',(92,103,158,124),(92,104,158,124)),('spark',(188,97,228,108),(188,97,228,108)),('bomber',(16,162,65,173),(16,162,65,173)),('ogre',(105,162,155,173),(107,162,151,173))):
            tapa(im,b,A); peq(im,A,t,b2,1,0,ap=False,esp=.5)
        tapa(im,(194,178,226,187),A); cola(im,letra('ENDOU MAMORU',4.6,BRANCO,(20,110,190),.5,larg=33,maior=1.05,inc=.05,esp=.2),210,182.5)
    elif n=='common_loading_mes_t01':
        tapa(im,(298,181,360,205),A); lenda(im,329,192,5.6,.55)
    return im

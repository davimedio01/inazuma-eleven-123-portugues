"""imagens com espanhol que as outras varreduras não pegaram (achadas por audita_img.py). Entram por cima das demais:
python img_resto.py -> img/z_resto.pkl; python img_resto.py ver -> z.png"""
import sys,os,glob,pickle,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
from base import *; from ctx import decode; from audita_img import tex; import logos
W='C:/Windows/Fonts/'; D='work/shared/levantamento/img/'
def fo(n,t): return ImageFont.truetype(W+n,t)
def masc(tam,t,f,x,y,anc='lm',lis=False,larg=None):
    """texto em cinza; larg = largura máxima (espreme)"""
    w=round(f.getlength(t))+4; h=f.size*2; m=Image.new('L',(w,h)); d=ImageDraw.Draw(m); d.fontmode='L' if not lis else '1'; d.text((2,h//2),t,font=f,fill=255,anchor='lm')
    if larg and w>larg: m=m.resize((larg,h),Image.LANCZOS); w=larg
    o=Image.new('L',tam); o.paste(m,(round(x-(w/2 if anc[0]=='m' else w if anc[0]=='r' else 2)),round(y-h/2))); return np.asarray(o)/255.
def cor(a,m,c):
    m=m[...,None]; al=a[...,3:]/255; r=m+al*(1-m); a[...,:3]=np.where(r>0,(np.array(c,float)*m+a[...,:3]*al*(1-m))/np.maximum(r,1e-6),a[...,:3]); a[...,3:]=r*255
def borda(m,r=1,cruz=False): return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_CROSS if cruz else cv2.MORPH_ELLIPSE,(2*r+1,)*2))
def limpa(a,b,m=None,r=3):
    """apaga na caixa b os pontos da máscara m (ou a caixa toda) refazendo o fundo"""
    x0,y0,x1,y1=b; k=np.zeros(a.shape[:2],np.uint8); k[y0:y1,x0:x1]=1 if m is None else m[y0:y1,x0:x1]; a[...,:3]=cv2.inpaint(a[...,:3].clip(0,255).astype(np.uint8),k,r,cv2.INPAINT_TELEA)
def chapa(a,b): x0,y0,x1,y1=b; a[y0:y1,x0:x1,:3]=np.median(a[y0:y1,x0:x1,:3].reshape(-1,3),0)
A=lambda im: np.asarray(im.convert('RGBA')).astype(float).copy()
BM={'N':('1001','1101','1101','1011','1011','1001'),'O':('0110','1001','1001','1001','1001','0110'),'o':('000','000','010','101','101','010'),'V':('101','101','101','101','101','010'),'v':('000','000','101','101','101','010'),
 'F':('111','100','110','100','100','100'),'e':('000','010','101','111','100','011'),'i':('1','0','1','1','1','1'),'t':('010','111','010','010','010','011'),'!':('1','1','1','1','0','1'),'S':('111','100','110','011','001','110'),'.':('0','0','1','0','0','0')}
def bit(a,t,x,y,c,esp=1):
    for q in t:
        for i,l in enumerate(BM[q]):
            for k,v in enumerate(l):
                if v=='1': a[y+i,x+k,:3]=c; a[y+i,x+k,3]=255
        x+=len(BM[q][0])+esp
def nome(e,j):
    a=A(e); f=fo('arial.ttf',14)
    for (x0,x1),t in (((0,46),'Aceitar'),((48,94),'Aceitar'),((96,124),'Sair'),((126,154),'Sair'),((156,210),'Nome')):
        q=a[80:94,x0:x1]; v=q[...,3]>0; ys=np.nonzero(v.any(1))[0]; esc=np.unique(q[v][:,:3].reshape(-1,3),axis=0,return_counts=True); bg=esc[0][esc[1].argmax()]; ink=(255,255,255) if t!='Nome' else (150,84,0)
        q[v]=(*bg,255); m=masc(e.size,t,f,(x0+x1)/2,87,'mm',larg=x1-x0-1); m[:80]=0; m[94:]=0; m[:,:x0]=0; m[:,x1:]=0; m*=a[...,3]>0; cor(a,m,ink)
    return a
def dados(e,j):
    a=A(j); chapa(a,(6,7,62,23)); m=masc(e.size,'Dados',fo('verdanab.ttf',11),34,14,'mm'); cor(a,np.roll(m,1,0)*.6,(110,110,110)); cor(a,m,(255,255,255)); return a
def novo(e,j):
    a=A(e); x0,x1=2,23; v=a[2:13,x0:x1,:3]; am=(v[...,0]>200)&(v[...,1]>150); c=np.median(v[am],0); esc=v.reshape(-1,3); un,ct=np.unique(esc,axis=0,return_counts=True); verde=np.median(a[3:12,30+15:60,:3].reshape(-1,3),0); v[:]=verde
    m=np.zeros((13+6,40,4)); bit(m,'Novo',4,5,(255,)*3); k=(m[...,3]>0).astype(np.float32); K=borda(k); 
    for q,cc in ((K,(60,40,0)),(k,c)):
        for y,x in zip(*np.nonzero(q)):
            if 2<=y-0<13 and x0<=x<x1: a[y-1,x,:3]=cc
    return a
def novo16(e,j):
    a=A(j); v=a[...,:3]; ver=(v[...,0]>150)&(v[...,1]<120); c=np.median(v[ver],0); v[:7][ver[:7]]=255; q=(v[:7]).min(2)<235; v[:7][q]=255; bit(a,'NOVO',0,0,c,0) if 0 else bit(a,'NOVO',0,1,c,1 if 0 else 0); return a
def feito(e,j):
    a=A(e); x0,x1,y0,y1=68,110,64,75; v=a[y0:y1,x0:x1,:3]; b=np.median(a[y0:y1,x0:x1,:3].reshape(-1,3)[(a[y0:y1,x0:x1,1].reshape(-1)<120)],0); v[:]=b; bit(a,'S.Feito!',76,66,(255,255,255)); return a
def ouvir(e,j):
    a=A(j); f=fo('arialbd.ttf',12)
    for y0,y1,tx,ct in ((0,29,(255,255,255),(20,70,120)),(33,61,(255,255,255),(120,160,225)),(64,95,(165,175,215),(45,60,120))):
        v=a[y0+4:y1-1,23:66]; v[:]=a[y0+4:y1-1,21:22] if 0 else a[y0+4:y1-1,66:67] if a[y0+10,66,3]>200 and y0==99 else np.median(a[y0+4:y1-1,63:66],1,keepdims=True)
        m=masc(e.size,'Ouvir',f,43,y0+15,'mm'); K=borda(m.astype(np.float32),1,True); cor(a,K*(a[...,3]>0),ct); cor(a,m,tx)
    return a
def condicoes(e,j):
    a=A(e); f=fo('arial.ttf',12); g=a[...,:3].min(2)
    for y0,y1,ls in ((20,42,('Vença a partida.',)),(48,72,('Vença por 3 gols de','diferença.')),(78,103,('Marque 5 gols ou mais','sem sofrer nenhum gol.'))):
        r=a[y0:y1,49:246,:3]; r[:]=np.median(r.reshape(-1,3),0)
        for i,t in enumerate(ls):
            y=(y0+y1)/2+(0 if len(ls)==1 else -6+13*i); m=masc(e.size,t,f,51,y,larg=194); cor(a,m,(240,255,240))
    return a
def erro(e,j):
    a=A(j)*0; m=masc(e.size,'Troca',fo('segoeui.ttf',13),32,7,'mm'); cor(a,m,(255,170,60))
    for t,y in (('Erro de',30),('conexão',50)):
        m=masc(e.size,t,fo('segoeui.ttf',14),1,y); cor(a,np.roll(m,1,1),(200,20,0)); cor(a,borda(m.astype(np.float32),1,True)*.9,(150,20,0)); cor(a,m,(255,255,255))
    return a
def curso(e,j):
    a=A(j); a[17:]=0
    for t,y in (('Escolha um dos',24),('6 treinos.',40)): cor(a,masc(e.size,t,fo('arialbd.ttf',14),1,y,larg=126),(255,255,255))
    return a
def falta(e,j):
    a=A(e); al=a[...,3]>60; cl=al&(a[...,:3].min(2)>200); col=cl[:,:].any(0); xs=np.nonzero(col)[0]; f=xs[0]
    while col[f]: f+=1          # fim da tinta do "¡"
    g=f
    while not col[g]: g+=1      # começo do F
    c=g-3; fim=np.nonzero(al.any(0))[0][-1]+1; q=a[:,c:fim].copy(); q[:,:1]*=0; ini=np.nonzero(al.any(0))[0][0]; a[:]=0; yb=np.nonzero(cl[:,g:g+6].any(1))[0][-1]+4; q[yb:]=0; x=(ini+fim-q.shape[1])//2; a[:,x:x+q.shape[1]]=q; return a
def episo(e,j):
    a=A(e); v=(a[...,3]>200)&(a[...,2]>130)&(a[...,0]>220); c=np.median(a[v][:,:3],0); k=(a[...,3]>200)&(a[...,2]<60); b=np.median(a[k][:,:3],0) if k.any() else (150,80,0)
    ys=np.nonzero((a[...,3]>0).any(1))[0]; g=np.split(ys,np.nonzero(np.diff(ys)>4)[0]+1)
    for q in g:
        y=q[0]
        for dy,dx in ((4,47),(4,48),(3,48),(3,49)):
            for ry in(-1,0,1):
                for rx in(-1,0,1):
                    if not v[y+dy+ry,dx+rx]: a[y+dy+ry,dx+rx]=(*b,255)
        for dy,dx in ((4,47),(4,48),(3,48),(3,49)): a[y+dy,dx]=(*c,255)
    return a
bola={0:50.5,104:154.5}
def troca(ie):
    def f(e,j):
        a=A(j); b=A(e); H=a.shape[0]; dif=(np.abs(a-b).max(2)>8).astype(np.uint8); dif[:,150:]=0
        L_=128 if ie<3 else 140; tp,bt=((0,104),(104,206)) if ie<3 else ((0,112),(128,230)); lim=min(L_,a.shape[1])
        T=lambda q: ((q[...,:3].min(2)>200)|(q[...,:3].max(2)<(45 if ie<3 else 0))|((ie==3)&(q[...,0]<60)&(q[...,2]<125)))&(q[...,3]>40)
        ta,tb=T(a),T(b); d_=dif>0; a0=a.copy(); al=np.minimum(a[...,3],b[...,3]); usa=d_&ta&~tb; a[usa]=b[usa]; perto=cv2.dilate(dif,np.ones((3,3),np.uint8))>0
        k=((d_&ta&tb)|(perto&~d_&ta&(a[...,:3].min(2)>200)))&(al>200); k=k.astype(np.uint8); a[:,:150,3]=al[:,:150]; cy=[]
        v=a[...,3]<=200; base=a[...,:3].clip(0,255).astype(np.uint8); base[v]=base[v]; kk=cv2.dilate(k,np.ones((3,3),np.uint8))&(perto|(k>0)).astype(np.uint8)&~v
        bom=(~v)&(kk==0); _,lb=cv2.distanceTransformWithLabels((~bom).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t_=np.zeros((lb.max()+1,3)); t_[lb[bom]]=a[bom][:,:3]; a[...,:3]=np.where((kk>0)[...,None],t_[lb],a[...,:3])
        for y0,y1 in (tp,bt):
            y,x=np.nonzero(dif[y0:y1,:lim]); cy.append((y0+y.min()+y0+y.max()+1)/2)
        if ie<3:
            Y,X=np.mgrid[0:a.shape[0],0:min(150,a.shape[1])]
            for (y0,y1),cx,lx,ls in (((0,104),141,40,range(33,128)),((104,206),10,117,range(0,117))):
                src=A(j); rows=np.nonzero(src[y0:y1,cx-(0 if cx<100 else 20),3]>0)[0]; t,bb=y0+rows[0],y0+rows[-1]; cy_=(t+bb)/2
                ys=np.nonzero(tb[y0:y1,:128]|ta[y0:y1,:128])[0]
                base=src[:,lx].copy(); 
                R=46.2; cyb=bola[y0]; d=np.hypot(X-cx,Y-cyb); fora=(d>R)&(Y>=y0)&(Y<y1)
                for x in ls: q=fora[:,x]; a[q,x]=base[q]
                den=(d<=R-1.8)&(Y>=y0)&(Y<y1); br=den&(a[:,:150,:3].min(2)>235)|den&(a[:,:150,:3].max(2)<45); br=cv2.dilate(br.astype(np.uint8),np.ones((3,3),np.uint8))>0; br&=den; g=a[:,:150]; ok=den&~br
                _,lb=cv2.distanceTransformWithLabels((~ok).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t2=np.zeros((lb.max()+1,3)); t2[lb[ok]]=g[ok][:,:3]; g[br,:3]=t2[lb][br]; g[den,3]=255
                an=(d>R-1.8)&(d<=R)&(Y>=y0)&(Y<y1)&(X<lim); g[an]=255
        else:
            br=np.zeros(dif.shape,bool); br[:,:lim]=((a[...,:3].min(2)>165)&(a[...,3]>100))[:,:lim]; br&=cv2.dilate(dif,np.ones((3,3),np.uint8))>0; br=cv2.dilate(br.astype(np.uint8),np.ones((3,3),np.uint8))>0; ok=~br&(a[...,3]>200)
            _,lb=cv2.distanceTransformWithLabels((~ok).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t2=np.zeros((lb.max()+1,3)); t2[lb[ok]]=a[ok][:,:3]; a[br,:3]=t2[lb][br]
        ft=fo('ariblk.ttf',52); S=(2*lim,120); m=masc(S,'TROCA',ft,lim,60,'mm',larg=198).astype(np.float32); K=borda(m,3)
        for i,c in enumerate(cy):
            y=round(c)-60; X=0 if i==0 else lim
            for q,cc in ((K,(16,16,16) if ie<3 else (24,40,100)),(m,(255,255,255))):
                z=np.zeros(a.shape[:2],np.float32); s=q[:,X:X+lim]; a0=max(0,y); a1=min(H,y+120); z[a0:a1,:lim]=s[a0-y:a1-y]; cor(a,z,cc)
        return a
    return f
def avisos(ls):
    CO={'v':(120,255,140),'l':(255,200,90),'z':(130,245,255),'b':(255,255,255)}
    def f(e,j):
        a=A(e); H=40 if len(ls)>1 else 14; x0=3 if len(ls)>1 else 16; ft=fo('arial.ttf',11); r=a[1:H-1,x0:254 if len(ls)>1 else 218]; v=r[...,3]>0; r[v,:3]=np.median(r[v][:,:3],0)
        for i,l in enumerate(ls):
            w=sum(ft.getlength(t) for _,t in l); x=(128-w/2) if len(ls)>1 else x0+2; y=(12+15*i) if len(ls)>1 else 6
            for c,t in l: m=masc(e.size,t,ft,x,y); m*=a[...,3]>0; cor(a,borda(m.astype(np.float32),1,True)*.55*(c!='b'),(60,10,10)); cor(a,m,CO[c]); x+=ft.getlength(t)
        return a
    return f
def itens(e,j):
    a=A(e); b=a[40:].copy(); a[:]=0; a[40:,90:]=b[:,90:]; f=fo('segoeui.ttf',12)
    for t,x,y in (('Itens especiais',1,6),('Membro especial Ogre',1,20),('Ogre',4,34)): cor(a,masc(e.size,t,f,x,y,larg=126),(255,255,255))
    return a
def conexao(e,j):
    a=A(e); r=a[56:90,13:103]; v=(r[...,3]>200)&(r[...,2]<235); 
    Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]]; z=(Y>=55)&(X>=10)&(X<=103); d=np.hypot(X-55.5,Y-46.5); a[z]=0; a[z&(d<=45)]=(0,104,184,255)
    m1=masc(e.size,'Conexão',fo('ariblk.ttf',16),58,64,'mm',larg=84); m2=masc(e.size,'especial',fo('ariblk.ttf',14),58,79,'mm',larg=72)
    cor(a,borda((m1+m2).clip(0,1).astype(np.float32),2),(255,255,255)); cor(a,m1,(225,30,100)); cor(a,m2,(16,16,24))
    x0,y0,x1,y1=25,32,88,54; k=np.zeros(a.shape[:2],np.uint8); k[y0:y1,x0:x1]=1; a[...,:3]=cv2.inpaint(a[...,:3].astype(np.uint8),k,3,cv2.INPAINT_TELEA); q=logos.letra('Ogre',15,((255,255,255),(238,150,190)),(18,18,30),1.6,(255,255,255),.8,esp=.8,maior=1.1,f=W+'ariblk.ttf'); logos.cola(a,q,57,42); return a
def tres(e,j):
    a=A(e)
    for q,b in (('spark',(26,52,96,68)),('bomber',(152,52,232,68)),('ogre',(278,50,404,68))): logos.peq(a,a,q,b,1.2,.9,(255,255,255),esp=2.2 if q!='ogre' else 2.6)
    return a
def pagina(e,j):
    a=A(e); az=(24,40,120)
    for b in ((94,25,220,77),(8,98,312,147),(12,155,310,194)):
        x0,y0,x1,y1=b; r=a[y0:y1,x0:x1,:3]
        if b[0]==94:
            k=8; t=Image.new('L',(e.width*k,e.height*k)); ImageDraw.Draw(t).polygon([(x*k,y*k) for x,y in ((88,22),(94,34),(96,45),(96,52),(93,61),(80,61),(96,71),(115,78),(157,85),(200,78),(222,71),(238,61),(224,61),(222,52),(222,45),(224,34),(228,22))],fill=255)
            t=np.asarray(t.resize(e.size,Image.LANCZOS))/255.; hal=(t<=.5)&(a[...,:3].min(2)>225); hal[:26]=0; hal[40:]=0; hal[:,:85]=0; hal[:,232:]=0
            for y,x in zip(*np.nonzero(hal)): a[y,x,:3]=a[y,84 if x<157 else 234,:3]
            cor(a,t,(255,250,0)); continue
        for y in range(y0,y1): l=a[y,x0:x1,:3]; cl=l[l.min(1)>170]; a[y,x0:x1,:3]=np.median(cl,0) if len(cl) else a[y-1,x0:x1,:3]
    a[75:98,82:112,:3]=a[75:98,81:82,:3]; logos.peq(a,a,'spark',(56,5,160,24),1.4,.8,(255,240,90)); logos.peq(a,a,'bomber',(162,5,278,24),1.4,.8,(255,240,90)); logos.peq(a,a,'ogre',(84,77,234,97),1.4,.8,(255,255,255))
    a[152:168,8:26]=A(e)[152:168,8:26]
    P=lambda t,n,x,y,c,anc='mm',l=None: cor(a,masc(e.size,t,fo('arialbd.ttf',n),x,y,anc,larg=l),c)
    P('Time para duelos',13,157,32,(20,40,230),l=116); [P(t,11,157,46+12*i,(120,130,20)) for i,t in enumerate(('Personagens','Técnicas especiais','Níveis etc.'))]
    [P(t,12,160,107+16*i,az,l=300) for i,t in enumerate(('Com a conexão especial Ogre, você ganha','jogadores e itens especiais de acordo com o seu','time para duelos do Spark ou do Bomber.'))]
    [P(t,11,168,166+16*i,az,l=282) for i,t in enumerate(('Monte um time para duelos com quem você mais','gosta e descubra outras surpresas da conexão!'))]
    return a
def comunica(e,j,P):
    """botão do título do IE1: cada estado ocupa 20 linhas; o til e a cedilha têm de caber nelas"""
    a=A(P); f=fo('arialbd.ttf',14)
    a[76:]=0; f=fo('arialbd.ttf',15)
    for y,esc in ((80,(98,98,98)),(100,(178,178,178))):
        a[y:y+20]=0; z=np.zeros((20,e.width,4)); m=masc((e.width,20),'COMUNICAÇÃO',f,64,10,'mm',larg=100); ys=np.nonzero(m.max(1)>.2)[0]; m=np.roll(m,round(9.5-(ys[0]+ys[-1])/2),0)
        cor(z,borda(m.astype(np.float32),1),esc); cor(z,m,(255,255,255)); a[y:y+20]=z
    return a
O3='inazuma3_ogre/data_iz/'; I3='inazuma3/data_iz/'
LET={'T':('#####',)+('  #  ',)*7,'r':('   ','   ','   ','#.#','##.','#..','#..','#..'),'o':('    ','    ','    ',' ## ','#  #','#  #','#  #',' ## '),'c':('   ','   ','   ',' ##','#  ','#  ','#  ',' ##'),
 'a':('    ','    ','    ','### ','   #',' ###','#  #',' ###'),'m':('     ','     ','     ','## # ','# # #','# # #','# # #','# # #'),'e':('    ','    ','    ',' ## ','#  #','####','#   ',' ###'),'b':('#   ','#   ','#   ','### ','#  #','#  #','#  #','### '),
 's':('   ','   ','   ',' ##','#  ',' # ','  #','## '),' ':('  ',)*8}
def membros(e,j,P):
    a=A(P); a[:16,:,3]=0; m=np.zeros(a.shape[:2],np.uint8); t='Trocar membros'; x=(a.shape[1]-sum(len(LET[q][0])+1 for q in t))//2
    for q in t:
        for i,l in enumerate(LET[q]):
            for k,v in enumerate(l): m[5+i,x+k]=v=='#'
        x+=len(LET[q][0])+1
    b=borda(m,1,True)>0; a[b]=(0,0,0,255); a[m>0]=(255,180,74,255); return a
COMP=(comunica,membros)
T={('inazuma1/data_iz/a_menu/select_player_b.arc','ie01_menu_sel_p_mes_b03.tga'):membros,(O3+'a_menu/wireless_b.arc','ie03_wireless_b_trade02.tga'):erro,(O3+'a_menu/wireless_b.arc','ie03_wireless_b_trade10.tga'):troca(3),('inazuma1/data_iz/a_menu/wireless_b.arc','ie01_wireless_b_trade10.tga'):troca(1),('inazuma2/data_iz/a_menu/wireless_b.arc','ie02_wireless_b_trade10.tga'):troca(2),
 ('inazuma2/data_iz/a_game/game_obj_b.arc','ie02_game_foul_f_b01.tga'):falta,(O3+'a_event/stage_title_b.arc','ie03_stage_title_p02.tga'):episo,('inazuma2/data_iz/a_game/game_formation_b.arc','ie02_formation_btn_b01.tga'):dados,
 (O3+'a_menu/extra_team_b.arc','ie03o_menu_ext_team_caution_b02.tga'):avisos(((('b','Só com Inazuma Eleven 3: '),('v','Spark'),('b',' e '),('l','Bomber'),('b','.')),(('b','Não disponível no '),('z','The Ogre'),('b','.')))),
 (O3+'a_menu/extra_team_b.arc','ie03o_menu_ext_team_caution_b01.tga'):avisos(((('b','Só com Inazuma Eleven 3: '),('z','The Ogre'),('b','.')),(('b','Não disponível no '),('v','Spark'),('b',' nem no '),('l','Bomber'),('b','.')))),
 (O3+'a_menu/extra_team_b.arc','ie03o_menu_ext_team_caution_b03.tga'):avisos(((('b','Não disponível no '),('z','The Ogre'),('b','.')),)),
 (O3+'a_menu/training_f_menu_b.arc','ie03_menu_training_f_m_b_un01.tga'):curso,(I3+'a_menu/battle_member_b.arc','ie03_menu_member_tec_learn_b01.tga'):novo,(I3+'a_game/game_result_b.arc','ie03_result_tec_learning_b01.tga'):novo,
 (I3+'a_menu/extra_b.arc','ie03_menu_extra_parts_b01.tga'):feito,(I3+'a_menu/extra_b.arc','ie03_menu_extra_terms_b01.tga'):condicoes,('inazuma1/data_iz/a_menu/name_b.arc','ie01_menu_name_b_font_hira01.tga'):nome,
 (O3+'a_game/game_command_select_b.arc','ie03_command_mcu_input_b01.tga'):lambda e,j:A(j),(O3+'a_game/battle_start_b.arc','ie03o_battle_start_new_b01.tga'):novo16,(O3+'a_menu/collection_b.arc','ie03_collection_b_bgmdn_b00.tga'):ouvir,
 (O3+'a_menu/23pl_t.arc','ie03_ogpl_t_piup_bg10.tga'):tres,(O3+'a_menu/23pl_b.arc','ie03_23pl_sc_psdn_t01.tga'):itens,(O3+'a_menu/23pl_b.arc','ie03o_wpd_w04.tga'):pagina,(O3+'a_menu/23pl_b.arc','ie03_ogpl_it_pldn_t00.tga'):conexao,('inazuma1/data_iz/a_title/title_b.arc','ie01_title_b_btn_font.tga'):comunica}
CACHE='work/shared/levantamento/z_resto_base.pkl'
def base_():
    """texturas de partida: espanhol, japonês e a atual em português (outro gerador pode já ter mexido nela)"""
    if not os.path.exists(CACHE):
        fa,jp=Fa(ES),Fa(JP); G={}
        for f in glob.glob(D+'*.pkl'):
            if 'z_resto' not in f: G.update({k:v for k,v in pickle.load(open(f,'rb')).items() if k in {p for p,_ in T}})
        c={}
        for p in {p for p,_ in T}:
            e=fa.read(p); q=G.get(p) or e; c[p]=(q,jp.index[p][1],tex(e),tex(jp.read(p)),tex(q))
        pickle.dump(c,open(CACHE,'wb'))
    return pickle.load(open(CACHE,'rb'))
def gera(ii=None):
    c=base_(); o={}
    for i,((p,n),f) in enumerate(T.items()):
        if ii is not None and i not in ii: continue
        _,_,e,j,q=c[p]; E_,J,P=decode(e[n]),decode(j[n]) if n in j else None,decode(q[n]); r=Image.fromarray((f(E_,J,P) if f in COMP else f(E_,J)).clip(0,255).round().astype(np.uint8),'RGBA')
        if q[n]!=e[n] and f not in COMP: assert n.endswith('trade10.tga'),n; r.paste(P.crop((150,0,*P.size)),(150,0))
        o[p,n]=(E_,r)
    return o
if __name__=='__main__':
    o=gera(eval(sys.argv[2]) if sys.argv[2:] else None)
    if 'ver' in sys.argv:
        im=Image.new('RGB',(1900,2000),(90,110,140)); x=y=lin=0
        for (p,n),(a,b) in o.items():
            z=1.5 if a.width>256 else 2
            for q in (a,b):
                q=q.resize((int(q.width*z),int(q.height*z)),0)
                if x+q.width+6>1900: x=0; y+=lin; lin=0
                im.paste(q,(x,y),q); x+=q.width+6; lin=max(lin,q.height+6)
        im.crop((0,0,1900,min(2000,y+lin))).save('work/shared/levantamento/z.png'); print(y+lin); raise SystemExit
    from img_junta import um; import collections; c=base_()
    t=collections.defaultdict(dict); [t[p].__setitem__(n,(b.size,b.tobytes())) for (p,n),(_,b) in o.items()]; r={p:um((p,c[p][0],c[p][1],q))[1] for p,q in t.items()}
    pickle.dump(r,open(D+'z_resto.pkl','wb')); print(len(r),'arquivos',len(o),'texturas')

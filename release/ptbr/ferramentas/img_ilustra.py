"""ilustrações da história (demo_bg do IE1 e demobg do IE3) com texto desenhado: cadernos, tabelas de torneio, jornal e cartas.
python img_ilustra.py [filtro] -> il.png (antes | depois)"""
import sys,re,json
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
from base import *; from ctx import decode
from ie123kit.nucleo.graficos.texturas import iter_ctpk
F='C:/Windows/Fonts/'; MAO,PRT,INK=F+'segoeprb.ttf',F+'segoepr.ttf',F+'Inkfree.ttf'
D1='inazuma1/data_iz/a_data_replace/demo_bg/data/ie01_'; D3='inazuma3_ogre/data_iz/a_data_replace/demobg/data/ie03o_'
K=6
def poli(a,pts):
    m=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(m,[np.round(np.array(pts)).astype(np.int32)],1); return m>0
def apaga(a,pts,cond,dil=1,raio=3):
    """apaga por preenchimento os pontos que atendem a cond dentro do polígono"""
    p=poli(a,pts); m=(cond(a.astype(int))&p).astype(np.uint8)
    if dil: m=cv2.dilate(m,np.ones((2*dil+1,)*2,np.uint8))&p
    return cv2.inpaint(a,m.astype(np.uint8),raio,cv2.INPAINT_TELEA)
def chapeu(t,k=9):
    """traços finos mais escuros que o papel em volta"""
    def f(c):
        g=c.sum(2).astype(np.float32)/3; g=cv2.copyMakeBorder(g,8,8,8,8,cv2.BORDER_REPLICATE); return (cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((k,k),np.uint8))-g)[8:-8,8:-8]>t
    return f
escuro=lambda lim: lambda c: c.max(2)<lim
def texto(a,t,fonte,tam,pts,cor,cont=None,ec=0,alfa=1,larg=None,incl=0,anc='m',esp=0):
    """escreve t ao longo da linha de base pts (2 pontos = reta, 3 = curva); larg = estica/aperta para caber; incl = inclinação da letra; anc m/l"""
    f=ImageFont.truetype(fonte,int(tam*K)); P=np.array(pts,float); s=np.linspace(0,1,200)[:,None]
    C=P[0]*(1-s)+P[1]*s if len(P)==2 else P[0]*(1-s)*(1-2*s)+P[1]*4*s*(1-s)+P[2]*s*(2*s-1)
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; W=f.getlength(t)/K+esp*(len(t)-1); ex=min(1,(larg or d[-1])/W); x=(d[-1]-W*ex)/2 if anc=='m' else 0
    H,L=a.shape[:2]; M=np.zeros((H,L)); B=np.zeros((H,L)); g=K; alt=int(tam*K*2.2)
    for i,c in enumerate(t):
        w=f.getlength(t[:i+1])/K-f.getlength(t[:i])/K
        q=x+w*ex/2; k=min(198,max(0,np.searchsorted(d,q)-1)); u=C[k+1]-C[k]; u/=np.hypot(*u); v=np.array([-u[1],u[0]]); o=C[0]+(C[-1]-C[0])/d[-1]*q if q>d[-1] or q<0 else np.array([np.interp(q,d,C[:,0]),np.interp(q,d,C[:,1])])
        if c!=' ':
            n=int(w*K)+4*K; im=Image.new('L',(n,alt)); dr=ImageDraw.Draw(im); y0=int(alt*.68); dr.text((2*K,y0),c,font=f,fill=255,anchor='ls')
            imb=None
            if cont is not None: imb=Image.new('L',(n,alt)); ImageDraw.Draw(imb).text((2*K,y0),c,font=f,fill=255,anchor='ls',stroke_width=int(ec*K))
            U=u*ex/K; V=(v+u*incl)/K; org=o-U*(2*K+w*K/2)-V*y0; T=np.array([[U[0],V[0],org[0]],[U[1],V[1],org[1]]]); S=4; T2=T*S
            for src,dst in ((im,0),(imb,1)):
                if src is None: continue
                r=cv2.warpAffine(np.asarray(src),T2,(L*S,H*S),flags=cv2.INTER_AREA); r=cv2.resize(r,(L,H),interpolation=cv2.INTER_AREA)/255.
                if dst: B=np.maximum(B,r)
                else: M=np.maximum(M,r)
        x+=(w+esp)*ex
    r=a.astype(float)
    if cont is not None: r+= (np.array(cont,float)-r)*(B*alfa)[...,None]
    r+=(np.array(cor,float)-r)*(np.minimum(1,M*1.15)*alfa)[...,None]
    return r.clip(0,255).round().astype(np.uint8)
def q(*p,y=28,z=2): return [(a/z,b/z+y) for a,b in p]          # coordenadas das folhas ampliadas 2x
def c0101(a,j):
    M=(88,32,18); a=apaga(a,q((78,60),(316,20),(598,240),(345,302),(200,165)),lambda c:(c.max(2)<150)&(c[...,0]>c[...,2]+25),2,4)
    a=texto(a,'Caderno de',MAO,17,q((120,92),(330,54)),M); a=texto(a,'treinos especiais',MAO,15,q((198,172),(425,116)),M); a=texto(a,'secretos',MAO,15,q((240,206),(462,150)),M)
    return texto(a,'do Daisuke',MAO,17,q((350,282),(550,238)),M)
def c0102(a,j):
    C=(96,52,38); a=apaga(a,q((0,455),(100,425),(230,420),(238,440),(110,462),(0,535),y=28-187),lambda c:(c.max(2)<150),1); a=apaga(a,q((255,440),(330,375),(365,375),(365,395),(262,470),y=28-187),lambda c:(c.max(2)<165),1)
    a=apaga(a,q((280,480),(330,430),(430,385),(530,372),(535,420),(430,445),(345,482),(305,514),y=28-187),lambda c:(c.max(2)<150),2,4); a=apaga(a,q((490,425),(560,425),(560,452),(490,452),y=28-187),lambda c:(c.max(2)<175),1)
    y=28-187
    for c in (((0,506),(50,472),(110,452),(236,440)),((0,532),(60,498),(140,470))):   # o risco vermelho, que o apagador comeu
        l=np.round(np.array(q(*c,y=y))*8).astype(np.int32); m=np.zeros(a.shape[:2],np.uint8); cv2.polylines(m,[l],False,255,2,cv2.LINE_AA,3); m=m[...,None]/255.*.8; a=(a*(1-m)+np.array((205,92,78))*m).round().astype(np.uint8)
    a=texto(a,'1º truque: defender',PRT,8,q((2,492),(105,447),(232,436),y=y),C); a=texto(a,'todos os chutes!',PRT,8,q((4,524),(75,482),(150,460),y=y),C)
    a=texto(a,'E por último...',PRT,8,q((262,458),(368,388),y=y),C); a=texto(a,'Concentre energia!',MAO,14,q((292,500),(400,436),(524,408),y=y),(84,30,22)); return texto(a,'Legal!',PRT,7,q((498,444),(558,444),y=y),C)
def nomes(a,L,cor,cima,dy=0,tam=6.9):
    for t,x0,y0,x1,y1,g in L:
        if t is None: continue
        P=np.array(q((x0,y0),(x1,y1),y=28-dy)); u=P[1]-P[0]; u/=np.hypot(*u); v=np.array([-u[1],u[0]])*g
        a=apaga(a,[P[0]-v-u*2,P[0]+v-u*2,P[1]+v+u*3,P[1]-v+u*3],lambda c:(c.max(2)<172)&(c.max(2)-c.min(2)<52),1)
        n=np.array([-u[1],u[0]])*2.4; a=texto(a,t,F+'verdanab.ttf',tam,[P[0]+n,P[1]+u*6+n],cor,anc='l')
    return a
def titulo(a,l1,l2,p1,p2,area,lim):
    a=apaga(a,area,lambda c:(c.max(2)<lim)|(c.min(2)>222),2,4); T=(72,56,84)
    a=texto(a,l1,F+'verdanab.ttf',10,p1,T,(250,248,244),1.3); return texto(a,l2,F+'verdanab.ttf',9,p2,T,(250,248,244),1.3)
def caixa(a,pts,t,linha,tam):
    a=a.copy(); p=[tuple(v) for v in pts]; b=Image.new('RGB',(320*4,240*4)); m=Image.new('L',(320*4,240*4)); d=ImageDraw.Draw(b); k=[(x*4,y*4) for x,y in p]
    d.polygon(k,fill=(250,240,230)); d.line(k+[k[0]],fill=(206,52,48),width=5); ImageDraw.Draw(m).polygon(k,fill=255); ImageDraw.Draw(m).line(k+[k[0]],fill=255,width=5)
    b=np.asarray(b.resize((320,240),Image.BOX)).astype(float); mm=np.asarray(m.resize((320,240),Image.BOX))[...,None]/255.; h=a[:240,:320]; bb=np.where(mm>0,b/np.maximum(mm,1e-3),0).clip(0,255); a[:240,:320]=(h*(1-mm)+bb*mm).round().astype(np.uint8)
    for s,(l,tt) in zip(t,zip(linha,tam)): a=texto(a,s,F+'verdanab.ttf',tt,l,(200,44,44))
    return a
def c0301(a,j):
    N=(84,66,88)
    L=[('Teikoku G.',46,222,20,300,6),('Kofun',82,228,62,296,6),('Ryuuguu',114,232,86,310,6),('Biyuutei',154,240,130,312,6),('Hokutosei',194,246,172,330,6),('Takarajima',234,248,212,336,6),('Ooedo',268,250,250,312,6),('Inshou',308,254,302,312,6),('Okaruto',344,260,338,324,6),('Bousou',384,264,370,334,6),('Shuuyou',418,264,414,334,5),(None,)*6,('Nosei',508,270,500,322,5),('Mikage',538,270,528,326,6)]
    a=nomes(a,L,N,0)
    a=titulo(a,'Football Frontier','Eliminatórias regionais',q((252,24),(458,34)),q((236,50),(484,66)),q((205,0),(500,8),(500,72),(400,72),(255,60),(205,62)),118)
    return caixa(a,q((262,68),(414,84),(404,126),(256,110)),('Vaga no','torneio nacional'),(q((268,88),(404,102)),q((262,105),(402,120))),(7.4,7.4))
def c0701(a,j):
    N=(84,66,88); y=187
    L=[('Senbayama',50,592,28,664,6),('Metoro',82,600,60,652,6),(None,)*6,('Sengoku I.',146,604,124,678,5),('Mirai K.',176,612,156,690,6),('Zeroshiki',208,614,186,684,6),('Kidokawa',240,616,226,688,6),('Alps',270,624,260,664,6),('Sabanna',304,636,294,680,6),('Teikoku G.',342,636,318,718,6),('Nousankou',376,638,364,690,6),('Koufuku',410,640,400,690,6),('Takamag.',436,642,424,710,6),('Dainosou',474,644,462,700,6),('Karibian',508,648,494,718,6),('Daikyojin',540,648,532,704,6)]
    a=nomes(a,L,N,0,y); a=titulo(a,'Football Frontier','Tabela do torneio nacional',q((214,396),(424,410),y=28-y),q((184,422),(500,444),y=28-y),q((180,374),(505,374),(505,448),(400,452),(268,436),(180,430),y=28-y),112)
    return caixa(a,q((262,438),(412,460),(398,486),(270,472),y=28-y),('Campeão',),(q((272,466),(400,478),y=28-y),),(8,))
def tecnica(a,y,p,ps,lim,area,cont):
    M=(74,62,46); a=apaga(a,area,chapeu(11),1); a=texto(a,'Inazuma Otoshi',INK,17,p,M); a=texto(a,'Inazuma Otoshi',INK,17,p,M)
    for t,l in zip(cont,ps): a=texto(a,t,PRT,7.6,l,M)
    return a
def c0302(a,j):
    return tecnica(a,0,q((270,100),(545,152)),(q((200,118),(552,190)),q((184,140),(512,206)),q((168,160),(330,196))),128,q((262,62),(400,95),(545,142),(542,188),(505,206),(430,196),(330,186),(315,205),(167,170),(181,140),(199,104),(258,100)),('Técnica combinada de 2 jogadores:','um que pule muito alto e outro','de corpo robusto!'))
def c0303(a,j):
    y=28-187; return tecnica(a,0,q((306,412),(500,456),y=y),(q((258,424),(508,488),y=y),q((246,444),(470,496),y=y),q((234,462),(340,490),y=y)),128,q((300,384),(384,394),(396,410),(430,412),(504,444),(504,468),(470,498),(462,492),(400,490),(345,480),(330,492),(228,462),(250,415),(296,412),y=y),('Técnica combinada de 2 jogadores:','um que pule muito alto e outro','de corpo robusto!'))
def c0501(a,j):
    y=28-374; Z=F+'timesbd.ttf'
    a=a.copy(); a=apaga(a,q((52,824),(462,780),(462,832),(54,884),y=y),lambda c:(c[...,1]>105),2,4); a=texto(a,'Grande vitória do Shuuyou!',Z,19,q((58,866),(458,814),y=y),(255,250,250),incl=0,larg=198)
    a=apaga(a,q((418,850),(478,850),(520,1100),(498,1112),(452,1040),(436,1030),y=y),lambda c:(c.max(2)<150),2,4)
    a=texto(a,'Os otakus arrasam o Raimon',Z,10.5,q((462,856),(504,1106),y=y),(40,40,44),anc='l'); a=texto(a,'por goleada de 10 a 0.',Z,10.5,q((426,852),(456,1036),y=y),(40,40,44),anc='l')
    a=apaga(a,q((510,858),(588,858),(588,965),(545,985),(515,985),y=y),lambda c:(c[...,2]<190)|(c.min(2)>215),2,4)
    a=texto(a,'Jornal do',F+'verdanab.ttf',10,q((558,862),(570,972),y=y),(28,34,48),(240,244,250),.8); return texto(a,'futebol jovem',F+'verdanab.ttf',9.4,q((520,860),(534,984),y=y),(28,34,48),(240,244,250),.8)
CARTA=json.load(open('work/shared/levantamento/leg/cartas.json',encoding='utf8'))['CARTA']   # texto completo fica fora do Git
def c0601(a,j):
    y=28-561; e=apaga(a,q((190,1118),(326,1166),(466,1192),(390,1330),(326,1478),(176,1470),(46,1410),(110,1262),y=y),chapeu(12),1,3)
    for i,t in enumerate(CARTA):
        s=i/16; x0=190-150*s; y0=1146+262*s; lg=(262-(0 if i<4 else 0)); x1=x0+lg*1.0; e=texto(e,t,MAO,5.4,q((x0,y0),(x1,y0+54),y=y),(44,46,44),anc='l',alfa=.95)
    return e
def c3t0802(a,j):
    M=(112,52,36); R=lambda *p:[(x/2,(v-486)/2) for x,v in p]
    a=apaga(a,R((338,566),(385,560),(480,660),(482,716),(388,732),(384,790),(364,866),(290,866),(172,762),(196,708),(262,640),(285,606)),lambda c:(c[...,0]<172)&(c[...,0]>c[...,2]+35),2,4)
    a=texto(a,'Último',MAO,30,R((292,632),(470,712)),M,incl=-.25); return texto(a,'caderno',MAO,28,R((196,742),(372,846)),M,incl=-.25)
CARTA3=json.load(open('work/shared/levantamento/leg/cartas.json',encoding='utf8'))['CARTA3']   # texto completo fica fora do Git
def carta3(a,j):
    R=lambda *p:[(x/2,(v-972)/2) for x,v in p]; g=a.astype(int).max(2); lum=np.median(g[100:130,150:200]); lim=lum*.80
    area=R((452,1002),(612,1212),(470,1262),(330,1340),(212,1350),(160,1240),(72,1115),(290,1100)); bola=R((198,1312),(234,1312),(234,1346),(198,1346))
    pb=poli(a,bola); a=apaga(a,area,lambda c:(c.max(2)<lim)&~pb,1,3); cor=(96,)*3 if lum>150 else (44,40,36)
    for i,t in enumerate(CARTA3):
        s=i/10; x0=424-248*s; y0=1030+92*s; dx,dy=(118,196) if i<6 else (112,194); a=texto(a,t,MAO,6.6,R((x0,y0),(x0+dx,y0+dy)),cor,anc='l')
    return texto(a,'Mamoru',MAO,7.4,R((176,1262),(212,1322)),cor,anc='l')
def limpa(a,j,pts,t=30,dil=1,raio=3):
    """apaga só o que muda entre a arte espanhola e a japonesa (= as letras das duas)"""
    d=(np.abs(a.astype(int)-j.astype(int)).max(2)>t).astype(np.uint8); m=(cv2.dilate(d,np.ones((2*dil+1,)*2,np.uint8))>0)&poli(a,pts); o=a.copy()
    for y,x in np.argwhere(m):          # mediana do fundo em volta, sem contar as linhas brancas da moldura
        for k in (4,7,11):
            ys,xs=slice(max(0,y-k),y+k+1),slice(max(0,x-k),x+k+1); v=a[ys,xs][~m[ys,xs]]
            if len(v)>=20: break
        if len(v): l=v.astype(int).sum(1); o[y,x]=np.median(v[l<=np.percentile(l,60)],0)
    return o
def cor_de(c,f):
    """cor das letras de um trecho: verde/amarela se houver, senão a mais clara"""
    k=c[(c[:,1]>c[:,2]+45)]
    if len(k)>14: k=k[k[:,1]>=np.percentile(k[:,1],80)]; return np.median(k,0)
    l=c.sum(1); return np.median(c[l>=np.percentile(l,95)],0)
TAB=[('Japão','Inazuma Japan'),('Austrália','Big Waves'),('Tailândia','Southern Cross'),('Catar','Desert Lion'),('Coreia','Fire Dragon'),('Uzbequistão','Red Viper'),('China','Last Emperor'),('Arábia Saudita','The Barracuda')]
def tabela(a,j):
    b=a.copy(); YS=((11,26,33,49),(61,76,83,99),(141,156,163,179),(191,206,213,229))
    for k,(p,t) in enumerate(TAB):
        x0,x1=(29,118) if k<4 else (203,290); r=YS[k%4]
        for s,(y0,y1) in ((p,r[:2]),(t,r[2:])):
            c=a[y0:y1,x0:x1].reshape(-1,3).astype(int); lum=c.sum(1); cor=cor_de(c,None); esc=np.median(c[lum<=np.percentile(lum,3)],0); f=np.median(a[y0:y1,x0:x1].astype(int),(0,1))
            b=limpa(b,j,[(x0,y0),(x1-1,y0),(x1-1,y1-1),(x0,y1-1)],24)
            b=texto(b,s,F+'verdana.ttf',10.5,[(x0+1,y1-4),(x1-1,y1-4)],cor,esc,.7)
    o=b.copy(); X0,X1,Y0,Y1=138,182,84,110      # por trás do letreiro: passagem suave entre a linha de cima e a de baixo
    alto=a[Y0,X0:X1].astype(float); baixo=a[Y1,X0:X1].astype(float); baixo[18:26]=(baixo[14]+baixo[29])/2
    for y in range(Y0,Y1): o[y,X0:X1]=alto+(baixo-alto)*(y-Y0)/(Y1-Y0)
    o[107:Y1,X0+18:X0+26]=a[111:114,X0+18:X0+26]
    return texto(o,'Campeão',F+'arialbd.ttf',13,[(131,104),(189,104)],(255,250,240),(200,16,16),1.4)
def dobra(a,j):
    R=lambda *p:[(x/2,v/2) for x,v in p]; b=a.copy()
    L=[('Japão',(200,92),(262,110),9),('Inazuma Japan',(172,110),(262,140),7),('Austrália',(158,148),(240,172),9),('Big Waves',(150,180),(228,206),8),('Tailândia',(104,240),(184,278),9),('Southern Cross',(82,270),(182,310),7),('Catar',(76,324),(136,350),9),('Desert Lion',(32,340),(150,386),8),
       ('Coreia',(452,156),(516,176),9),('Fire Dragon',(404,168),(530,206),8),('Uzbequistão',(410,220),(500,244),9),('Red Viper',(374,236),(498,278),8),('China',(374,336),(428,356),9),('Last Emperor',(316,346),(440,392),8),('Arábia Saudita',(306,392),(412,430),9),('The Barracuda',(292,424),(394,464),8)]
    for t,p,r,tam in L:
        P=np.array(R(p,r)); u=P[1]-P[0]; u/=np.hypot(*u); v=np.array([-u[1],u[0]]); ar=[P[0]-v*7.5-u*2,P[1]-v*7.5+u*1,P[1]+v*6+u*1,P[0]+v*6-u*2]; m=poli(a,ar); c=a[m].astype(int); f=np.median(c,0); cor=cor_de(c,f)
        b=limpa(b,j,ar,22); b=texto(b,t,F+'verdana.ttf',tam,[P[0]+v*3.4,P[1]+v*3.4],cor,np.percentile(c,4,axis=0),.5)
    ar=R((262,190),(338,210),(334,242),(256,222)); b=limpa(b,j,ar,30,2); return texto(b,'Campeão',F+'arialbd.ttf',10,R((256,214),(336,234)),(255,240,235),(200,24,24),1.2)
OBRA={D1+'cut0101':c0101,D1+'cut0102':c0102,D1+'cut0301':c0301,D1+'cut0302':c0302,D1+'cut0303':c0303,D1+'cut0501':c0501,D1+'cut0601':c0601,D1+'cut0701':c0701,D3+'c3t0203':dobra,D3+'c3t0802':c3t0802,D3+'c3t1004':carta3,D3+'c3t1011':carta3,**{D3+f'tn0{k}':tabela for k in (0,2,4,6,8)}}
def uma(x,p): return next(iter(iter_ctpk(x.read(p+'.arc'))))
def gera(fa,jp,so=''):
    o={}
    for p,f in OBRA.items():
        if not re.search(so,p): continue
        t=uma(fa,p); im=decode(t.blob); A=np.array(im); r=A.copy(); J=np.array(decode(uma(jp,p).blob))[...,:3]; B=A[...,:3].copy()
        if '/ie01_' in p:      # as faixas pretas de cima e de baixo não podem escorrer para dentro
            for x in (B,J): x[:30]=x[30]; x[209:]=x[208]
        r[...,:3]=f(B,J); r[240:]=A[240:]; r[:,320:]=A[:,320:]
        if '/ie01_' in p: r[:30]=A[:30]; r[209:]=A[209:]
        o[p+'.arc',t.nombre]=(t.blob,Image.fromarray(r))
    p=D3+'mpd_m01'
    if re.search(so,p):   # a mesma arte já foi refeita para o IE1 e o IE2
        import pickle; q_=pickle.load(open('work/shared/levantamento/img/ui.pkl','rb'))[D1+'mpd_m01.arc']; s=next(iter(iter_ctpk(q_))); t=uma(fa,p); im=decode(s.blob); assert im.size==decode(t.blob).size; o[p+'.arc',t.nombre]=(t.blob,im)
    return o
if __name__=='__main__':
    e=Fa(ES); r=gera(e,Fa(JP),sys.argv[1] if len(sys.argv)>1 else ''); n=len(r); o=Image.new('RGB',(1290,486*n))
    for i,((p,_),(b,im)) in enumerate(r.items()):
        for k,x in enumerate((decode(b),im)): o.paste(x.convert('RGB').crop((0,0,320,240)).resize((640,480),3),(k*646,i*486))
    o.save('work/shared/levantamento/il.png'); print(n)

"""créditos em português: menu da coletânea (.lzs), tela da abertura, créditos finais do IE1 e nomes de música do IE2 e do IE3.
python img_creditos.py ver -> folhas cr<k>.png"""
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from base import *; from ctx import decode,metadata
from ie123kit.nucleo.compresion import sszl
from ie123kit.nucleo.graficos.texturas import iter_ctpk
F='C:/Windows/Fonts/'; AZ,NV=(32,98,180),(32,57,115)
# créditos finais do IE1: número da folha -> {linha: texto}
IE1={2:{0:'Produção, planejamento e roteiro',2:'Direção',4:'Design de personagens',6:'Música e direção de som'},
3:{0:'Direção de arte dos personagens',2:'Direção de arte dos mapas',4:'Direção de efeitos',6:'Desenvolvimento do programa',8:'Direção de programação'},
4:{2:'Programação principal',4:'Programação'},5:{4:'Roteiro',7:'Planejamento'},6:{7:'Arte dos personagens'},
7:{0:'Modelagem 3D e animação de personagens',10:'Técnicas especiais: storyboard, animação 3D e efeitos'},
9:{0:'Gráficos 2D dos personagens'},10:{0:'Gráficos 2D',5:'Design de mapas'},11:{4:'Modelos 3D dos mapas'},
13:{0:'Som',2:'Programação de som',4:'Operação de sintetizadores',6:'Apoio de som',8:'Design do logotipo e do manual'},
14:{0:'Apoio no design do manual',2:'Vídeo promocional',6:'Tema de abertura',9:'*Letra e música: Tohru e Hiroshi Yamasaki'},
15:{0:'*Arranjos: T-Pistonz',1:'*Tema de encerramento',6:'*Arranjos: Yuichi Takahashi',7:'Produção'},
16:{0:'Produção',3:'Estúdio de animação',5:'Produção executiva de animação',7:'Produção de animação',9:'Direção'},
17:{1:'Design de personagens',3:'Design conceitual',5:'Roteiro',7:'Storyboard',9:'Direção de episódio'},
18:{1:'Supervisão geral de animação',3:'Supervisão de animação',5:'Animação-chave'},
19:{0:'Revisão de intercalação',2:'Apoio na revisão de intercalação',5:'Intercalação',8:'Design de cores'},
20:{0:'Colorização e revisão',2:'Colaboração nas ideias de técnicas',4:'Direção de arte',6:'Cenários'},
21:{0:'Direção de fotografia',2:'Fotografia',4:'Estúdio de CGI',6:'Produção de CGI',8:'Direção de CGI'},
22:{0:'Design 3D de CGI',2:'Engenharia de CGI',4:'Coordenação da produção de CGI',6:'Edição',8:'Coordenação de produção'},
23:{0:'Elenco de vozes'},26:{0:'Direção de som',2:'Coordenação de gravação',5:'Estúdio de gravação de vozes',7:'Colaboração no manual',9:'Produção adjunta'},
27:{1:'Direção de marketing',3:'Imprensa e marketing',10:'Vendas e planejamento'},28:{4:'Agradecimentos especiais'},
29:{0:'Controle de qualidade',7:'Apoio no controle de qualidade',9:'Coordenação multimídia'},
30:{0:'Direção técnica',2:'Produção executiva',4:'Colaboração',8:'Produção e copyright'}}
# elenco: só a coluna da esquerda
VOZ={23:{1:'Endou Mamoru',2:'Gouenji Shuuya',3:'Kidou Yuuto',4:'Raimon Natsumi',5:'Kino Aki',6:'Otonashi Haruna',7:'Shourinji Ayumu',8:'Kabeyama Heigorou',9:'Kurimatsu Teppei',10:'Handa Shinichi'},
24:dict(enumerate(('Shishido Sakichi','Someoka Ryuugo','Oono Densuke','Sakuma Jirou','Genda Koujirou','Yasui Shinji','Usui Jirou','Yuukoku Hiroyuki','Torii Ryouta','Sugimori Takeshi','Karisawa Sou','Kirigakure Saiji'))),
25:dict(enumerate(('Harano Tooru','Mukata Masaru','Afuro Terumi','Kisaragi Mako','Idemae You','Kisaragi Sarina','Alunos da Raimon','Kageyama Reiji','Hibiki Seigou')))}
MENU={1:{0:'Produtor'},2:{0:'Diretor',2:'Diretor técnico'},3:{0:'Programação'},4:{0:'Diretor',2:'Planejamento',4:'Design'},5:{0:'Programação'},
6:{0:'Som',2:'Colaboração no som'},7:{0:'Design do título',1:'Design da caixa',2:'Manual',4:'Colaboração no manual',6:'Ilustração da caixa'},
8:{0:'Tema de abertura',3:'>Letra e música:',4:'>Arranjos:',5:'>Arranjo de metais:'},9:{0:'Produção do tema',3:'Realização do tema'},
10:{0:'Animação de abertura',2:'Diretor de publicidade',4:'Produtor adjunto'},11:{0:'Imprensa e publicidade',4:'Site',6:'Colaboração no site'},
12:{0:'Vendas e planejamento',5:'Equipe transmídia'},13:{0:'Controle de qualidade',7:'Colaboração no controle de qualidade'},
14:{0:'Produtor executivo'},15:{0:'Produção e direitos'}}
def linhas(m):
    ys=np.where(m.any(1))[0]; o=[]; i=p=ys[0]
    for y in list(ys[1:])+[9999]:
        if y>p+1: xs=np.where(m[i:p+1].any(0))[0]; o.append((int(i),int(p),int(xs[0]),int(xs[-1]))); i=y
        p=y
    return o
def fonte(n,t,x): return ImageFont.truetype(F+n,t) if x is None else x
def cabe(t,larg,tam,n='arialbd.ttf'):
    while True:
        f=ImageFont.truetype(F+n,tam)
        if f.getlength(t)<=larg: return f
        tam-=.5
def prepara(im,lim=40):
    a=np.array(im.convert('RGB')).astype(int)[:240,:320]; bg=a[2,2]; return a,tuple(map(int,bg)),linhas(np.abs(a-bg).max(2)>lim)
def ie1(im,n):
    a,bg,L=prepara(im,60); d=ImageDraw.Draw(im)
    for q,t in IE1.get(n,{}).items():
        y0,y1,x0,x1=L[q]; g=t[0]=='*'; t=t.lstrip('*'); assert np.abs(a[y0:y1+1,x0:x1+1]-AZ).sum(2).min()<25,(n,q,t)
        assert np.abs(a[y0:y1+1,x0:x1+1]-NV).sum(2).min()>25,(n,q,t)
        d.rectangle((x0-3,y0-2,x1+3,y1+2),fill=bg+(255,)); d.text((160,y0+(11 if g else 10)),t,font=cabe(t,312,15 if g else 13),fill=AZ+(255,),anchor='ms')
    for q,t in VOZ.get(n,{}).items():
        y0,y1,_,_=L[q]; d.rectangle((18,y0-2,161,y1+2),fill=bg+(255,)); d.text((24,y0+10),t,font=cabe(t,134,13),fill=AZ+(255,),anchor='ls')
def menu(im,n):
    a,bg,L=prepara(im); d=ImageDraw.Draw(im); cz={13:(208,)*3,15:(203,)*3}.get(n,(204,)*3)
    for q,t in MENU[n].items():
        y0,y1,x0,x1=L[q]
        if t[0]=='>':   # rótulo em latim seguido do nome em japonês: troca só o rótulo
            col=(np.abs(a[y0:y1+1]-bg).max(2)>40).any(0); f=cabe('A',99,14); es={3:'Letra y música:',4:'Arreglos:',5:'Arreglos de metales:'}[q]
            x=x0+int(f.getlength(es))-3
            while col[x:x+4].any(): x+=1
            d.rectangle((0,y0-2,x+1,y1+2),fill=bg+(255,)); d.text((x+1,y0+(12 if q!=3 else 13)),t[1:],font=f,fill=(255,255,255,255),anchor='rs'); continue
        d.rectangle((x0-3,y0-2,x1+3,y1+2),fill=bg+(255,)); d.text((160,y0+8),t,font=cabe(t,312,11),fill=cz+(255,),anchor='ms')
    if n==14:
        d.rectangle((0,170,320,239),fill=bg+(255,)); b=(255,)*3+(255,)
        for y,t,s in ((172,'Versão em português do Brasil: davimedio01',12),(189,'Baseada na tradução para o espanhol de',11),(206,'Luishidalgoa · TitoGalan',12),(224,'Javiju555 · AlbertooCh',12)): d.text((160,y),t,font=cabe(t,312,s),fill=b,anchor='ms')
def abertura(im):
    m=Image.new('RGBA',im.size,(0,0,0,255)); d=ImageDraw.Draw(m)
    for y,t,s in ((32,'Tema de abertura',12),(50,'Yokatta Na!',18),(64,'Artistas: T-Pistonz + KMC',12),(77,'Letra e música: Tōru Yamazaki e KMC',11),(91,'Arranjos: Tomoki Kikuya',11),(104,'Arranjo de metais: Yoshinari Takegami',11)):
        d.text((160,y),t,font=cabe(t,300,s),fill=(255,)*4,anchor='ms',stroke_width=1,stroke_fill=(40,56,150,255))
    return m
def troca(im,cx,base,t,tam,cor,n='arialbd.ttf',x=160):
    d=ImageDraw.Draw(im); d.rectangle(cx,fill=im.getpixel((2,cx[1]))); d.text((x,base),t,font=ImageFont.truetype(F+n,tam),fill=cor+(255,),anchor='ms')
def puro(im):
    a=np.array(im)
    for y0,y1 in ((12,50),(66,93)):      # fundo quase liso: cada linha recebe a cor das pontas
        for y in range(y0,y1):
            e,d=a[y,6:14,:3].mean(0),a[y,306:314,:3].mean(0); w=np.linspace(0,1,304)[:,None]; a[y,8:312,:3]=np.round(e*(1-w)+d*w)
    im=Image.fromarray(a); d=ImageDraw.Draw(im); b=(255,)*4
    d.text((160,42),'Junjou Seishun Love',font=cabe('Junjou Seishun Love',262,30,'georgia.ttf'),fill=b,anchor='ms')
    f=ImageFont.truetype(F+'arial.ttf',11); d.text((160,76),'Letra: Akihiro Hino    Música: Yasunori Mitsuda',font=f,fill=(225,232,240,255),anchor='ms'); d.text((160,90),'Arranjos: Yuichi Takahashi',font=f,fill=(225,232,240,255),anchor='ms'); return im
def gera(fa,jp):
    o={}
    def arc(p,f):
        for t in iter_ctpk(fa.read(p)):
            b=bytes(t.blob); im=decode(b)
            if im.size!=(512,256): continue
            r=f(im); o[p,t.nombre]=(b,r or im)
    A='/data_iz/a_data_replace/'
    for n in sorted({*IE1,*VOZ}): arc(f'inazuma1{A}staffroll_b/data/ie01_edd{n:02d}.arc',lambda im:ie1(im,n))
    arc(f'inazuma1{A}ending_cg/data/ie01_ending_t_edu00.arc',puro); arc(f'inazuma1{A}ending_cg/parts.arc',puro)
    W=(255,)*3
    arc(f'inazuma2{A}staffroll_b/data/ie02_edd15.arc',lambda im:troca(im,(60,64,260,82),76,'TSUNAGARI-YO',12,W))
    arc(f'inazuma2{A}staffroll_b/data/ie02_edd36.arc',lambda im:troca(im,(130,104,190,134),128,'FIM',24,(246,205,115),'georgia.ttf'))
    for p in (f'inazuma3{A}staffroll_b/data/ie03_eddb19.arc',f'inazuma3{A}staffroll_b/data/ie03_eddf19.arc'): arc(p,lambda im:troca(im,(100,90,220,112),106,'GOOD Kita!',18,W))
    arc(f'inazuma3_ogre{A}staffroll_b/data/ie03o_eddf19.arc',lambda im:troca(im,(60,90,260,112),106,'Kiai de Hurricane',18,W))
    R='menu/data_replace/'
    for p,f in [(f'{R}staff_credit/ie99_credit_{n:02d}.lzs',lambda im,n=n:menu(im,n)) for n in MENU]+[(R+'title_movie_bg/ie99_title_movie_bg_b01.lzs',abertura)]:
        b=bytes(sszl.unwrap(fa.read(p))); im=decode(b); r=f(im); o[p,metadata(b)[0]]=(b,r or im)
    return o
if __name__=='__main__':
    L=[(k,v[1]) for k,v in gera(Fa(ES),Fa(JP)).items()]; print(len(L))
    for k in range(0,len(L),20):
        o=Image.new('RGB',(5*324,4*244),(200,0,200))
        for i,(_,im) in enumerate(L[k:k+20]): c=im.crop((0,0,320,240)); o.paste(c,(i%5*324,i//5*244),c)
        o.save(f'work/shared/levantamento/cr{k//20}.png')

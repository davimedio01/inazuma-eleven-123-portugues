"""Extras: logotipo do álbum de jogadores e nome da artista numa foto do Museu, que a primeira varredura (só .arc de a_menu) não pegou.
python img_extras.py ver -> ex.png"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from base import *; from ctx import decode,metadata
from ie123kit.nucleo.compresion import sszl
from ie123kit.nucleo.graficos.texturas import iter_ctpk
LOGO='inazuma3_ogre/data_iz/ex_menu/binder_t.arc'; FOTO='menu/data_replace/museum_picture01/data/museum_game/ie99_museum_picture_game_06.lzs'
def logo(im):
    import logos
    a=np.asarray(im).astype(float).copy(); x0,x1,y0,y1=215,312,165,199
    r=a[y0:y1,x0:x1]; azul=(r[...,2]>r[...,0]+12)|((r[...,2]>150)&(r[...,0]>150))|((r[...,0]>190)&(r[...,1]>190)); 
    yy=np.arange(y0,y1)[:,None]; azul|=yy>=170                       # acima de y=170 ainda há a sombra do 1·2·3!!
    azul&=~(yy<168); r[azul]=0; a[164:171,298:312]=0   # resto da estrela
    k=8; t=Image.new('RGBA',(im.width*k,im.height*k)); P=lambda x,y:((160+x/4)*k,(30+y/4)*k)   # ponta do raio que ficava atrás das letras
    ImageDraw.Draw(t).polygon([P(300,545),P(362,545),P(252,640),P(170,706)],fill=(226,84,24,255)); t=np.asarray(t.resize(im.size,Image.LANCZOS)).astype(float)
    v=a[...,3]<20; v[:y0]=False; v[y1:]=False; a[v]=t[v]
    logos.lenda(a,263,183,9.2,.62); return Image.fromarray(a.clip(0,255).round().astype(np.uint8),'RGBA')
def foto(im):
    a=np.asarray(im.convert('RGB')).astype(float).copy(); x0,x1,y0,y1=196,264,205,231
    for y in range(y0,y1): f=(y-y0+1)/(y1-y0+1); a[y,x0:x1]=a[y0-1,x0:x1]*(1-f)+a[y1,x0:x1]*f
    o=Image.fromarray(a.round().astype(np.uint8)); k=4; f=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',14*k)
    m=Image.new('L',(o.width*k,o.height*k)); ImageDraw.Draw(m).text((199*k,216.8*k),'Miyahara Nami',font=f,fill=255,anchor='lm',stroke_width=0)
    s=m.filter(ImageFilter.MaxFilter(2*k+1)).filter(ImageFilter.GaussianBlur(k*.7)).resize(o.size,Image.LANCZOS); m=m.resize(o.size,Image.LANCZOS)
    o.paste((0,0,0),(0,0),s); o.paste((255,255,255),(0,0),m); o=o.convert('RGBA'); o.putalpha(im.getchannel('A')); return o
def logos_extras(fa):
    """vai junto com img_ui, que refaz outras texturas do mesmo arquivo"""
    o={}
    for t in iter_ctpk(fa.read(LOGO)):
        if 'binder_logo01' in t.nombre: o[LOGO,t.nombre]=(t.blob,logo(decode(t.blob)))
    assert len(o)==1; return o
G5={'D':('111110','110011','110011','110011','110011','110011','110011','111110'),'O':('011110','110011','110011','110011','110011','110011','110011','011110'),'C':('011110','110011','110000','110000','110000','110000','110011','011110'),
'E':('111111','110000','110000','111110','110000','110000','110000','111111'),'S':('011111','110000','110000','011110','000011','000011','000011','111110')}
G3={'R':('110','101','101','110','101','101','101'),'A':('010','101','101','111','101','101','101'),'M':('10001','11011','10101','10101','10001','10001','10001'),'E':('111','100','100','110','100','100','111'),'N':('1001','1101','1101','1011','1011','1001','1001')}
def bits(a,t,G,x,y,cor,esp=1):
    for c in t:
        for i,l in enumerate(G[c]):
            for k,v in enumerate(l):
                if v=='1': a[y+i,x+k,:3]=cor
        x+=len(G[c][0])+esp
def doces(im):
    a=np.array(im); y0,y1,x0,x1=177,189,106,160; br=a[y0:y1,x0:x1,:3].reshape(-1,3); br=br[br.min(1)>200]; cor=np.median(br,0)
    f=a[y0+12:y1+12,x0:x1].copy(); f[:,-14:]=a[y0+12:y1+12,x1-14-16:x1-16]; a[y0:y1,x0:x1]=f
    bits(a,'DOCES',G5,115,180,(cor*.55).astype(np.uint8),2); bits(a,'DOCES',G5,114,179,cor,2); return Image.fromarray(a)
def ramen(im):
    a=np.array(im); x0,x1,y0,y1=116,141,180,190
    for y in range(y0,y1):
        r=a[y,x0:x1,:3]; m=r.max(1)<70
        if m.any() and (~m).any(): r[m]=np.median(r[~m],0)
    bits(a,'RAMEN',G3,118,181,(16,8,8)); return Image.fromarray(a)
MAPA=lambda g,n: f'inazuma{g}/data_iz/a_data_replace/minimap/data/ie0{g}_minimap_{n}_mn.arc'
def barra(fa,im):
    """as seis barras do mapa de treino do IE3, no mesmo desenho"""
    a=np.array(im); f=ImageFont.truetype('C:/Windows/Fonts/verdanab.ttf',10)
    for i,t in enumerate(('Ataque','Defesa','Velocidade','Técnica','Vigor','Especial')):
        y=i*32; r=a[y+4:y+20,4:148]; r[...,:3]=np.median(a[y+5:y+19,4:14,:3].reshape(-1,3),0)
        m=Image.new('L',(144,16)); d=ImageDraw.Draw(m); d.fontmode='1'; d.text((72,7),t,font=f,fill=255,anchor='mm'); m=np.asarray(m)>0
        for dy,dx,c in ((1,1,(76,48,20)),(0,0,None)):
            for yy,xx in zip(*np.nonzero(m)):
                q=y+4+yy+dy
                if y+5<=q<y+20: a[q,4+xx+dx,:3]=c or ((239,227,190) if yy<8 else (214,190,140))
    return Image.fromarray(a)
def gera(fa,jp):
    o={}
    b=bytes(sszl.unwrap(fa.read(FOTO))); o[FOTO,metadata(b)[0]]=(b,foto(decode(b)))
    for g,n,f in ((1,'mr01i18',doces),(1,'mr02i05',ramen),(2,'mr02i05',ramen)):
        t=next(iter(iter_ctpk(fa.read(MAPA(g,n))))); o[MAPA(g,n),t.nombre]=(t.blob,f(decode(t.blob)))
    p='inazuma3/data_iz/a_menu/training_f_map_t.arc'
    for t in iter_ctpk(fa.read(p)):
        if 'map_bar00' in t.nombre: o[p,t.nombre]=(t.blob,barra(fa,decode(t.blob)))
    return o
if __name__=='__main__':
    r=list(gera(Fa(ES),Fa(JP)).values())[1:]; o=Image.new('RGB',(1400,900),(60,110,200))
    for i,(q,v) in enumerate(zip(((80,150,190,240),(60,150,200,240),(60,150,200,240),(0,0,170,200)),r)):
        c=v[1].crop(q); c=c.resize((c.width*4,c.height*4),0).convert('RGB'); o.paste(c,(i%2*600,i//2*380))
    o.save('work/shared/levantamento/z.png')

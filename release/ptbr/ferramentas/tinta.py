"""desenha texto com contorno para as imagens do jogo (5551: só alfa 0/255)"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import functools
W='C:/Windows/Fonts/'
BL,SB,AN=W+'seguibl.ttf',W+'seguisb.ttf',W+'ARIALNB.TTF'; AB=W+'arialbd.ttf'
S=8
@functools.lru_cache(None)
def fonte(f,px): return ImageFont.truetype(f,px)
@functools.lru_cache(None)
def altura(f,cap):
    """tamanho em que a maiúscula H tem cap px (já em S×)"""
    n=10
    while (lambda b:b[3]-b[1])(fonte(f,n).getbbox('H'))<cap*S: n+=1
    return n
def mascara(t,larg,cap,fontes=((BL,.78),(AN,.6)),esp=0):
    """máscara L 1× do texto (altura útil: ascendente cap+3, descendente 4), apertada só na horizontal até larg"""
    for f,mn in fontes:
        F=fonte(f,altura(f,cap)); b=F.getbbox(t); w=b[2]-b[0]+esp*S*(len(t)-1)
        if w/S*mn<=larg: break
    H=F.getbbox('H'); im=Image.new('L',(w+2*S,(cap+3+cap//3+3)*S)); d=ImageDraw.Draw(im); y=(cap//3+1)*S-H[1]
    if esp:
        x=S-b[0]
        for c in t: d.text((x,y),c,font=F,fill=255); x+=F.getlength(c)+esp*S
    else: d.text((S-b[0],y),t,font=F,fill=255)
    fin=min(w/S,larg); im=im.crop((S,0,S+w,im.height)).resize((max(1,round(fin)),im.height//S),Image.BOX)
    return im   # linha de base em cap//3+1+cap
def carimba(im,m,x,y,cor,cont,esp=1,corte=70,forca=1.25):
    """cola a máscara m em (x,y) com contorno de esp px; cor = RGB ou função(ylocal)->RGB"""
    w,h=m.size; M=Image.new('L',(w+2*esp+2,h+2*esp+2)); M.paste(m.point(lambda v:min(255,int(v*forca))),(esp+1,esp+1)); D=M
    for _ in range(esp): D=D.filter(ImageFilter.MaxFilter(3))
    D=D.point(lambda v:255 if v>=corte else 0)
    if cont is None: D=M.point(lambda v:255 if v>=110 else 0)
    pm,pd=M.load(),D.load(); p=im.load()
    for yy in range(M.height):
        c=cor(yy-esp-1) if callable(cor) else cor
        for xx in range(M.width):
            X,Y=x+xx-esp-1,y+yy-esp-1
            if pd[xx,yy] and 0<=X<im.width and 0<=Y<im.height:
                a=round(pm[xx,yy]/127.5)/2 if cont else 1; o=cont or c
                p[X,Y]=tuple(round(o[i]+(c[i]-o[i])*a) for i in range(3))+(255,)

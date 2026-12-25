"""folhas com as imagens do menu da coletânea (menu/*.arc, passing.arc): japonês | espanhol, em tamanho real"""
import sys
from base import *; from ctx import decode
from ie123kit.nucleo.graficos.texturas import iter_ctpk
from PIL import Image,ImageDraw
AR=('menu/title.arc','menu/content.arc','menu/result.arc','menu/sd.arc','menu/extra.arc','menu/common.arc','passing.arc')
def img(b):
    r=decode(b); r=r if isinstance(r,Image.Image) else r[0] if isinstance(r,tuple) else Image.fromarray(r); return r.convert('RGBA')
if __name__=='__main__':
    E,J=Fa(ES),Fa(JP); L=[]
    for p in AR:
        j={t.nombre:t.blob for t in iter_ctpk(J.read(p))}
        for t in iter_ctpk(E.read(p)):
            if j.get(t.nombre)!=t.blob: L.append((p,t.nombre,img(j[t.nombre]) if t.nombre in j else Image.new('RGBA',(8,8)),img(t.blob)))
            else: print('igual',p,t.nombre)
    x=y=h=0; o=Image.new('RGB',(1640,6000),(70,70,100)); d=ImageDraw.Draw(o)
    for p,n,a,b in L:
        W=a.width+b.width+4
        if x+W>1640: x=0; y+=h; h=0
        d.text((x,y),f'{p[5:]} {n} {b.size}',fill='yellow'); o.paste(a,(x,y+12),a); o.paste(b,(x+a.width+4,y+12),b); x+=W+6; h=max(h,b.height+16)
    print(y+h,len(L)); H=y+h
    for k in range(0,H,1500): o.crop((0,k,1640,min(H,k+1500))).save(f'work/shared/levantamento/la{k//1500}.png')

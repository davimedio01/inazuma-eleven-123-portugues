"""aviso "Pegue a caneta stylus!" (texturas 19 e 466): fundo limpo a partir das versões JP/ES e letreiro inclinado"""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
def letras(A,cx):
    """letras brancas com contorno laranja e sombra, dentro da caixa"""
    a=A[...,:3].astype(int); l=(a[...,0]>190)&(a[...,1]>50)&(a[...,1]<150)&(a[...,2]<90); m=np.zeros(l.shape,bool); x0,y0,x1,y1=cx; m[y0:y1,x0:x1]=l[y0:y1,x0:x1]
    k=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((11,11),np.uint8)); return cv2.dilate(k,np.ones((5,5),np.uint8))>0
def desenha(jp,es,t='Pegue a caneta stylus!',cx=(30,160,305,222)):
    """jp, es: matrizes RGBA; devolve RGBA"""
    bg=jp.copy(); mj=letras(jp,(5,162,300,232)); 
    for e in es:
        me=letras(e,(35,150,300,224)); u=mj&~me; bg[u]=e[u]; mj&=me
    if mj.any(): bg[...,:3]=cv2.inpaint(bg[...,:3].copy(),mj.astype(np.uint8),5,cv2.INPAINT_TELEA)
    E=4; f=ImageFont.truetype('C:/Windows/Fonts/trebucbi.ttf',27*E); b=f.getbbox(t); w=b[2]-b[0]; T=Image.new('L',(w+60*E,60*E)); ImageDraw.Draw(T).text((30*E-b[0],14*E),t,font=f,fill=255)
    lar=258*E
    if w>lar: T=T.resize((round(T.width*lar/w),T.height),3)
    T=T.rotate(6.5,3,expand=True); n=np.asarray(T)>127
    d=lambda r:cv2.dilate(n.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r*E+1,)*2)).astype(float)
    red=lambda z:np.asarray(Image.fromarray((z*255).astype(np.uint8)).resize((T.width//E,T.height//E),Image.BOX)).astype(float)/255
    cor=red(n.astype(float)); con=red(d(3)); H,W=cor.shape; ox=(cx[0]+cx[2])//2-W//2; oy=(cx[1]+cx[3])//2-H//2; o=bg.astype(float)
    def poe(m,c,dx=0,dy=0):
        ys,xs=np.nonzero(m>0); Y=ys+oy+dy; X=xs+ox+dx; g=(Y>=0)&(Y<o.shape[0])&(X>=0)&(X<320); ys,xs,Y,X=ys[g],xs[g],Y[g],X[g]; a=m[ys,xs][:,None]; o[Y,X,:3]=o[Y,X,:3]*(1-a)+np.array(c)*a
    poe(con*.8,(20,30,70),2,2); poe(con,(232,82,8)); poe(cor,(255,255,255)); return np.clip(o,0,255).round().astype(np.uint8)
if __name__=='__main__':
    import img_ui as U
    D,X,J,M=U.rotulos(); a={i:(U.arr(X[i],4).astype(np.uint8),U.arr(X[i],3).astype(np.uint8)) for i in (19,466)}; r=[Image.fromarray(desenha(a[i][0],[a[19][1],a[466][1]]),'RGBA').crop((0,0,320,240)) for i in a]
    o=Image.new('RGB',(1290,480)); [o.paste(k.resize((640,480),0),(z*650,0)) for z,k in enumerate(r)]; o.save(U.L0+'am.png')

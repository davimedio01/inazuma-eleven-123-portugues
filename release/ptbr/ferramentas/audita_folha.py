"""folhas de contato das imagens listadas por audita_ver.py -> fo*.png (telas) e fc*.png (créditos e escudos)"""
import pickle; from PIL import Image,ImageDraw
L='work/shared/levantamento/'; u=[q for q in pickle.load(open(L+'aud_ver.pkl','rb'))]
def folhas(sel,pre,W=1900,H=1500):
    im=None; k=0; x=y=lin=0; out=[]
    for i,(p,n,c,_) in sel:
        a=Image.frombytes('RGBA',*c); z=min(1,460/a.width,300/a.height); z=2 if a.width<150 and a.height<60 else z; a=a.resize((max(1,round(a.width*z)),max(1,round(a.height*z))),3); w=max(a.width,60)+8
        if x+w>W: x=0; y+=lin; lin=0
        if im is None or y+a.height+20>H:
            if im: im.save(f'{L}{pre}{k}.png'); k+=1
            im=Image.new('RGB',(W,H),(90,110,140)); x=y=lin=0; d=ImageDraw.Draw(im)
        d.text((x+2,y),str(i),fill=(255,255,0)); im.paste(a,(x+2,y+12),a); x+=w; lin=max(lin,a.height+18)
    if im: im.save(f'{L}{pre}{k}.png'); k+=1
    return k
E_=list(enumerate(u)); pula=('emblem','staffroll')
print(folhas([q for q in E_ if not any(s in q[1][0] for s in pula)],'fo'),folhas([q for q in E_ if any(s in q[1][0] for s in pula)],'fc'))

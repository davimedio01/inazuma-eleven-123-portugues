"""texver.py filtro inicio n colunas [escala]: folha com texturas únicas ES (ou jp) -> t.png"""
import pickle,sys,re,os
from base import *; from PIL import Image,ImageDraw
from ie123kit.nucleo.graficos.texturas import iter_ctpk
from ctx import decode
L0='work/shared/levantamento/'
def unicas(filtro):
    v=set(); r=[]
    for p,n,m in pickle.load(open(L0+'tex.pkl','rb')):
        if n and re.search(filtro,p+'/'+n) and m[0] not in v: v.add(m[0]); r.append((p,n,m))
    return r
def folha(l,cols,esc,arq=ES,fundo=(90,110,140)):
    fa=Fa(arq); T=[]
    for p,n,m in l:
        im=next((decode(t.blob) for t in iter_ctpk(fa.read(p)) if t.nombre==n),None)
        if im is None: continue
        b=Image.new('RGB',im.size,fundo); b.paste(im,(0,0),im); T.append((b.resize((int(b.width*esc),int(b.height*esc))),p.split('/')[-1][:-4]+':'+n))
    x=y=h=0; pos=[]; W=max(t.width for t,_ in T)*cols+4*cols
    for t,s in T:
        if x+t.width>W: x=0; y+=h+14; h=0
        pos.append((x,y)); x+=t.width+4; h=max(h,t.height)
    o=Image.new('RGB',(W,y+h+14)); d=ImageDraw.Draw(o)
    for (t,s),(x,y) in zip(T,pos): o.paste(t,(x,y+11)); d.text((x,y),s[:max(6,t.width//6)],fill=(255,255,0))
    o.save(L0+os.environ.get('TP','t')+'.png'); print(o.size,len(T))
if __name__=='__main__':
    f,i,n,c=sys.argv[1],*map(int,sys.argv[2:5]); u=unicas(f); print(len(u)); folha(u[i:i+n],c,float(sys.argv[5]) if len(sys.argv)>5 else 1,JP if 'jp' in sys.argv else ES)

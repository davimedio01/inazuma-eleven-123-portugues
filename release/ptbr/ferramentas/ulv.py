"""texturas inteiras com as linhas ainda sem tradução numeradas -> uv<k>.png, ulv.json {id: [textura, linha]}
caixa azul = região da tela (UV)"""
import json,pickle,re,sys
from PIL import Image,ImageDraw,ImageFont
from ulf import carrega,certo,PUL
from uil import nor
L0='work/shared/levantamento/'
def resolvido():
    """{(textura, linha): texto espanhol canônico} por OCR exato ou semelhança"""
    D,U,R,X=carrega(); KK=json.load(open(L0+'ulk.json',encoding='utf8')); Z={}; T=D['T']
    for s,v in U.items():
        if certo(s,R):
            for i,g in v: Z[i,tuple(g)]=R[s][0]
    fe={(i,q) for (i,g) in Z for q in g}
    for i,ls in T.items():
        for q,l in enumerate(ls):
            k=KK.get(str(l[1]))
            if (i,q) not in fe and k and k[1]>=.84 and not PUL.search(X[i][1]): Z[i,(q,)]=k[0]
    return D,X,Z
if __name__=='__main__':
    D,X,Z=resolvido(); T=D['T']; fe={(i,q) for (i,g) in Z for q in g}; J={}; f=ImageFont.truetype('arial.ttf',12); W,H=1560,1500; n=0
    im=None
    def nova():
        global im,dr,x,y,lh
        im=Image.new('RGB',(W,H),(75,85,110)); dr=ImageDraw.Draw(im); x=y=lh=0
    nova(); vis=set(); c=0; A=[]
    for i,ls in T.items():
        if PUL.search(X[i][1]) or X[i][2][0]*X[i][2][1]>262145: continue
        q=[k for k,l in enumerate(ls) if (i,k) not in fe and l[0][2]-l[0][0]>=6 and l[0][3]-l[0][1]>=5]
        if q: A.append((X[i][1],i,q))
    A.sort()
    for nome,i,q in A:
        ls=T[i]; h=tuple(l[1] for l in ls)
        if h in vis: continue
        vis.add(h); t=X[i]; a=Image.frombytes('RGBA',t[2][:2],t[3]); m=[ls[k][0] for k in q]; b=(max(0,min(u[0] for u in m)-4),max(0,min(u[1] for u in m)-4),min(a.width,max(u[2] for u in m)+4),min(a.height,max(u[3] for u in m)+4))
        a=a.crop(b); z=2 if a.width*2<=W-10 else (W-10)/a.width
        if z==2 and a.height>150 and a.width>200: z=1.5
        g=Image.new('RGB',(int(a.width*z)+26,int(a.height*z)+18),(75,85,110)); r=a.resize((max(1,int(a.width*z)),max(1,int(a.height*z))),Image.LANCZOS); g.paste(r,(2,16),r); d2=ImageDraw.Draw(g); d2.text((2,1),nome[:-4],(170,220,255),f)
        for k in q:
            u=ls[k][0]; e=lambda x_,y_:((x_-b[0])*z+2,(y_-b[1])*z+16); J[c]=(i,k); p0,p1=e(u[0],u[1]),e(u[2],u[3]); d2.rectangle((p0[0]-1,p0[1]-1,p1[0],p1[1]),outline=(255,0,255)); s=str(c); w=d2.textlength(s,f); lx=p1[0]+1 if p1[0]+w+2<g.width else max(0,p0[0]-w-2) if p0[0]-w>=0 else p1[0]-w; d2.rectangle((lx,p0[1],lx+w,p0[1]+11),fill=(0,0,0)); d2.text((lx,p0[1]-1),s,(255,255,0),f); c+=1
        if x+g.width>W: x=0; y+=lh; lh=0
        if y+g.height>H: im.save(L0+f'uv{n:02d}.png'); n+=1; nova()
        im.paste(g,(x,y)); x+=g.width+8; lh=max(lh,g.height+4)
    im.save(L0+f'uv{n:02d}.png'); json.dump(J,open(L0+'ulv.json','w')); print(len(A),'texturas',len(vis),'únicas',c,'linhas',n+1,'folhas')

"""folhas dos parágrafos sem tradução certa -> ulf.json {id: [(textura, grupo)...]}, uf<k>.png
ulm.txt: 'id texto em português' (| quebra) ; 'id =' mantém como está"""
import pickle,json,re,sys,collections
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from uil import nor
L0='work/shared/levantamento/'
def carrega():
    D=pickle.load(open(L0+'uln.pkl','rb')); U=json.load(open(L0+'ulg.json',encoding='utf8')); R=json.load(open(L0+'ulr.json',encoding='utf8')); X=pickle.load(open(L0+'ui.pkl','rb')); return D,U,R,X
PUL=re.compile(r'_tt\d|collection|_edd|staff|_ending|minimap|font_(hira|kana)')
def certo(s,R): return s in R and (R[s][1]==1 or R[s][1]>=.93 and len(s)>7)
if __name__=='__main__':
    D,U,R,X=carrega(); T,P=D['T'],D['P']; F={}; KK=json.load(open(L0+'ulk.json',encoding='utf8')); pula=0
    for s,v in U.items():
        if certo(s,R): continue
        for i,g in v:
            if PUL.search(X[i][1]): continue
            k=tuple(T[i][q][1] for q in g)
            if all(KK.get(str(n),(0,0))[1]>=.84 for n in k): pula+=1; continue
            if all((T[i][q][0][2]-T[i][q][0][0])<9 or (T[i][q][0][3]-T[i][q][0][1])<6 for q in g) and not nor(s): continue
            F.setdefault(k,[s,[]])[1].append((i,g))
    K=sorted(F,key=lambda k:(X[F[k][1][0][0]][1],F[k][1][0][0],k)); J={}
    f=ImageFont.truetype('arial.ttf',13); im=None; n=0; y=x=0; lh=0; W,H=1560,1500
    def nova():
        global im,dr,x,y,lh
        im=Image.new('RGB',(W,H),(75,85,110)); dr=ImageDraw.Draw(im); x=y=0; lh=0
    nova(); ant=None
    for q,k in enumerate(K):
        i,g=F[k][1][0]; t=X[i]; J[q]=dict(es=F[k][0],usos=F[k][1],lin=k,tex=t[1])
        a=Image.frombytes('RGBA',t[2][:2],t[3]); c=[T[i][z][0] for z in g]; b=(max(0,min(u[0] for u in c)-3),max(0,min(u[1] for u in c)-2),max(u[2] for u in c)+3,max(u[3] for u in c)+2)
        a=a.crop(b); z=2 if a.width<=380 and a.height<=60 else 1 if a.width>760 else 1.5
        if a.width*z>W-50: z=(W-50)/a.width
        a=a.resize((max(1,int(a.width*z)),max(1,int(a.height*z))),Image.LANCZOS); nome=t[1][:-4] if t[1]!=ant else ''; ant=t[1]; tw=int(dr.textlength(nome,f)) if nome else 0
        w=max(a.width+40,tw+44); h=a.height+(15 if nome else 0)+4
        if x+w>W: x=0; y+=lh; lh=0
        if y+h>H: im.save(L0+f'uf{n}.png'); n+=1; nova()
        if nome: dr.text((x+34,y),nome,(170,220,255),f)
        yy=y+(15 if nome else 0); dr.text((x+1,yy),str(q),(255,240,90),f); im.paste(a,(x+36,yy),a); x+=w; lh=max(lh,h)
    im.save(L0+f'uf{n}.png'); json.dump(J,open(L0+'ulf.json','w',encoding='utf8'),ensure_ascii=False); print(pula,'por semelhança;',len(K),'grupos',n+1,'folhas')

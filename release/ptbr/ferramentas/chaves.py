"""chaves dos torneios: escolas do IE1 (ie01_tn03-12) e semifinais do mundial (ie03o_tn50-54) com os nomes japoneses"""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from img_lanc import AB,SG,mistura,borda,escreve,limpa
R=[(19,'Teikoku Gakuen'),(49,'Kofun'),(69,'Ryuuguu'),(89.5,'Biyuutei'),(110,'Hokutosei'),(130,'Takarajima'),(150,'Ooedo'),(170,'Inshou'),(190,'Okaruto'),(210,'Bousou'),(230,'Shuuyou Meito'),(250,'Raimon'),(270,'Nosei'),(300,'Mikage Sennou')]
N=[(9.5,'Senbayama'),(29.5,'Metoro'),(48.5,'Raimon'),(69.5,'Sengoku Igajima'),(89.5,'Mirai Kougyou'),(109.5,'Zeroshiki'),(129.5,'Kidokawa Seishuu'),(149.5,'Alps'),(169.5,'Zeus'),(189.5,'Teikoku Gakuen'),(209.5,'Nousankou'),(229.5,'Koufuku'),(249,'Takamagahara'),(269.5,'Dainosou'),(289.5,'Karibian'),(309.5,'Daikyojin')]
def ie1(i,ES,im):
    """im = figura com o título já em português; ES = original para ler as cores"""
    im=im.astype(float); A=ES.astype(int); reg=i in(24,25,26,27,32,33); T=R if reg else N; y0=155; y1=240
    # fundo: gradiente vertical, medido nos vãos entre as colunas de letras
    q=A[y0:y1,:320,:3]; g=[round((u[0]+v[0])/2)+k for u,v in zip(T,T[1:]) for k in (0,-1)]; fl=np.median(q[:,g],1); fl[0]=fl[1]
    fl=np.stack([np.convolve(np.pad(fl[:,c],2,'edge'),np.ones(5)/5,'valid') for c in range(3)],1)
    im[y0:y1,:320,:3]=fl[:,None]; W=[]
    for x_,t in T:
        if i==28 and t=='Zeus': t='Sabanna'
        c=q[:60,max(0,int(x_)-7):int(x_)+8].reshape(-1,3); e=c.max(1); sat=c.max(1)-c.min(1)
        am=c[(c[:,0]>200)&(c[:,1]>180)&(c[:,2]<110)]; vd=c[(c[:,1]>200)&(c[:,0]<90)&(c[:,2]<90)]; br=c[c.min(1)>240]
        cor=(255,255,0) if len(am)>15 else (24,240,24) if len(vd)>15 else (255,255,255) if len(br)>15 else (168,168,168)
        cont=(200,70,0) if cor==(255,255,0) and reg else (0,88,110) if reg else (24,56,190); W.append((cor==(168,168,168),t,cor,cont,x_))
    for _,t,cor,cont,x_ in W:
        T_=np.zeros((16,y1-y0+2,4)); escreve(T_,t,AB,11 if len(t)<14 else 10,0,12,82,cor,cont=cont,al='e',x0=2); r=np.rot90(T_,-1); a=r[...,3:]/255; X=round(x_-8)
        xa,xb=max(0,X),min(320,X+16); r=r[:y1-y0,xa-X:xb-X]; a=a[:y1-y0,xa-X:xb-X]; v=im[y0:y0+len(r),xa:xb]; v[...,:3]=r[...,:3]*a+v[...,:3]*(1-a)
    return im
CX=[(33,30,120,48,'Japão'),(33,53,120,68,'Inazuma Japan'),(201,30,289,48,'Cotarl'),(201,53,292,69,'Little Gigant'),(33,173,120,191,'Brasil'),(33,196,120,211,'The Kingdom'),(201,173,289,191,'Itália'),(201,196,292,212,'Orpheus')]
def ie3(i,ES,im,JP):
    im=ES.astype(float).copy(); A=ES
    for x0,y0,x1,y1,t in CX:
        q=A[y0:y1,x0:x1,:3].astype(int); l=q.max(2); th=np.percentile(l,97); cor=np.median(q[l>=th],0); cor=cor if np.ptp(cor)>40 else (255,)*3 if cor.max()>200 else cor
        for y in range(y0,y1): im[y,x0:x1,:3]=np.median(np.concatenate([JP[y,x0:x0+6,:3],JP[y,x1-6:x1,:3]]),0)
        escreve(im,t,AB,11,(x0+x1)/2,y1-5,x1-x0-4,cor,cont=(16,32,90))
    b=(136,86,184,113); g=ES[80:120,137:183,:3].copy(); m=np.zeros(g.shape[:2],np.uint8); m[7:33]=1; im[80:120,137:183,:3]=cv2.inpaint(g,m,5,cv2.INPAINT_TELEA); escreve(im,'Campeão',AB,12,160,104,46,(255,250,225),cont=(208,16,24)); return im
IE1=range(24,34); IE3=(1480,1481,1482)

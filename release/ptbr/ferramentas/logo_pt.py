"""tela inicial da tradução (movie/logo_l5.moflex) em português -> video/pl/pt_movie-logo_l5.npy. Parte do vídeo da v3.2."""
import subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from base import *
V='work/shared/levantamento/video/pl/'; F='C:/Windows/Fonts/'; VERSAO='Versão 0.2.0 (base: v3.2 em espanhol)'
BR,AM,CZ,LA=(255,255,255),(255,215,50),(150,165,195),(240,125,35)
def bahn(t,p='Bold'): f=ImageFont.truetype(F+'bahnschrift.ttf',t); f.set_variation_by_name(p); return f
sg=lambda t:ImageFont.truetype(F+'segoeui.ttf',t)
def fundo(im):   # painel azul sem texto: a cor de cada linha vem de uma faixa lisa
    a=im.astype(float); r=a.copy(); c=np.median(a[:,12:20],1); d=np.median(a[:,198:204],1); w=np.linspace(0,1,192)[None,:,None]
    k=np.ones(9)/9; s=lambda m:np.stack([np.convolve(np.pad(m[:,i],4,'edge'),k,'valid') for i in range(3)],1)
    r[:,12:204]=s(c)[:,None]*(1-w)+s(d)[:,None]*w; return r
def cena(im,n):
    b=fundo(im); m=Image.fromarray(np.round(b).clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(m)
    def t(x,y,s,f,c): d.text((x+1,y+1),s,font=f,fill=(0,5,25),anchor='ls'); d.text((x,y),s,font=f,fill=c,anchor='ls')
    def selo(s): f=bahn(9); w=f.getlength(s); d.rounded_rectangle((22,16,32+w,35),4,fill=(255,122,20)); d.text((27,29),s,font=f,fill=BR,anchor='ls')
    if n==0:
        selo('TRADUÇÃO DE FÃS'); t(22,60,'Tradução',bahn(27),BR); t(22,88,'não oficial',bahn(27),BR); t(22,113,'em português do Brasil',bahn(17),AM)
        for i,s in enumerate(('Projeto feito por fãs, sem fins','lucrativos. Inazuma Eleven e seus','personagens pertencem à LEVEL-5.','Se você gosta, apoie o jogo original.')): t(22,145+14*i,s,sg(10.5),CZ)
        t(22,224,VERSAO,sg(9.5),LA)
    else:
        selo('INAZUMA ELEVEN 1·2·3'); t(22,61,'Créditos',bahn(27),BR)
        t(22,83,'TRADUÇÃO PARA O ESPANHOL (BASE)',bahn(9),AM); d.line((22,89,172,89),fill=(90,100,125))
        for i,s in enumerate(('luishidalgoa','TitoGalan','Javiju555','AlbertooCh')): t(22,105+16*i,s,sg(12),BR)
        t(22,175,'VERSÃO EM PORTUGUÊS',bahn(9),AM); d.line((22,181,172,181),fill=(90,100,125)); t(22,198,'Feita a partir da v3.2 espanhola',sg(11),BR)
        t(22,224,'Obrigado por jogar!',sg(9.5),LA)
    return np.array(m)
def main():
    e=Fa(ES); open(V+'es_movie-logo_l5.moflex','wb').write(e.read('movie/logo_l5.moflex'))
    r=subprocess.run(['ffmpeg','-v','error','-i',V+'es_movie-logo_l5.moflex','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    a=np.rot90(np.frombuffer(r,np.uint8).reshape(-1,400,240,3),1,(1,2)); n=a.copy()
    for k,(i,f,ref) in enumerate(((131,279,200),(281,430,350))):
        es=a[ref]; pt=cena(es,k); m=(np.abs(pt.astype(int)-es).max(2)>10); m[:,:12]=False; m[:,206:]=False
        M=np.array(Image.fromarray(m).resize((400,240)))
        p=np.pad(m,1); M=np.any([p[1+y:241+y,1+x:401+x] for y in(-1,0,1) for x in(-1,0,1)],0); M[:,:12]=False; M[:,206:]=False
        for q in range(i,f):   # o escurecimento é uma reta por cor, medida no quadro inteiro
            for c in range(3): z,b=np.polyfit(es[...,c].ravel().astype(float),a[q][...,c].ravel().astype(float),1); n[q][...,c][M]=np.clip(np.round(pt[...,c][M]*z+b),0,255)
    np.save(V+'pt_movie-logo_l5.npy',n); Image.fromarray(np.vstack([np.hstack([n[200],n[350]]),np.hstack([n[138],a[138]])])).resize((1600,960)).save(sys.argv[1])
if __name__=='__main__': main()

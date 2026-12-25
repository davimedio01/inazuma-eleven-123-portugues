"""limpa(es,pt): apaga pontos soltos do texto antigo que ficaram em volta do novo.
Um resto é um grupo pequeno de pontos iguais, não mexidos, que no original encostava em pontos da mesma cor já apagados e agora está cercado só pelo fundo."""
import numpy as np
M=np.array([1,256,65536,16777216],np.uint32)
def cor(v): return np.array([(v>>(8*z))&255 for z in range(4)],int)
def limpa(e,p,mx=16):
    h,w=p.shape[:2]; ei=e.astype(np.uint32)@M; pi=p.astype(np.uint32)@M; C=ei!=pi; p=p.copy(); R=[]
    if not C.any(): return p,R
    P=np.pad(C,1); V=np.zeros_like(C)
    for a in(0,1,2):
        for c in(0,1,2): V|=P[a:a+h,c:c+w]
    vis=np.zeros_like(C)
    for y,x in zip(*np.nonzero(V&~C&(p[...,3]>60))):
        if vis[y,x]: continue
        q=[(y,x)]; vis[y,x]=1; k=0; ok=True; velho=False; viz={}
        while k<len(q) and ok:
            a,c=q[k]; k+=1; ok=len(q)<=mx
            for s in range(max(a-1,0),min(a+2,h)):
                for t in range(max(c-1,0),min(c+2,w)):
                    v=pi[s,t]
                    if v==pi[y,x]:
                        if C[s,t]: ok=False
                        elif not vis[s,t]: vis[s,t]=1; q.append((s,t))
                    else:
                        viz[int(v)]=viz.get(int(v),0)+1
                        if C[s,t] and ei[s,t]==pi[y,x]: velho=True
        if not(ok and velho and viz): continue
        cs=[cor(v) for v in viz]; f=max(viz,key=viz.get)
        if max(np.abs(a-b).max() for a in cs for b in cs)>20: continue
        if np.abs(cor(f)-cor(int(pi[y,x]))).max()<20: continue
        # só fora da faixa de linhas ocupada pelo texto novo ali perto (dentro dela pode ser um pedaço de letra que caiu no mesmo lugar)
        y0,y1,x0,x1=min(a for a,_ in q),max(a for a,_ in q),min(c for _,c in q),max(c for _,c in q)
        if cor(f)[3]<200:   # fundo transparente: só tracinhos deitados, com a linha de cima e a de baixo vazias
            z=[l for l in(y0-1,y1+1) if 0<=l<h]
            if y1-y0>1 or len(z)<1 or (p[z][:,max(x0-14,0):x1+15,3]>60).any(): continue
            for a,c in q: p[a,c]=cor(f)
            R.append((x0,y0,x1+1,y1+1)); continue
        A,B,E,F=max(y0-10,0),min(y1+11,h),max(x0-30,0),min(x1+31,w)
        L=np.nonzero((C[A:B,E:F]&(np.abs(p[A:B,E:F].astype(int)-cor(f)).max(2)>20)).any(1))[0]+A
        if len(L):
            # blocos de linhas seguidas; o grupo não pode tocar nem ficar dentro de nenhum
            if any(l>=y0-1 and l<=y1+1 for l in L): continue
            if (L<y0).any() and (L>y1).any() and L[L>y1].min()-L[L<y0].max()<9: continue
        for a,c in q: p[a,c]=cor(f)
        R.append((min(c for _,c in q),min(a for a,_ in q),max(c for _,c in q)+1,max(a for a,_ in q)+1))
    return p,R
if __name__=='__main__':
    import pickle
    from ulv import resolvido
    from PIL import Image,ImageDraw
    D,X,Z=resolvido(); I=pickle.load(open('work/shared/levantamento/ui_I.pkl','rb')); T=[]
    for i,b in I.items():
        w,h=X[i][2][:2]; e=np.frombuffer(X[i][3],np.uint8).reshape(h,w,4); p=np.frombuffer(b,np.uint8).reshape(h,w,4); n,R=limpa(e,p)
        if R: T.append((i,e,p,n,R))
    print(len(T),sum(len(t[4]) for t in T)); o=Image.new('RGB',(1900,1500),(76,86,110)); d=ImageDraw.Draw(o); x=y=0; mh=0; k=0
    for i,e,p,n,R in T:
        # recorte em volta do 1º grupo de restos
        x0=max(min(r[0] for r in R[:6])-30,0); y0=max(R[0][1]-20,0); x1=min(x0+150,p.shape[1]); y1=min(y0+36,p.shape[0])
        im=[Image.fromarray(np.ascontiguousarray(a[y0:y1,x0:x1])).resize(((x1-x0)*2,(y1-y0)*2),0) for a in(p,n)]
        W=im[0].width
        if x+W>1900: x=0; y+=162
        if y+160>1500: o.save(f'work/shared/levantamento/rs{k}.png'); k+=1; o=Image.new('RGB',(1900,1500),(76,86,110)); d=ImageDraw.Draw(o); x=y=0
        for z,m in enumerate(im): o.paste(m,(x,y+11+z*74),m)
        d.text((x,y),f'{i} {len(R)}',fill=(255,255,0)); x+=W+6
    o.save(f'work/shared/levantamento/rs{k}.png'); print(k+1,'folhas')

"""imagens com nome de time em português: gera(fa,jp) -> {(arquivo, textura): (blob CTPK, imagem)}"""
import collections
from texver import *; from ctx import encode; from tinta import *; from imt import times
RX=re.compile(r'^(ie\w+?|data)_(3ddemo_school|formation_emblem|formation_school|game_school|pk_school_name|score_school|vs_school_name)_(ghost|[a-z]*)(\d+)([lr]?)(p?)(\d?)\.tga$')
EXTRA={('ie01',15):'Inabikari',('ie02',15):'Naniwa',('ie03o',1):'Raimon',('ie03o',15):'Inazuma Japan',('ie03o',23):'Treino subterrâneo',('ie02',525):'Deuses e universo',('ie03o',525):'Deuses e universo',('ie03o',528):'The Card',('ie02',42):'Osaka Gals'}
EXTRA.update({(g,i):t for g in('ie01','ie02','ie03o') for i,t in ((201,'1P' if g=='ie01' else 'Time A'),(202,'2P' if g=='ie01' else 'Time B'))})
EXTRA[('ie03o',29)]='Ogre'
CURT={'Treino subterrâneo':'Subterrâneo','Deuses e universo':'Deuses/univ.','Seleção nacional A':'Sel. nac. A','Seleção nacional B':'Sel. nac. B','Astros da América do Sul':'Astros sul-am.','Rep. da América do Sul':'Rep. sul-am.','Astros das Américas':'Astros Amér.','Reis da frente e verso':'Frente e verso','Reis da frente e verso A':'Fr. e verso A','Reis da frente e verso B':'Fr. e verso B',
 'Garotas animadas A':'Garotas A','Garotas animadas B':'Garotas B','Kageyama All Stars':'Kageyama AS','Candidatos do Japão A':'Cand. Japão A','Candidatos do Japão B':'Cand. Japão B','Time Leste do Japão':'Leste Japão','Time Oeste do Japão':'Oeste Japão','Juvenil do Japão A':'Juv. Japão A','Juvenil do Japão B':'Juv. Japão B','Shin Seleção do mundo':'Shin Sel. mundo','Doze Reis Celestiais':'Doze Reis','Shin Teikoku Gakuen':'Shin Teikoku','Veteranos Inazuma':'Veteranos','Veteranos Raimon':'Veteranos','New Mikage Sennou':'New Mikage','New Shuuyou Meito':'New Shuuyou','New Sengoku Iga':'New Sengoku','New Shin Teikoku':'New Shin Tei.','Esquadrão fantasia':'Esq. fantasia','Astros do Grupo A':'Astros Gr. A','Astros do Grupo B':'Astros Gr. B','Time intercâmbio':'Intercâmbio','Apóstolos do céu':'Apóst. do céu','Exército Makai Z':'Makai Z','Sengoku Igajima':'Sengoku Iga','Seleção do mundo':'Sel. do mundo','Rep. da Europa':'Rep. Europa','Astros da Europa':'Astros Europa','Knights of Queen':'Knights of Q.','Robôs guardas':'Robôs'}
esc=(32,49,65)
def _cor(q): return q[:3] if q[3]>99 else None
def gera(fa,jp):
    L=[(p,n,m) for p,n,m in pickle.load(open(L0+'tex.pkl','rb')) if n and RX.match(n)]
    N={g:times(g) for g in('ie01','ie02','ie03','ie03o')}; N['data']=N['ie01']
    mem={}
    def im(f,p,n,k):
        if (k,p,n) not in mem:
            b=next(t.blob for t in iter_ctpk(f.read(p)) if t.nombre==n); mem[k,p,n]=(b,decode(b).convert('RGBA'))
        return mem[k,p,n]
    # fundos sem texto: cor mais comum de cada ponto, fora letras e contorno
    grupos=collections.defaultdict(list)
    def classe(g,k,lado,I):
        x,y={'3ddemo_school':(90,58),'formation_emblem':(170 if g=='ie03o' else 240,16),'score_school':(150,8)}[k]
        q=I.getpixel((x,y)); return g,k,lado,q[0]>q[2]
    for p,n,m in L:
        g,k,pre,num,lado,lp,_=RX.match(n).groups()
        if pre=='ghost' or k not in('3ddemo_school','formation_emblem') and not(k=='score_school' and g=='ie01') or p not in jp.index: continue
        for f,q in((jp,'j'),(fa,'e')):
            try: I=im(f,p,n,q)[1]
            except StopIteration: continue
            grupos[classe(g,k,lado,I)].append(I)
    base={}
    for c,Is in grupos.items():
        g,k,lado,_=c; W,H=Is[0].size; P=[i.load() for i in Is]; o=Image.new('RGBA',(W,H)); op=o.load()
        ruim={esc,(246,156,156),(139,197,246),(246,246,246),(255,255,255),(32,32,32)} if k!='3ddemo_school' else {esc,(246,156,156),(139,197,246)}
        for y in range(H):
            for x in range(W):
                C=collections.Counter(_cor(p[x,y]) for p in P); a=[(n,v) for n,v in C.most_common() if n not in ruim]
                if a and a[0][1]>=max(2,len(P)*.06): v=a[0][0]
                else: v=C.most_common(1)[0][0]
                if v: op[x,y]=v+(255,)
        base[c]=o
    # poucos exemplares do lado esquerdo: desenho espelhado do direito e chapa preenchida pela coluna sem letras
    for c in list(base):
        g,k,lado,_=c
        if k!='3ddemo_school': continue
        o=base[c]; op=o.load(); d=[v for q,v in base.items() if q[:3]==(g,k,'r') and len(grupos[q])>9]
        if d and len(grupos[c])<10 and lado=='l':
            D=d[0].transpose(Image.FLIP_LEFT_RIGHT); al=o.crop((0,12,128,48)); P=al.load(); best=None
            for dx in range(-60,20):
                T=Image.new('RGBA',D.size); T.paste(D,(dx,0)); Q=T.crop((0,12,128,48)).load(); e=sum(P[x,y]!=Q[x,y] for y in range(36) for x in range(96))
                if best is None or e<best[0]: best=(e,dx,T)
            print(c,'espelho',best[:2]); o.paste((0,0,0,0),(0,0,128,54)); o.paste(best[2].crop((0,0,128,54)),(0,0))
        elif d and len(grupos[c])<10: o.paste(d[0].crop((0,0,128,54)),(0,0))
        for y in range(54,64):
            q=op[91,y]
            for x in range(4,91): op[x,y]=q
    G={'n':0}; feitos={}; out={}; falta=collections.Counter()
    for p,n,m in L:
        g,k,pre,num,lado,lp,q2=RX.match(n).groups(); i=int(num); chave=(m[0],n)
        if chave not in feitos:
            b,A=im(fa,p,n,'e'); J=im(jp,p,n,'j')[1] if p in jp.index else A
            if pre=='ghost': i=1
            t=EXTRA.get(('ie01' if g=='data' else 'ie03o' if g=='ie03' else g,i)) or N['ie03o' if g=='ie03' else g].get(i,(0,0))[1]
            if g in('ie01','data') and k=='3ddemo_school' and i==20: t='Raimon'  # clubes do colégio: a imagem original diz Raimon
            if lp: t={'1':'1P','2':'2P'}[(re.search(r'[lr]p(\d)',n)[1])] if g=='ie01' else {'1':'Time A','2':'Time B'}[re.search(r'[lr]p(\d)',n)[1]]
            if lp: t={'l':'1P' if g=='ie01' else 'Time A','r':'2P' if g=='ie01' else 'Time B'}[lado]
            if k=='formation_emblem' and pre!='ghost' and not t or k=='score_school' and i in(201,202,203,204): feitos[chave]=None; continue
            if k=='formation_school' and i in(201,202): t=''
            if t is None or t==0: falta[n]+=1; feitos[chave]=None; continue
            o=Image.new('RGBA',A.size,(0,0,0,0)); cur=CURT.get(t,t)
            if k=='3ddemo_school':
                cl=classe(g,k,lado or 'r',J); B=base.get(cl) or next((v for q,v in base.items() if q[0]==g and q[1]==k and q[3]==cl[3]),J)
                o=B.copy(); cor=(246,156,156) if cl[3] else (139,197,246)
                w=88; mk=mascara(cur,w,8,((SB,.9),(AB,.85),(AN,.6))); carimba(o,mk,48-mk.width//2,50,cor,esc,1)
                # rótulo
                if g!='ie03o':
                    o.paste((0,0,0,0),(0,0,128,11)); mk=mascara('Técnica total',84,7,((SB,.8),(AB,.8))); carimba(o,mk,47-mk.width//2,-1,(41,205,65),esc,1)
                else:
                    r=(37,1,83,18) if lado!='l' else (8,1,60,18)
                    o.paste((0,0,0,0),(0,0,62,7) if lado!='l' else (34,0,96,7))
                    for tx,y in(('Técnica',-1),('total',7)):
                        mk=mascara(tx,44,7,((SB,.8),(AB,.8))); x=(82-mk.width) if lado!='l' else 12+(0 if y<0 else 12); carimba(o,mk,x,y,(106,222,98),esc,1)
            elif k in('formation_emblem','score_school'):
                if k=='formation_emblem':
                    x0,cx,x1=(66,98,172) if g=='ie03o' else (135,168,240); w=x1-x0-4
                    cl=classe(g,k,lado,J); o=J.copy(); B=base.get(cl)
                    if g!='ie03o':   # placa lisa: cada linha tem uma cor só (com poucos modelos, como a do Raimon, a média trazia a placa vermelha)
                        op=o.load()
                        for y in range(32):
                            v=collections.Counter(op[x,y] for x in range(x1-9,x1-1)).most_common(1)[0][0]
                            for x in range(129,x1-1): op[x,y]=v
                    elif B: o.paste(B.crop((x0,0,x1+(8 if g=='ie03o' else 0),32)),(x0,0))
                    mk=mascara(t,w,9,((SB,.85),(AB,.85),(AN,.6))); carimba(o,mk,max(cx-mk.width//2,x0+3),8,(246,246,246),esc if g!='ie03o' else (32,32,32),1)
                else:
                    if g=='ie01':
                        cl=classe(g,k,lado,J); o=base[cl].copy(); cx=71 if cl[3] else 113; c2=esc; w=108
                    else: cx=62; c2=esc; w=116
                    mk=mascara(t,w,9,((SB,.85),(AB,.85),(AN,.6))); carimba(o,mk,cx-mk.width//2,0,(246,246,246),c2,1)
            elif k=='formation_school':
                mk=mascara((t+' - ' if t else '')+'Formação',246,16,((SB,.8),(AN,.6))); carimba(o,mk,128-mk.width//2,1,(255,255,255),(57,57,57),2)
            else:
                w,cx,cap,y,cor,cont={'game_school':(104,54,12,1,(222,222,222),(0,0,0)),'pk_school_name':(47,24,8,1,(255,255,255),(57,57,57)),'vs_school_name':(92,48,12,5,(246,246,246),(24,24,24))}[k]
                if A.getpixel((A.width-1,A.height-1))[3]>99: o=Image.new('RGBA',A.size,J.getpixel((A.width-1,A.height-1)))
                e=2 if k!='pk_school_name' else 1
                mk=mascara(cur if k=='pk_school_name' else t,w,cap,((SB,.8),(AB,.8),(AN,.55))); carimba(o,mk,max(e,cx-mk.width//2),y,cor,cont,e)
            feitos[chave]=o
        if feitos[chave] is not None: out[p,n]=(im(fa,p,n,'e')[0],feitos[chave])
    print('sem nome',dict(falta)); return out
if __name__=='__main__':
    import random,time; t0=time.time(); o=gera(Fa(ES),Fa(JP)); print(len(o),'imagens',time.time()-t0); K=sorted(o); random.seed(int(sys.argv[1])); C=collections.defaultdict(list)
    for x in K: C[re.sub(r'\d+[lr]?p?\d?\.tga','',x[1])].append(x)
    S=[x for c in sorted(C) for x in random.sample(C[c],min(len(C[c]),int(sys.argv[2])))]
    X=Y=h=0; pos=[]
    for x in S:
        w=o[x][1].width*2+6
        if X+w>1560: X=0; Y+=h; h=0
        pos.append((X,Y)); X+=w; h=max(h,o[x][1].height*2+6)
    s=Image.new('RGB',(1560,Y+h),(90,110,140))
    for x,q in zip(S,pos): I=o[x][1].resize((o[x][1].width*2,o[x][1].height*2),0); s.paste(I,q,I)
    s.save(L0+os.environ['TP']+'.png'); print(s.size)

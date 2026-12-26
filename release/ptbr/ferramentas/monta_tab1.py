"""tabelas do IE1 em português: devolve {caminho: bytes}"""
import json,struct,re,collections,csv
from base import *; from dec import *; from pt_cod import *
from jin_monta import partes
G='inazuma1/data_iz/logic/'; S='inazuma1/data_iz/script/'
fur=lambda t:re.sub(r'\[([^/\]]*)/[^\]]*\]',r'\1',t)
D={n:json.load(open(L+'leg/'+n+'.json',encoding='utf8')) for n in 'pf itens itens_desc golpes golpes_desc blog times jin sp npc nomes_pt lugares'.split()}
LOG=collections.defaultdict(list)
def ach(j,*ds):
    for d in ds:
        for k in (j,j.replace('\r',''),fur(j),j.replace('\\n','\n'),fur(j.replace('\\n','\n'))):
            if k in D[d]: return D[d][k]
z=lambda b:bytes(b).split(b'\0')[0]
def e1(t): return enc(estreito(t))
def cab(t,cap,larga,onde):
    """larga se couber; senão estreita; senão registra e devolve None"""
    if larga:
        try: b=enc(largo(t))
        except Exception: b=None
        if b and len(b)<=cap and len(t)<=larga: return b
    b=e1(t)
    if len(b)<=cap: return b
    LOG['não cabe '+onde].append((t,len(b),cap)); return None
def reflui(t,mc,ml):
    """reparte em até ml linhas de mc letras se alguma linha passar"""
    ls=t.split('\n')
    if all(len(l)<=mc for l in ls) and len(ls)<=ml: return t
    o=['']
    for w in t.replace('\n',' ').split():
        n=(o[-1]+' '+w).strip()
        if len(n)<=mc: o[-1]=n
        else: o.append(w)
    return '\n'.join(o) if len(o)<=ml else None
class Str:
    def __init__(s,b): s.b=bytearray(b); s.novo={}
    def cap(s,o,ini):
        q=[i for i in ini if i>o]; f=min(q) if q else len(s.b); return f-o-1
    def poe(s,o,t,ini):
        """grava no lugar ou no fim; devolve deslocamento"""
        c=s.cap(o,ini)
        if len(t)<=c: s.b[o:o+c+1]=t+bytes(c+1-len(t)); return o
        if t in s.novo: return s.novo[t]
        s.b+=bytes(-len(s.b)%32); p=len(s.b); s.b+=t+bytes(1); s.b+=bytes(-len(s.b)%32); s.novo[t]=p; return p
def ptrs(e,j,dat,st,size,flds,trad,out,cond=None):
    a,b=j.read(G+dat),bytearray(out.get(G+dat) or e.read(G+dat)); SJ,SE=j.read(G+st),e.read(G+st); X=Str(SE)
    ini=set()
    for i in range(len(b)//size):
        for _,o in flds: ini.add(struct.unpack_from('<H',b,i*size+o)[0]*32)
    ini|={m.start() for m in re.finditer(rb'[^\0]+',SE) if m.start()%32==0 and SE[m.start()-1:m.start()]==b'\0'}
    n=0; feito={}
    for i in range(len(b)//size):
        for nm,o in flds:
            pj,pe=(struct.unpack_from('<H',q,i*size+o)[0]*32 for q in(a,b))
            if pj>=len(SJ) or (pj and SJ[pj-1]) or pe>=len(SE): continue
            tj=z(SJ[pj:pj+400])
            if not tj or not is_jp(raw(tj)): continue
            t=trad(nm,raw(tj),i)
            if t is None: LOG['sem tradução '+st].append((i,raw(tj)[:40])); continue
            nl='\\n' if b'\\n' in z(SE[pe:pe+400]) else '\n'
            v=t if isinstance(t,bytes) else e1(t).replace(b'\n',nl.encode())
            if pe in feito and feito[pe]!=v:   # duas entradas do espanhol dividiam a mesma frase
                p=X.poe(len(X.b),v,()) if v not in X.novo else X.novo[v]
            elif pe in feito: p=feito[pe,'p']
            else: p=X.poe(pe,v,ini); feito[pe]=v; feito[pe,'p']=p
            assert p//32<65536 and p%32==0; struct.pack_into('<H',b,i*size+o,p//32); n+=1
    out[G+dat]=bytes(b); out[G+st]=bytes(X.b); LOG['ok '+st].append(n)
GEN={'せいと':'Aluno','せいお':'Aluna','きょうし':'Professor','きょうお':'Professora','おとこ':'Homem','おんな':'Mulher','じい':'Vovô','ばあ':'Vovó','おとここ':'Menino','おんなこ':'Menina','しょっぷ':'Vendedor','めいど':'Maid','メイド':'Maid','いし':'Médico','かんごし':'Enfermeira','えき':'Ferroviário','けいさつ':'Policial','いなび':'Atendente','なつみぶか':'Assistente','ぜうす':'Zeus','ぜうすくろ':'Guarda','ていこく':'Teikoku','やせい':'Nosei','きらきら':'Ponto','くろふく':'H. de preto','ねこ':'Gato','にわとり':'Galinha','いぬ':'Cachorro','うさぎ':'Coelho','てんちょう':'Gerente','？？？？':'???','ふるかぶ':'Furukabu'}
Z2H=str.maketrans('０１２３４５６７８９','0123456789')
LG=None  # ligas.Ligas, posto por monta.py
AP={}   # número -> apelido em letras comuns, para a busca por nome
def nomes(e,j,out):
    a,b=j.read(G+'unitbase.dat'),bytearray(e.read(G+'unitbase.dat')); N={(n['jp'],n['ap_jp']):n for n in D['nomes_pt']}; Nj={n['jp']:n for n in D['nomes_pt']}
    c=0; res=[]
    for i in range(1,len(a)//96):
        r=a[i*96:i*96+96]; f=[raw(z(r[o:o+n])) for o,n in((0,16),(16,16),(32,32))]
        if not f[1] or f[0]=='ダミー' or f[1]=='ダミー': continue
        m=re.fullmatch('(.*?)([０-９]*)',f[1]); g=GEN.get(m[1])
        if g:
            k=(g+' '+m[2].translate(Z2H).lstrip('0')).strip(); ap,nome,full=k,k,k
            n=N.get((f[0],f[1])) if '　' in f[0] else None
            if n and m[1] in('？？？？',): nome=full='???'
        else:
            n=N.get((f[0],f[1])) or Nj.get(f[0])
            ap=(n and n['ap']) or D['npc'].get(f[1])
            if f[1] in D['npc'] and not n: ap=D['npc'][f[1]]
            if not ap: LOG['nome sem tradução'].append((i,f)); continue
            full=n['rom'] if n and '　' in f[0] else ap
            w=full.split(' ')
            nome=full if len(e1(full))<=14 else (w[0]+' '+w[1][0]+'.' if len(w)>1 and len(w[0])<=11 else ap)
            if len(e1(nome))>14: nome=ap
        if nome==full=='Endou Mamoru': nome=full='  '+full   # a estrela de capitão ocupa o começo da linha
        n0,n1,n2=e1(nome),(LG and LG.apelido(ap)) or e1(ap),e1(full)
        AP[i]=ap
        if max(len(n0),len(n1))>14 or len(n2)>30: LOG['nome longo'].append((i,nome,ap,full)); continue
        f3=b'\x81\x40\0'+bytes([0x80|((sum(n0)+0xc1+sum(n2))&0x7f)])+e1(ap)+b'\0'+n2+b'\0'   # formato da v3.2: leitura vazia, apelido, nome completo
        if len(f3)>32: f3=n2+b'\0'+(e1(ap) if len(n2)+len(e1(ap))+2<=32 else b'')
        hs=0x4b
        for q in n1: hs=(hs*5+q)&0xffffffff
        b[i*96:i*96+64]=n0.ljust(16,b'\0')+n1.ljust(15,b'\0')+bytes([hs&255])+f3.ljust(32,b'\0')
        c+=1; res.append((nome,ap,full))
    out[G+'unitbase.dat']=bytes(b); LOG['ok nomes'].append(c); return res
CURTO=json.load(open(L+'leg/curtos1.json',encoding='utf8')) if __import__('os').path.exists(L+'leg/curtos1.json') else {}
def marca_clubes(j,p,out):
    """a v3.2 apagou a marca do byte 19 com nomes longos; volta a do original"""
    a,b=j.read(p),bytearray(out[p])
    for o in range(0,len(a),32): b[o+18]=0; b[o+19:o+32]=a[o+19:o+32]
    out[p]=bytes(b)
def fixo(e,j,arq,regs,trad,larga,maxb,out,campo):
    """regs: iterável de deslocamentos; grava dentro do campo"""
    a,b=j.read(arq),bytearray(out.get(arq) or e.read(arq)); n=0
    for i,o in enumerate(regs(a)):
        s=raw(z(a[o:o+campo]))
        if not s or not is_jp(s) or re.search('システム予約|ダミー',s): continue
        r=a[o:o+campo]; assert not any(r[len(z(r)):]) or 'livetalk' in arq,('campo invade outros dados',arq,o)
        t=trad(s,i)
        if t is None: LOG['sem tradução '+arq.split('/')[-1]].append((o,s,es(z(b[o:o+campo])))); continue
        t=CURTO.get(t,t); q=cab(t,maxb,larga,arq.split('/')[-1])
        if q is None: continue
        b[o:o+campo]=q+bytes(campo-len(q)); n+=1
    out[arq]=bytes(b); LOG['ok '+arq.split('/')[-1]].append(n)
EXT={'ＯＢズ':'Veteranos','占い':'Adivinhos','運動部':'Ginastas','不良':'Delinquentes','帝国 (練習試合用)':'Teikoku Gakuen','ナゾの黒服':'Homens de preto','戦国の忍び':'Ninjas letais','黒おび柔道部':'Judô faixa-preta','バタあし水泳部':'Natação borboleta','漫研':'Clube de mangá','雷門':'Raimon','帝国':'Teikoku','野生':'Nosei','駅前':'Estação'}
LIVE=dict(zip('よっしゃ パスだ！ こっちだ あちゃー くそ！ よし！ うて！ あがれ！ さがれ！ あれ？ ちっ！ シュート わりぃ ここ！ きめろ！ ふう！ むむむ いけー！ だーっ そんな… ばかな！ はあ？ ええっ？ まさか！'.split(),'Isso! Passa! Aqui! Ai! Droga! Boa! Chuta! Sobe! Recua! Hã? Tsc! Chute! Foi mal Aqui! Marca! Ufa! Hum... Vai! Aaah! Não... Quê?! Hein? O quê? Será?!'.replace('Foi mal','Foi_mal').replace('O quê?','O_quê?').split()))
def times(e,j,D_,out,passo,trad):
    """team.pkb: blocos de tamanho fixo, nome nos 32 primeiros bytes; o índice (tipo 3) não muda"""
    p=D_+'team.pkb'; a,b=j.read(p),bytearray(e.read(p)); n=0; assert len(a)==len(b) and len(a)%passo==0
    for i in range(0,len(a),passo):
        s=raw(z(a[i:i+32]))
        if a[i:i+32]==b[i:i+32] and not is_jp(s): continue
        t=trad(s)
        if t is None: LOG['sem tradução team'].append((s,es(z(b[i:i+32])))); continue
        q=e1(t); assert len(q)<32,t; b[i:i+32]=q+bytes(32-len(q)); n+=1
    out[p]=bytes(b); LOG['ok team.pkb'].append(n)
def tudo(e,j):
    out={}
    r=nomes(e,j,out)
    def perf(nm,s,i):
        t=ach(s,'pf')
        if t is None: return None
        q=reflui(t,39,2)
        if q is None: LOG['perfil 3 linhas'].append((i,t)); return t
        return q
    ptrs(e,j,'unitbase.dat','unitbase.STR',96,(('',94),),perf,out)
    ptrs(e,j,'item.dat','item.STR',32,(('',30),),lambda n,s,i:(lambda t:t and (reflui(t,39,2) or (LOG['desc 3 linhas'].append(t),t)[1]))(ach(s,'itens_desc')),out)
    fixo(e,j,G+'item.dat',lambda a:range(0,len(a),32),lambda s,i:ach(s,'itens','golpes'),0,18,out,19)
    def golpe(n,s,i):
        if 'システム予約' in s: return None
        t=ach(s,'golpes') if n=='n' else ach(s,'golpes_desc')
        if t is None: return None
        if n=='n':
            if len(e1(t))>21: LOG['golpe longo'].append((t,len(e1(t))))
            return t
        return reflui(t,39,2) or (LOG['desc 3 linhas'].append(t),t)[1]
    ptrs(e,j,'command.dat','command.STR',24,(('n',16),('d',18)),golpe,out)
    ptrs(e,j,'games.dat','games.STR',48,(('',46),),lambda n,s,i:(lambda t:t and cab('\n'.join(' '+l for l in (reflui(t,30,2) or t).split('\n')),250,99,'games.STR'))(ach(s.strip('　'),'times','sp','blog') or ach(s,'times','sp','blog','objetivos') if 0 else ach(s,*[k for k in D if k not in('nomes_pt',)])),out)
    tr=lambda s,i:EXT.get(s) or ach(s,'times','lugares','sp','npc','blog')
    fixo(e,j,G+'clubinfo.dat',lambda a:range(0,len(a),32),tr,0,18,out,19); marca_clubes(j,G+'clubinfo.dat',out)
    fixo(e,j,G+'teamtitle.dat',lambda a:range(0,len(a),32),tr,0,18,out,20)
    fixo(e,j,G+'schinfo.dat',lambda a:range(0,len(a),32),tr,9,18,out,19)   # os bytes 19 e 20 são marcas do jogo
    fixo(e,j,G+'gmapbase.dat',lambda a:range(0,len(a),18),tr,7,16,out,18)
    fixo(e,j,G+'livetalk.dat',lambda a:range(0,len(a),16),lambda s,i:LIVE.get(s,'').replace('_',' ') or None,7,14,out,16)
    fixo(e,j,G+'rpgtitle.STR',lambda a:range(0,len(a),32),tr,0,17,out,32)
    fixo(e,j,G+'fieldinf.dat',lambda a:range(528,len(a),384),tr,10,20,out,24)
    fixo(e,j,G+'gamerule.dat',lambda a:range(2912,len(a),288),lambda s,i:tr(s,i),30,60,out,64)
    # Jinmyaku
    p=G+'JinmyakuData.dat'; a,b=j.read(p),e.read(p)
    rows=[r_['japones'] for r_ in csv.DictReader(open(L+'textos_ie1.csv',encoding='utf-8-sig'),delimiter=';') if 'Jinmyaku' in r_['categoria']]
    A,B,(ca,_),(cb,_)=partes(a,b,rows); o=bytearray(); k=0
    for (_,s),(q,m,t) in zip(A,B):
        v=ach(s,'jin'); 
        if v is None: LOG['sem tradução jin'].append(s); continue
        v=reflui(v,21,2) or (LOG['jin longo'].append(v),v)[1]
        w=enc(largo(v.replace('\n','\\n')).replace('\\n','\n')); w+=b'\0'*(2-len(w)%2); o+=b[k:q]+struct.pack('<H',len(w))+w; k=q+2+m
    for (i,_,_,s),(i2,q,m,t) in zip(ca,cb):
        v=ach(raw(s),'jin') or ach(raw(s),*[x for x in D if x!='nomes_pt'])
        if v is None: LOG['sem tradução jin'].append(raw(s)); continue
        v=reflui(v,22,2) or (LOG['jin longo'].append(v),v)[1]
        w=enc(largo(v.replace('\n','\\n')).replace('\\n','\n')); w+=b'\0'*(2-len(w)%2); assert len(w)<256; o+=b[k:q]+bytes((i2,len(w)))+w; k=q+2+m
    o+=b[k:]; out[p]=bytes(o)
    # busca por nome
    p=G+'usearch.dat'; a,b,u=j.read(p),bytearray(e.read(p)),j.read(G+'unitbase.dat'); n=0; NK={}
    for i in range(len(u)//96): NK.setdefault(struct.unpack_from('<H',u,i*96+66)[0],i)   # mesma ligação dos jogos 2 e 3
    for i in range(len(a)//48):
        t=AP.get(NK.get(struct.unpack_from('<H',a,i*48+36)[0]))
        if not t: continue
        q=enc(largo(t[:8])); b[i*48+16:i*48+32]=q+bytes(16-len(q)); n+=1
    out[p]=bytes(b); LOG['ok usearch'].append(n)
    # blog
    for f,passo,cs in (('blogpost.dat',584,((2,66),(68,518))),('blogres.dat',264,((1,263),))):
        a,b=j.read(S+f),bytearray(e.read(S+f)); n=0
        for i in range(len(a)//passo):
            for o,c in cs:
                s=raw(z(a[i*passo+o:i*passo+o+c]))
                if not s or not is_jp(s): continue
                t=ach(s,'blog')
                if t is None: LOG['sem tradução '+f].append(s[:30]); continue
                q=e1(reflui(t,41,5) or t); assert len(q)<c,(t,len(q)); b[i*passo+o:i*passo+o+c]=q+bytes(c-len(q)); n+=1
        out[S+f]=bytes(b); LOG['ok '+f].append(n)
    # nomes de times
    times(e,j,G,out,320,lambda s:EXT.get(s) or ach(s,'times'))
    return out,r
if __name__=='__main__':
    o,r=tudo(Fa(ES),Fa(JP))
    for k,v in LOG.items(): print(k,len(v),v[:14] if k[:2]!='ok' else v)
    print(r[:14]); print({k.split('/')[-1]:len(v) for k,v in o.items()})

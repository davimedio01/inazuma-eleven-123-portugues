"""tabelas do IE2, IE3 e Ogre em português: devolve {caminho: bytes}"""
import json,struct,re,collections,csv
from base import *; from dec import *; from pt_cod import *
import monta_tab1 as M1
from monta_tab1 import ach,D,GEN,EXT,LIVE,Z2H,z,e1,times,fur
from jin_monta import partes
from lugar_pt import todos
from ie123kit.ie3.comun.items import desofuscar_record,ofuscar_record
for n in('objetivos','mv'): D[n]=json.load(open(L+f'leg/{n}.json',encoding='utf8'))
LOG=collections.defaultdict(list)
LARG={2:dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',map(int,'8 7 7 7 6 5 8 7 2 5 7 6 8 7 8 6 8 7 7 6 7 7 10 7 6 7 6 6 6 6 6 4 6 5 2 4 6 2 8 5 6 6 6 3 6 4 6 6 8 5 6 6'.split())))}
AJ=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-?'",map(int,'1 1 1 1 2 3 1 1 1 2 1 2 1 1 1 2 1 2 1 2 1 1 2 1 2 2 2 2 2 2 2 2 2 2 1 0 1 1 1 2 2 2 2 1 2 2 2 2 1 3 2 2 2 2 1'.split())))
def crc(b):
    c=0xffff
    for x in b:
        c^=x
        for _ in range(8): c=(c>>1)^0xa001 if c&1 else c>>1
    return c
def fnv(b):
    h=0x811c9dc5
    for c in b: h=((h^c)*0x01000193)&0xffffffff
    return h
def curto3(t,q=None):
    """nome curto do IE3: 14 bytes com ajustes + verificação"""
    if q: t=q.decode('cp932')
    else: q=e1(t)
    v=0; nb=(2*(len(t)-1)+7)//8; assert len(q)<=13,t
    for k,c in enumerate(t[:-1]): v|=(AJ.get(c,2) if c<'\u3000' or not LG else max(0,min(3,8-LG.passo(c))))<<(2*k)
    if len(q)+1+nb>14: return q.ljust(16,b'\0')      # os ajustes não caberiam
    r=(q+b'\0'+v.to_bytes(4,'little')[:nb]).ljust(14,b'\0')
    return r+struct.pack('<H',fnv(r)>>16)
CUR3=dict(Fujibayashi='Fujibayasi',Hashiratani='Hashira',Ishitsukuri='Ishitsuku',Kamonohashi='Kamonohasi',Katsuramoto='Katsuramo',Kazamatsuri='Kazamatsu',Kuribayashi='Kuribayasi',Matsubayashi='Matsubaya',Minamishima='Minamisima',Moribayashi='Moribayasi',Natsumibuka='Natsumibu',Shimabukuro='Shimabuku',Shimogawara='Shimogawa',Tanushimaru='Tanushima')
N={(n['jp'],n['ap_jp']):n for n in D['nomes_pt']}; Nj={n['jp']:n for n in D['nomes_pt']}; Na={}
for n in D['nomes_pt']: Na.setdefault(n['ap_jp'],n['ap'])
def nomeia(jp,cu):
    """(nome, apelido, completo) ou None"""
    m=re.fullmatch('(.*?)([０-９]*)',cu); g=GEN.get(m[1])
    if set(cu)<=set('？') or g=='???': return '???','???','???'
    n=N.get((jp,cu))
    if not n and g: k=(g+' '+m[2].translate(Z2H).lstrip('0')).strip(); return k,k,k
    n=n or Nj.get(jp); ap=(n and n['ap']) or D['npc'].get(cu) or Na.get(cu)
    if not ap: return None
    return ap,ap,(n['rom'] if n and '　' in jp else ap)
LG=None  # ligas.Ligas, posto por monta.py
AP={}   # (pasta, número) -> apelido em letras comuns: os códigos dos pares são ideogramas e as listas/buscas os tomavam por japonês
def nomes2(e,j,G,out):
    p=G+'unitbase.dat'; a,b=j.read(p),bytearray(e.read(p)); c=0
    for i in range(1,len(a)//96):
        r=a[i*96:i*96+96]; f=[raw(z(r[o:o+n])) for o,n in((0,16),(16,16),(32,32))]
        if not f[1] or 'ダミー' in f[0]+f[1] or f[0] in('未定','システム予約'): continue
        t=nomeia(f[0],f[1])
        if not t: LOG['nome sem tradução'].append((G,i,f)); continue
        _,ap,full=t; w=full.split(' '); AP[G,i]=ap
        nome=full if len(e1(full))<=14 else (w[0]+' '+w[1][0]+'.' if len(w)>1 and len(e1(w[0]))<=11 else ap)
        if len(e1(nome))>14: nome=ap
        if nome==full=='Endou Mamoru': nome='  '+full
        n0,n1,n2=e1(nome),(LG and LG.apelido(ap)) or e1(ap),e1(full); assert max(len(n0),len(n1))<=14,t
        if len(n2)>26: LOG['nome completo longo'].append(full); n2=n1
        if len(n2)>12:   # a linha pequena da ficha só tem 12 posições; o resto caía fora do quadro
            g=LG.completo(full,12) if LG else None
            if g is None: LOG['nome completo sem grupos'].append(full)
            n2=g.encode('cp932') if g else n0.strip()
        q=bytearray(b[i*96:i*96+96]); q[0:16]=n0.ljust(16,b'\0'); q[16:31]=n1.ljust(15,b'\0'); q[31]=0; q[32:64]=n2.ljust(32,b'\0')
        W=[LARG[2].get(x,6 if x!=' ' else 5) if x<'\u3000' or not LG else LG.passo(x) for x in n1.decode('cp932')]   # uma largura por casa; a tradução espanhola usa até 11
        if len(W)<=10 and max(W[:-1] or [0])<=11 and len(n1)<=14:
            nb=bytearray(5)
            for k,v in enumerate(W[:-1]): nb[k//2]|=v<<(4*(k&1))
            h=crc(n1+b'\0'+b'\1'+bytes(nb[:4])+bytes([nb[4]&15])); q[59:64]=nb; q[15]=h&255; q[31]=1|((h>>8)&15)<<4; q[63]=(nb[4]&15)|(h>>12)<<4
        else: LOG['placa comum'].append(ap)
        b[i*96:i*96+96]=q; c+=1
    out[p]=bytes(b); LOG['ok nomes'].append(c)
def nomes3(e,j,G,out):
    p=G+'unitbase.dat'; a,b=j.read(p),bytearray(e.read(p)); c=0
    for i in range(1,len(a)//104):
        jp,cu=raw(z(a[i*104:i*104+28])),raw(z(a[i*104+28:i*104+44]))
        if not cu or 'ダミー' in jp+cu or jp in('未定','システム予約'): continue
        t=nomeia(jp,cu)
        if not t: LOG['nome sem tradução'].append((G,i,jp,cu)); continue
        _,ap,full=t; AP[G,i]=ap; q=LG and LG.apelido(ap)
        if not q: ap=CUR3.get(ap,ap)
        if not q and len(ap)>10: LOG['apelido longo'].append(ap); ap=ap[:10]
        n0=enc(largo(full)) if len(full)<=13 else e1(full)
        if len(n0)>27: LOG['nome completo longo'].append(full); n0=e1(t[1])
        b[i*104:i*104+28]=n0.ljust(28,b'\0'); b[i*104+28:i*104+44]=curto3(ap,q); c+=1
    out[p]=bytes(b); LOG['ok nomes'].append(c)
NPC3={'パパ':'Papai','ママ':'Mamãe','ケンママ':'Mãe do Ken','ケンちゃん':'Ken','じいさん':'Vovô','けいさつ':'Policial','ルシェ':'Lucé','ネネル':'Nenel','エルフェル':'Elfel','アツヤ':'Atsuya','ヒロト':'Hiroto','おフクさん':'Ofuku','たえ':'Tae','キラード':'Killard','サスケ':'Sasuke','バウゼン':'Bausen','ヒビキ':'Hibiki','ミスターＫ':'Mister K','ルカ':'Luca'}
def npcs(e,j,G,out):
    p=G+'unitbase_npc.dat'; a,b=j.read(p),bytearray(e.read(p)); c=0
    for i in range(len(a)//80):
        o=i*80; cu,es_=raw(z(a[o+16:o+32])),z(b[o+16:o+32])
        if a[o+16:o+32]==b[o+16:o+32] or not es_.strip(): continue
        t='???' if set(cu)<=set('？') else NPC3.get(cu) or D['npc'].get(cu) or (nomeia(raw(z(a[o:o+16])),cu) or (0,None))[1]
        if not t: LOG['npc sem tradução'].append((cu,es(es_))); continue
        t=CURTO.get(t,CUR3.get(t,t))
        if len(e1(t))>12: LOG['npc longo'].append(t); t=t[:10]
        b[o+16:o+32]=curto3(t); c+=1
    out[p]=bytes(b); LOG['ok npc'].append(c)
def busca2(e,j,G,out):
    p=G+'usearch.dat'; a,b=j.read(p),bytearray(e.read(p)); U=out[G+'unitbase.dat']; I={}; n=0
    for i in range(len(U)//96): I.setdefault(struct.unpack_from('<H',U,i*96+66)[0],i)
    for i in range(len(a)//48):
        k=I[struct.unpack_from('<H',a,i*48+36)[0]]; t=AP.get((G,k)) or z(U[k*96+16:k*96+31]).decode('cp932')
        if not t or is_jp(t): continue
        q=enc(largo(t))
        while len(q)>16: t=t[:-1]; q=enc(largo(t))
        b[i*48+16:i*48+32]=q.ljust(16,b'\0'); n+=1
    out[p]=bytes(b); LOG['ok usearch'].append(n)
def busca3(e,j,G,out):
    p=G+'usearch.dat'; a=j.read(p); U=out[G+'unitbase.dat']; I={}; n=0; A=[];B=[];C=[]
    for i in range(len(U)//104): I.setdefault(struct.unpack_from('<H',U,i*104+78)[0],i)
    for i in range(len(a)//44):
        r=a[i*44:i*44+44]; k=I[struct.unpack_from('<H',r,36)[0]]; t=e1(AP[G,k]) if (G,k) in AP else z(U[k*104+28:k*104+42]); s=raw(z(r[:16])); assert len(t)<16,t
        if s=='未定' or is_jp(raw(t)) or not t: C.append(r); LOG['ok usearch em japonês'].append((s,raw(t))); continue
        if t==b'???': A.append(t.ljust(16,b'\0')+r[16:]); continue
        u=t.decode('cp932'); q=enc(largo(u))
        while len(q)>16: u=u[:-1]; q=enc(largo(u))
        B.append((u.lower(),t.ljust(16,b'\0')+q.ljust(16,b'\0')+r[32:])); n+=1
    B.sort(key=lambda x:x[0]); v=b''.join(A+[x for _,x in B]+C); assert len(v)==len(a); out[p]=v; LOG['ok usearch'].append(n)
def pstr(e,j,G,dat,st,size,flds,trad,out,cresce,plano=(lambda b:b),volta=(lambda b:b)):
    """regrava os textos nos espaços dos textos trocados; só cresce o arquivo se `cresce`"""
    a,b=plano(j.read(G+dat)),bytearray(plano(out.get(G+dat) or e.read(G+dat))); SJ,SE=j.read(G+st),e.read(G+st); n=len(b)//size
    P=lambda q,i,o: struct.unpack_from('<H',q,i*size+o)[0]*32
    ini={P(b,i,o) for i in range(n) for _,o in flds}|{m.start() for m in re.finditer(rb'[^\0]+',SE) if m.start()%32==0 and SE[m.start()-1:m.start()]==b'\0'}|{0}; I=sorted(x for x in ini if x<len(SE))
    tr={}; fica=set()
    for i in range(n):
        for nm,o in flds:
            pj,pe=P(a,i,o),P(b,i,o)
            if pe>=len(SE): continue
            tj=z(SJ[pj:pj+400]) if pj<len(SJ) and not(pj and SJ[pj-1]) else b''
            t=trad(nm,raw(tj),i) if tj and is_jp(raw(tj)) else None
            if t is None:
                fica.add(pe)
                if tj and is_jp(raw(tj)) and 'システム予約' not in raw(tj): LOG['sem tradução '+st].append((G[:12],i,raw(tj)[:40]))
                continue
            v=t if isinstance(t,bytes) else e1(t)
            tr[i,o]=(pe,v)
    nl=b'\\n' if sum(b'\\n' in z(SE[pe:pe+400]) for pe,_ in tr.values())>len(tr)//4 else b'\n'
    liv={pe for pe,_ in tr.values()}-fica; seg=[]
    for k,x in enumerate(I):
        if x in liv and SE[x:x+1]!=b'\0':
            f=I[k+1] if k+1<len(I) else len(SE)
            if seg and seg[-1][1]==x: seg[-1][1]=f
            else: seg.append([x,f])
    S=bytearray(SE)
    for x,f in seg: S[x:f]=bytes(f-x)
    T=sorted({v.replace(b'\n',nl) for _,v in tr.values()},key=lambda v:-len(v)); pos={}
    for v in T:
        k=(len(v)+32)//32*32
        for s in seg:
            if s[1]-s[0]>=k or (s[1]==len(SE) and s[1]-s[0]>len(v)): pos[v]=s[0]; S[s[0]:s[0]+len(v)]=v; s[0]+=k; break
        else:
            S+=bytes(-len(S)%32); pos[v]=len(S); S+=v+bytes(k-len(v))
    if len(S)>len(SE): LOG['cresceu'].append((G[:12],st,len(SE),len(S)))
    assert cresce or len(S)<=len(SE),(st,len(S),len(SE))
    for (i,o),(pe,v) in tr.items(): p=pos[v.replace(b'\n',nl)]; assert p//32<65536; struct.pack_into('<H',b,i*size+o,p//32)
    for (i,o),(pe,v) in tr.items(): assert z(S[P(b,i,o):][:400])==v.replace(b'\n',nl)
    out[G+dat]=volta(bytes(b)); out[G+st]=bytes(S); LOG['ok '+st].append(len(tr))
def reflui(t,mp,ml):
    t=t.replace('\\n','\n'); ls=t.split('\n'); w=lambda s:px(estreito(s))
    if all(w(l)<=mp for l in ls) and len(ls)<=ml: return t
    o=['']
    for x in t.replace('\n',' ').split():
        n=(o[-1]+' '+x).strip()
        if w(n)<=mp: o[-1]=n
        else: o.append(x)
    if len(o)>ml: LOG['linhas demais'].append(t)
    return '\n'.join(o)
COD={'ファイルでバトル':'fichario','パックにキラキラ':'brilhava','カードつかおうぜ':'usecarta','めいじん':'mestre','ガッツな':'comgarra','わらいと':'risadas','ドはく':'dinamite','りょく':'verdejar'}
PEQ={'東京':'Tokyo','奈良':'Nara','北海道':'Hokkaido','京都':'Kyoto','愛媛':'Ehime','大阪':'Osaka','福岡':'Fukuoka','沖縄':'Okinawa','富士':'Fuji','世宇子':'Zeus'}
RX=re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\xfc]|[\x20-\x7e]){3,}')
def miudos(e,j,out):
    """nomes de dois ideogramas que o levantamento não listou"""
    for p in list(out):
        if not re.search(r'/logic/(BinderData|PracticeGame|clubinfo|schinfo|TournamentName)',p): continue
        a,b,c=j.read(p),e.read(p),bytearray(out[p])
        for m in RX.finditer(b):
            o=m.start(); s=raw(z(a[o:o+40]))
            if a[o:o+2]==b[o:o+2] and a[o:m.end()]==b[o:m.end()] or c[o:m.end()]!=m[0] or not s: continue
            t=tim(s) or PEQ.get(s) or X23.get(s) or ach(s,*FD)
            if not t: LOG['miúdo sem tradução'].append((p[8:12]+p.split('/')[-1],o,s,es(m[0]))); continue
            t=CURTO.get(t,t); f=m.end()
            while f<len(b) and b[f]==0: f+=1
            f2=o+len(z(a[o:o+40]))
            while f2<len(a) and a[f2]==0: f2+=1
            lim=min(f,f2)-o-1; r=enc(largo(t)) if m[0][:1]==b'\x82' else e1(t)
            if len(r)>min(lim,18): r=e1(t)
            if len(r)>min(lim,21): LOG['miúdo longo'].append((t,lim)); continue
            k=max(len(m[0]),len(r)); c[o:o+k]=r.ljust(k,b'\0'); LOG['ok miúdos'].append(1)
        assert len(c)==len(b); out[p]=bytes(c)
X23={**EXT,**COD,'[北海道/ほっかいどう]にいるみたいだぞ！':'Parece que estão\nem Hokkaidou!','[帝国/ていこく][学園/がくえん]にいるみたいだぞ！':'Parece que estão\nna Teikoku Gakuen!'}
ITX={'Ｆ－ＧＲＩＤ４４２':'F-Grid 442','Ｆ－ＮＥＯ':'F-Neo','Ｆ－ＫＡＧＥ':'F-Kage'}
CURTO={'Shin Teikoku Gakuen':'Shin Teikoku G.','Reis da frente e verso B':'Frente e verso B','Reis da frente e verso A':'Frente e verso A','Reis da frente e verso':'Frente e verso','Astros da América do Sul':'Astros sul-am.','Chave do laboratório':'Chave do lab.','Espírito indomável':'Alma indomável','Fortaleza inabalável':'Fortaleza','Loucos por velocidade':'Tudo por rapidez','Músculos milagrosos':'Supermúsculos','Rei da resistência':'Rei do fôlego','Velocidade de guepardo':'Guepardos velozes','Candidatos do Japão A':'Cand. Japão A','Candidatos do Japão B':'Cand. Japão B','Rep. da América do Sul':'Sel. América do Sul','Shin Seleção do mundo':'Shin Sel. do Mundo','Chuteiras planetárias':'Chuteira planetária','Pingente força bronze':'Ping. força bronze','Pingente defesa bronze':'Ping. defesa bronze'}
CURTO.update({k:v for k,v in (('Uniforme do príncipe', 'Unif. do príncipe'),('Chuteiras da vitória', 'Chut. da vitória'),('Chuteiras do esforço', 'Chut. do esforço'),('Uniforme Shin Teikoku', 'Unif. Shin Teikoku'),('Chuteiras crepúsculo', 'Chut. crepúsculo'),('Luvas da destruição', 'Luvas destruição'),('Pingente força prata', 'Ping. força prata'),('Pingente defesa prata', 'Ping. defesa prata'),('Mãe do Ken','Mãe (Ken)'),('Secretária','Secret.')) })
ROTA={'ダイスケの超次元トーナメント':'Supertorneio do Daisuke','鬼瓦刑事の超次元トーナメント':'Supertorneio do Onigawara','夕香の超次元トーナメント':'Supertorneio da Yuuka','ドリーム超次元トーナメント':'Supertorneio dos Sonhos','総一郎の超次元トーナメント':'Supertorneio do Souichirou','瞳子の超次元トーナメント':'Supertorneio da Hitomiko','ルシェの超次元トーナメント':'Supertorneio da Lucé'}
TIM={'Ｍ・Ｏ・Ｅ':'M.O.E.','◇ＮＩＮＪＡ◇':'Ninja','アインス':'Eins','アツヤ専用':'Time do Atsuya','綱海専用':'Time do Tsunami','中田専用':'Time do Nakata','アニマルス':'Animals','アルティメッツ':'Ultimates','アーバンズ':'Urbans','イナズマＯＢ':'Veteranos Inazuma','エネミーズ':'Enemies','エージェント':'Agentes','キャンと仲間たち':'Can e amigos','ザ・セン流':'The Senryuu','ジ　エンズ':'The Ends','ゼネシスＢ':'Genesis B','ダイアモンドダスト':'Diamond Dust','ダークス':'Darks','ツッパリーズ':'Delinquentes','トウ風団':'Toufuudan','パイレーツ':'Pirates','フューチャー':'Future','ブルズ':'Bulls','レイズ':'Rays','世宇子？？':'Zeus??','十二宮':'Doze Signos','千羽初鳥':'Senba Hatsudori','千羽小太郎':'Senba Kotarou','千羽猿飛':'Senba Sarutobi','四天王':'Quatro Reis','四路死苦':'Yoroshiku','地下修練場':'Treino subterrâneo','帝国学園？？':'Teikoku Gakuen??','御一行':'Comitiva','情報科学部':'Clube de Ciências','武人':'Guerreiros','演義団':'Engidan','白恋':'Hakuren','穏健派':'Moderados','蹴球団':'Shuukyuudan','風林火山':'Fuurinkazan','ＡＳＵＫＡ':'Asuka','ＥＸカオス':'EX Chaos','ＧＭＡ－０１':'GMA-01','ＧＭＸ－０２':'GMX-02','ＧＯＷＥＳＴ':'Go West','ＨＩＭＩＫＯ':'Himiko','ＫＡＢＵＫＩ':'Kabuki','ＬＥＶＥＬ－ＧＯ':'Level-Go','Ｏ・Ｔ・Ａ・Ｋ・Ｕ':'O.T.A.K.U.','ＰＥＮＧＵＩＮ':'Penguin','ＳＡＭＵＲＡＩ':'Samurai','ＳＨＩＮＯＢＩ':'Shinobi','ＳＰ改':'SP Kai','ＴＡＴＯＯ':'Tatoo'}
def tim(s):
    if s in TIM: return TIM[s]
    if s.startswith('ＮＮＷ－'): return ''.join(chr(ord(c)-0xfee0) if c!='－' else '-' for c in s)
    if s in('？？？','バインダー用'): return {'？？？':'???'}.get(s,s)
    return EXT.get(s) or ach(s,'times')
def fixas(e,j,g,T,out):
    """textos em posição fixa: usa os deslocamentos do levantamento"""
    for c,v in T[g].items():
        if not (c.startswith('tabela ') or c=='blog') or re.search(r'fmtsm|unitstat|gloveinfo|usearch|unitbase|ShopName|sp_binder|BattleRoute|games\.STR',c): continue
        for arq in sorted({x[2] for x in v}):
            q=[(x,int(x[3][1:])) for x in v if x[2]==arq and str(x[3])[:1]=='@']; dif=[x for x,_ in q if x[0]!=x[1]]
            if not dif: continue
            p=next(k for k in e.index if k.startswith(JO[g]+'/') and k.endswith('/'+arq) and 'ex_binder' not in k)
            a,b=j.read(p),bytearray(e.read(p)); mx=max(max(len(x[0]),len(x[1])) for x in dif); os_=[o for _,o in q]; n=0
            fw=sum(re.search(rb'\x82[\x60-\x9a]',x[1]) is not None for x in dif)>len(dif)/2
            for x,o in q:
                s=raw(x[0])
                if not is_jp(s) or re.search('システム予約|ダミー|対象外|無効|未定|^なし$|^[Ａ-Ｚー－]*$',s): continue
                if x[0]==x[1] and not re.search('rpgtitle',arq): continue
                pre=s[:len(s)-len(s.lstrip('　\n\r'))].replace('\r',''); s0=s.strip('　\n\r')
                t=X23.get(s) or X23.get(s0) or (LIVE.get(s) or '').replace('_',' ') or ach(s,*FD) or ach(s0,*FD)
                if not t: LOG['sem tradução '+arq].append((o,s,es(x[1]))); continue
                t=t.strip(); t=CURTO.get(t,t)
                if 'blog' in arq:
                    cab=None
                    prox=min([k for k in os_ if k>o],default=len(a)); lim=(64 if len(x[0])<=64 and prox-o<=66 else min(prox-o,516 if 'post' in arq else 256))-2
                    t=reflui(t,212,9)
                else:
                    f=o+len(x[1]); 
                    while f<len(b) and b[f]==0: f+=1
                    f2=o+len(x[0])
                    while f2<len(a) and a[f2]==0: f2+=1
                    lim=min(max(mx,64 if 'gamerule' in arq else 78 if 'Condition' in arq else 0),min(f,f2)-o-1)
                r=None
                for m in((largo,estreito) if fw else (estreito,)):
                    y=enc((pre if arq!='gamerule.dat' or 1 else '')+m(t.replace('\n','\\n')).replace('\\n','\n'))
                    if len(y)<=lim: r=y; break
                if r is None: LOG['não cabe '+arq].append((t,len(y),lim)); continue
                k=max(len(x[1]),len(r)); b[o:o+k]=r.ljust(k,b'\0'); n+=1
            assert len(b)==len(a); out[p]=bytes(b); LOG['ok '+arq].append(n)
JO={'ie2_fire':'inazuma2/data_iz','ie3':'inazuma3/data_iz','ie3_ogre':'inazuma3_ogre/data_iz'}
FD=[k for k in D if k!='nomes_pt']
def tudo(e,j,T=None):
    out={}; T=T or todos()
    for g,R_ in JO.items():
        G=R_+'/logic/'; d2=g=='ie2_fire'
        Ps=[G]+([G+'ex_binder/'] if g=='ie3_ogre' else [])
        for P in Ps:
            (nomes2 if d2 else nomes3)(e,j,P,out)
            def perf(nm,s,i):
                t=ach(s,'pf'); 
                if t is None: return None
                t=reflui(t,250,2); return t if d2 else enc(largo(t.replace('\n','\\n')).replace('\\n','\n'))
            pstr(e,j,P,'unitbase.dat','unitbase.STR',96 if d2 else 104,(('',94 if d2 else 102),),perf,out,not d2)
            (busca2 if d2 else busca3)(e,j,P,out)
            times(e,j,P,out,320 if d2 else 352,tim)
        def desc(s,*k):
            t=ach(s,*k)
            if t is None: return None
            t=reflui(t,250 if d2 else 276,2); return t if d2 else enc(largo(t.replace('\n','\\n')).replace('\\n','\n'))
        if not d2: npcs(e,j,G,out)
        # itens
        sz=36 if d2 else 44; f=(lambda b:b) if d2 else (lambda b:b''.join(desofuscar_record(b[o:o+44]) for o in range(0,len(b),44))); vf=(lambda b:b) if d2 else (lambda b:b''.join(ofuscar_record(b[o:o+44]) for o in range(0,len(b),44)))
        assert vf(f(e.read(G+'item.dat')))==e.read(G+'item.dat')
        a,b=f(j.read(G+'item.dat')),bytearray(f(e.read(G+'item.dat'))); n=0; cap=20 if d2 else 27   # no IE2 o byte 21 é a categoria do item
        for i in range(len(a)//sz):
            s=raw(z(a[i*sz:i*sz+cap+1]))
            if not is_jp(s) and s not in ITX or re.search('システム予約|ダミー|\\(仮\\)',s): continue
            t=ITX.get(s) or ach(s,'itens','golpes')
            assert not any(a[i*sz+k] for k in range(len(z(a[i*sz:i*sz+cap+1])),cap+1)),'campo do item invade a categoria'
            if d2: t=CURTO.get(t,t)
            if t is None: LOG['item sem tradução'].append((i,s,es(z(b[i*sz:i*sz+cap+1])))); continue
            q=e1(t)
            if len(q)>cap: LOG['item longo'].append((t,len(q),cap)); continue
            b[i*sz:i*sz+cap+1]=q.ljust(cap+1,b'\0'); n+=1
        out[G+'item.dat']=vf(bytes(b)); LOG['ok item nomes'].append(n)
        pstr(e,j,G,'item.dat','item.STR',sz,(('',34 if d2 else 42),),lambda n,s,i:desc(s,'itens_desc','itens'),out,not d2,f,vf)
        def golpe(n,s,i):
            if 'システム予約' in s: return None
            if n!='n': return desc(s,'golpes_desc','itens_desc','lugares')
            t=ach(s,'golpes','itens','lugares')
            if t and px(estreito(t))>130: LOG['golpe longo'].append((t,px(estreito(t))))
            return t
        pstr(e,j,G,'command.dat','command.STR',28 if d2 else 36,(('n',20),('d',22)) if d2 else (('n',24),('d',26)),golpe,out,not d2)
        if not d2: pstr(e,j,G,'tacticscmd.dat','tacticscmd.STR',20,(('n',12),('d',14)),golpe,out,True)
        def jogo(n,s,i):
            t=ach(s,*FD) or ach(s.strip('　'),*FD)
            if t is None: return None
            t=reflui(t,200,2); r=enc('　'+largo(t.strip().replace('\n','\\n　')).replace('\\n','\n')); return r
        pstr(e,j,G,'games.dat','games.STR',48,(('',46),),jogo,out,True)
        fixas(e,j,g,T,out)
        # nomes das lojas: uma linha por loja
        p=G+'ShopName.dat'; A,B=j.read(p).split(b'\r\n'),e.read(p).split(b'\r\n'); assert len(A)==len(B); n=0
        for i,(x,y) in enumerate(zip(A,B)):
            if x==y: continue
            t=ach(raw(x),*FD)
            if t is None: LOG['loja'].append(raw(x)); continue
            if px(estreito(t))>210: LOG['loja longa'].append(t)
            B[i]=enc(largo(t)); n+=1
        out[p]=b'\r\n'.join(B); LOG['ok lojas'].append(n)
        # rotas de partidas (IE3/Ogre)
        p=G+'BattleRouteTitle.dat'
        if p in e.index and not d2:
            a=j.read(p); b=bytearray(a); n=0
            for o in range(0,len(a),33):
                s=raw(z(a[o+1:o+33]))
                if not is_jp(s): continue
                t=ROTA.get(s) or ach(s,*FD); q=e1(t) if t else None
                if not q or len(q)>31: LOG['rota'].append((s,t)); continue
                b[o+1:o+33]=q.ljust(32,b'\0'); n+=1
            out[p]=bytes(b); LOG['ok rotas'].append(n)
        # Jinmyaku
        p=G+'JinmyakuData.dat'; a,b=j.read(p),e.read(p)
        rows=[r['japones'] for r in csv.DictReader(open(L+f'textos_{g}.csv',encoding='utf-8-sig'),delimiter=';') if 'Jinmyaku' in r['categoria']]
        A,B,(ca,_),(cb,_)=partes(a,b,rows); o=bytearray(); k=0; assert len(A)==len(B)
        def w16(v,mp): v=reflui(v,mp,2); w=enc(largo(v.replace('\n','\\n')).replace('\\n','\n')); return w+b'\0'*(2-len(w)%2)
        for (_,s),(q,m,t) in zip(A,B):
            v='？'*8 if set(s)<=set('？') else ach(s,'jin') or ach(s,*FD)
            if v is None: LOG['sem tradução jin'].append(s); continue
            w=w16(v,150); o+=b[k:q]+struct.pack('<H',len(w))+w; k=q+2+m
        for (i,_,_,s),(i2,q,m,t) in zip(ca,cb):
            s=raw(s); v='？'*8 if set(s)<=set('？') else ach(s,'jin') or ach(s,*FD)
            if v is None: LOG['sem tradução jin'].append(s); continue
            w=w16(v,150); assert len(w)<256; o+=b[k:q]+bytes((i2,len(w)))+w; k=q+2+m
        o+=b[k:]; out[p]=bytes(o); LOG['ok jin'].append(len(A)+len(ca))
        # fichário especial (Ogre)
        p=G+'sp_binder.STR'
        if p in e.index and g=='ie3_ogre':
            a,SJ=j.read(p[:-3]+'dat'),j.read(p); b=bytearray(e.read(p[:-3]+'dat')); SE=e.read(p); S=bytearray(); pos={}; n=struct.unpack_from('<H',a,0)[0]; c=0
            for i in range(n):
                x,y=(struct.unpack_from('<H',q,2+i*12+10)[0] for q in(a,b)); s=raw(z(SJ[x:x+400])); t=ach(s,'golpes_desc','itens_desc','sp')
                if t is None: LOG['sem tradução sp'].append(s); v=z(SE[y:y+400])
                else: v=e1(reflui(t,250,2)); c+=1
                if v not in pos: pos[v]=len(S); S+=v+b'\0'
                assert pos[v]<65536; struct.pack_into('<H',b,2+i*12+10,pos[v])
            out[p]=bytes(S); out[p[:-3]+'dat']=bytes(b); LOG['ok sp_binder'].append(c)
    miudos(e,j,out)
    for k,v in M1.LOG.items():
        if v: LOG[k]+=v
    M1.LOG.clear(); return out
if __name__=='__main__':
    o=tudo(Fa(ES),Fa(JP))
    for k,v in LOG.items(): print(k,len(v),v if k[:2]=='ok' or k=='cresceu' else v[:12])
    print(len(o),sum(map(len,o.values())))
    print(sorted({x for x in LOG.get('sem tradução team',())}))
    for k in LOG:
        if 'não cabe' in k or k in('npc sem tradução','sem tradução unitbase.STR','item longo'): print(k,sorted(set(LOG[k])))

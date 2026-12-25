"""diálogos, objetivos, placas, nomes ocultos e senhas do IE2/IE3/Ogre em português"""
import json,sys,collections,re
from base import *; from dec import *; from dlg_prep import norm
from pt_cod import *
from lugar_pt import todos
from ie123kit.nucleo.eventos.packnum import parse_index
from ie123kit.ie3.comun.ssd import parse_ssd
from ie123kit.ie3.comun.referencias import sustituir_tabla,reconstruir_evento,leer_referencias
from pacote import le,grava
from ie123kit.nucleo.compresion import lz10
DLG=json.load(open(L+'leg/dlg/dlg.json',encoding='utf8')); DLG.update(json.load(open(L+'leg/dlg/extra.json',encoding='utf8')))
EXC=json.load(open(L+'leg/dlg/exc.json',encoding='utf8'))   # mesma fala em espanhol, nome diferente em japonês
JPN=json.load(open(L+'leg/dlg/jp.json',encoding='utf8'))
OBJ=json.load(open(L+'leg/objetivos.json',encoding='utf8'))
OBJ.update({'準備はできた！　奈良に行こう！':'Tudo pronto! Vamos para Nara!','特訓が終わっているなら　木野に報告だ！':'Acabou o treino? Fale com a Kino!','大渦出現！　大海原中へ急げ！！':'Corra para o Colégio Ooumihara!','特訓開始だ！　木野に報告しよう！':'Fale com a Kino!','円堂たちは？　秘密の倉庫に向かおう！':'Vá ao depósito secreto!','仮です　デバッグフロアの音無と話してね！':'Fale com a Otonashi!','仮です！デバッグフロアの真ん中調べてね！':'Olhe no centro!','仮です！目の前の瞳子と話してね！':'Fale com a Hitomiko!','研究所に突入だ！　奥へ進もう！！':'Siga em frente!','キャラバンに急ごう':'Corra para a Caravana!'})
OCU={'？？？？':'???','かげやま':'Kageyama','ヒロト':'Hiroto','アツヤ':'Atsuya','ふぶき':'Fubuki','メガネ？':'Megane?','こぐれ':'Kogure','みどりかわ':'Midorikawa','きどう？':'Kidou?','アフロ？':'Aphrodi?','グラン？':'Gran?','かげやま？':'Kageyama?','ゆうか？':'Yuuka?','アツヤ？':'Atsuya?','スズメ？':'Suzume?','たえ？':'Tae?','だいすけ？':'Daisuke?','たえ':'Tae','ひびき':'Hibiki','イチノセ':'Ichinose','ミスターＫ':'Mister K','バーン？':'Burn?','ガゼル？':'Gazel?','ダイスケ？':'Daisuke?','円堂？':'Endou?'}
SEN={'よっつのぞくせい':'4elementos','デッキをつくろう':'grandebaralho','カードであそぼう':'pokerdeases','われらでんどうし':'sigaasregras','つよくてこわい':'luacheia','こわくてつよい':'abobora','コロコロげんてい':'todavendada','ハロウィンズだ！':'voadevassoura','エンター':'vamosjogar','ブレイン':'aofutebol','めがねかける':'Kakeru','よくほえる':'morde','すべてよし':'voando','いっけんにしかず':'fura','てんめいをまつ':'dentes','グングニル':'Gungnir','イプシロン':'Epsilon','ファースト':'Kyoto','さぎぬまおさむ':'Saginuma','ガイア':'Gaia','いまをまもれ':'cappuccino'}
JOGOS={'ie2_fire':'inazuma2/data_iz','ie2_blizzard':'inazuma2/data_iz_blizzard','ie3':'inazuma3/data_iz','ie3_ogre':'inazuma3_ogre/data_iz'}
def fala(q,mc,mp,log,onde):
    if q in JPN: DLG[q]=JPN[q]
    if q not in DLG: log['fala sem tradução'].append((onde,q)); return None
    for a,b in mc:
        s=quebra(EXC.get(f'{onde[0]}|{onde[2]}|{q}',DLG[q]),a,b,3,' ')
        if '\\f' not in s: break
    n=enc(largo(s,' '))
    if len(n)>247: log['fala longa'].append((onde,len(n),q)); return None
    return n
def outros(g,T,lug,log):
    """{(id do evento, bytes ES): bytes PT} para o que não é diálogo"""
    m={}; n=collections.Counter()
    for c,v in T[g].items():
        if not (c in('objetivo','nome oculto','nome de lugar') or c.startswith('outros')): continue
        for a,b,arq,i in v:
            ev,r=i.split('/'); arg=r.split('.')[-1].split('#')[0]; j=raw(a); t=None
            if c=='nome de lugar': q=lug.get((g,ev,b))
            else:
                if c=='nome oculto': t=OCU.get(j)
                elif c=='objetivo' or arg=='3': t=OBJ.get(j) or OBJ.get(fur(j))
                else: t=SEN.get(j)
                q=enc(largo(t) if b[:1]==b'\x82' and c.startswith('outros') and arg!='3' else estreito(t)) if t else None
            if q is None:
                if is_jp(j) and a!=b: log['sem tradução '+c].append((ev,j,es(b)))
                continue
            if c=='objetivo' and len(q)>52: log['objetivo longo'].append((t,len(q)))
            k=(int(ev),int(r.split('.')[0]),int(arg))
            if k in m and m[k]!=q: log['conflito'].append((k,j))
            m[k]=q; n[c]+=1
    return m,n
fur=lambda t:re.sub(r'\[([^/\]]*)/[^\]]*\]',r'\1',t)
def comprime_ok(b): return lz10.compress(b)
def ie2(fa,g,T,lug,log):
    out={}; O,n=outros(g,T,lug,log)
    for f in('eve','mch'):
        p=f'{JOGOS[g]}/script/{f}.pkb'
        if p not in fa.index: continue
        d=fa.read(p); h=fa.read(p[:-1]+'h'); B=le(h,d); rep={}
        for i,b in B.items():
            ch={}
            for k,t in enumerate(parse_ssd(b,Tb(),strict=False)[1] if b[:3]==b'SSD' else ()):
                if not t.raw: continue
                q=O.get((i,t.instruction,t.argument))
                if t.opcode==0x301d and t.argument==1:
                    if KANA.search(raw(t.raw)):
                        ch[k]=fala(raw(t.raw),((48,262),),0,log,(g,f,i,t.instruction)); log['ok fala'].append(1); continue
                    if not re.search('[Ａ-ｚa-z]',raw(t.raw)): continue
                    q=fala(norm(es(t.raw)),((48,262),),0,log,(g,f,i,t.instruction)); log['ok fala'].append(1)
                elif q: log['ok outros'].append(1)
                if q and q!=t.raw: ch[k]=q
            if ch: rep[i]=sustituir_tabla(b,ch)
        nh,nd=grava(h,d,rep); out[p]=nd; out[p[:-1]+'h']=nh; print(p,len(d),'->',len(nd),'eventos',len(rep))
    return out
def ie3(fa,g,T,lug,log):
    out={}; O,n=outros(g,T,lug,log); D=JOGOS[g]
    for f in('eve','mch'):
        p,pt=(f'{D}/script/{x}.pkb' for x in(f,f+'t'))
        h,d,ht,dt=fa.read(p[:-1]+'h'),fa.read(p),fa.read(pt[:-1]+'h'),fa.read(pt)
        B=le(h,d); E=le(ht,dt); r1,r2={},{}
        for i,b in B.items():
            ch={}
            for k,t in enumerate(parse_ssd(b,Tb(),strict=False)[1] if b[:3]==b'SSD' else ()):
                q=O.get((i,t.instruction,t.argument))
                if t.raw and q and t.opcode!=0x301d and q!=t.raw: ch[k]=q; log['ok outros'].append(1)
            nb=sustituir_tabla(b,ch) if ch else b
            if i in E and E[i]:
                from ie123kit.ie3.comun.ssd import parse_flat_text
                rp={}
                for t in parse_flat_text(E[i],Tb()):
                    s=raw(t.raw)
                    if not t.raw or KANA.search(s): continue
                    if not re.search('[Ａ-ｚa-z]',s): continue
                    q=fala(norm(es(t.raw)),((45,250),(48,262)),0,log,(g,f,i,t.offset))
                    if q: rp[t.offset]=q; log['ok fala'].append(1)
                if rp:
                    hd={r.inicio for r in leer_referencias(nb,E[i])[0]}
                    for o in set(rp)-hd: log['fala fora de uso'].append((g,f,i,o)); del rp[o]
                try: nb,ne,_=reconstruir_evento(nb,E[i],rp)
                except ValueError as x:
                    log['evento recusado'].append((g,f,i,str(x))); continue
                if ne!=E[i]: r2[i]=ne
            if nb!=b: r1[i]=nb
        for q,(hh,dd,kd,rr) in {p:(h,d,'eve',r1),pt:(ht,dt,'evet',r2)}.items():
            nh,nd=grava(hh,dd,rr); out[q]=nd; out[q[:-1]+'h']=nh; print(q,len(dd),'->',len(nd),'eventos',len(rr))
    return out
class Tb:
    def decode(s,b,**k): return ''
def tudo(fa,lug,log):
    T=todos(); o={}
    for g in('ie2_fire','ie2_blizzard'): o.update(ie2(fa,g,T,lug,log))
    for g in('ie3','ie3_ogre'): o.update(ie3(fa,g,T,lug,log))
    return o
if __name__=='__main__':
    import time; t0=time.time(); __import__("multiprocessing").freeze_support()
    from lugar_pt import prepara
    mapa,*_=prepara(open('work/shared/teste_pt/font/FONT8.bcfnt','rb').read())
    log=collections.defaultdict(list); o=tudo(Fa(ES),mapa,log)
    for k,v in log.items(): print(k,len(v),v[:12] if k[:2]!='ok' else '')
    print(time.time()-t0)

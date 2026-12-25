"""codificação e quebra de linha do português (larga e estreita)"""
import re,struct
from ie123kit.nucleo.fuentes.glifos_pt import FontePT,PLAN_PT
T='work/shared/teste_pt/'
PORT={l:chr(c) for l,_,_,c in PLAN_PT}
PORT.update({'è':PORT['é'],'È':PORT['É'],'ì':PORT['í'],'—':'－','–':'－','-':'－','‐':'－','‘':'’',"'":'’','ò':'Δ','°':'°'})
CTL=re.compile(r'(\\[nf]|%-?[0-9]*[dsF])')
F12=FontePT(open(T+'font/FONT12.bcfnt','rb').read())
AV={c:struct.unpack_from('<bBB',F12.data,F12.cwdh(g))[2] for c,g in F12.cmap.items()}
def _asp(t):
    # "reto" -> “ ”
    o=[];ab=False
    for c in t:
        if c=='"': o.append('”' if ab else '“'); ab=not ab
        else: o.append(c)
    return ''.join(o)
def largo(t,espaco='　'):
    o=[]
    for p in CTL.split(_asp(t)):
        if CTL.fullmatch(p): o.append(p); continue
        for c in p:
            c=PORT.get(c,c)
            o.append(espaco if c==' ' else chr(ord(c)+0xfee0) if '!'<=c<='~' else c)
    return ''.join(o)
def estreito(t):
    t=_asp(t)
    return ''.join({'－':'-','’':"'"}.get(PORT.get(c,c),PORT.get(c,c)) for c in t)
def enc(s):
    b=s.encode('cp932')
    for c in CTL.sub('',s):
        if c not in '\n ' and ord(c) not in F12.cmap: raise ValueError('sem glifo %r em %r'%(c,s))
    return b
def px(s): return sum(AV.get(ord(c),12) for c in s)
_FIM={}
def tela(s):
    """largura na tela, em px, com a folga final das letras (o espaço sai com 7 px, seja estreito ou largo); da caixa cabem 300"""
    if not _FIM:
        import folga
        F=FontePT(bytearray(open(T+'font/FONT12.bcfnt','rb').read())); folga.folga(F,folga.letras())
        _FIM.update({c:struct.unpack_from('<bBB',F.data,F.cwdh(g))[2] for c,g in F.cmap.items()}); _FIM[32]=_FIM[0x3000]=7
    return sum(_FIM.get(ord(c),12) for c in s)
NOME='Endouuu'
def quebra(t,mc,mp,ml=3,espaco='　'):
    """texto com ¶ -> páginas de até ml linhas; nunca corta palavra"""
    pags=[]
    for pg in t.split('¶'):
        lin=['']
        for w in pg.strip().split(' '):
            n=(lin[-1]+' '+w) if lin[-1] else w
            v=largo(re.sub('%[0-9]*s',NOME,n),espaco)
            if lin[-1] and (len(v)>mc or px(v)>mp or tela(v)>300): lin.append(w)
            else: lin[-1]=n
        # equilíbrio: evita uma palavra curta sozinha na última linha
        if len(lin)>1 and len(lin[-1])<6 and ' ' in lin[-2]:
            a,b=lin[-2].rsplit(' ',1)
            if len(b)+len(lin[-1])+1<=mc and tela(largo(b+' '+lin[-1],espaco))<=300: lin[-2:]=[a,b+' '+lin[-1]]
        for i in range(0,len(lin),ml): pags.append('\\n'.join(lin[i:i+ml]))
    return '\\f'.join(pags)

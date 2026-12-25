"""folga(F): na FONT12, dá 1 px de folga às letras (e pares) que terminam numa haste cheia; antes encostavam na seguinte (u, n, h, i, l...)"""
import struct
LET='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
def haste(m,w):
    """a última coluna do avanço é uma haste?"""
    if not w or w>len(m[0]): return False
    al=[y for y,l in enumerate(m) if any(v>=5 for v in l)]
    if not al: return False
    c=[l[w-1] for l in m]; return max(c)>=11 and sum(c)>=.6*15*(al[-1]-al[0]+1)
PONTO='.!iíì'   # 2 px sem folga nenhuma: "..." virava um traço e "i!" encostava
def folga(F,codigos):
    from pt_cod import PORT
    n=[]; ja=set()
    for c in PONTO:
        c=ord(PORT.get(c,c))
        for k in (c,c+0xfee0) if c<127 else (c,):
            g=F.cmap.get(k)
            if g is None or g in ja: continue
            ja.add(g); l,w,a=struct.unpack_from('<bBB',F.data,F.cwdh(g))
            if a==w==2: struct.pack_into('<bBB',F.data,F.cwdh(g),-6,3,3); n.append(k)
    for c in codigos:
        g=F.cmap.get(c)
        if g is None or g in ja: continue
        ja.add(g); l,w,a=struct.unpack_from('<bBB',F.data,F.cwdh(g))
        if a==w and w<F.t['cell_w'] and haste(F.ler(g),w): w+=1; struct.pack_into('<bBB',F.data,F.cwdh(g),-((15-w)//2),w,w); n.append(c)
    return n
def letras():
    from pt_cod import largo,PORT
    s=LET+''.join(PORT); r=set()
    for c in s:
        for x in (c,PORT.get(c,c)):
            if len(x)==1 and x.isalpha(): r.add(ord(x)); r.add(ord(x)+0xfee0) if ord(x)<127 else None
    return sorted(r)

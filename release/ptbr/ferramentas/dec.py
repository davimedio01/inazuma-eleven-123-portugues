import json,re,struct
from ie123kit.nucleo.fuentes.glifos_pt import FontePT
L='work/shared/levantamento/'
_12=json.load(open(L+'ocr_FONT12.json')); _8=json.load(open(L+'ocr_FONT8.json'))
def tab(o): return {int(c):v[1].replace('I','\x01').replace('l','\x01') for c,v in o.items() if v[0]<1.6 and int(c)>0x2500 or int(c) in(0x42a,0x437,0x43b,0x44b)}
T12,T8=tab(_12),tab(_8); BAD8={int(c) for c,v in _8.items() if v[0]>=1.6}
T12[0x9fa0]='ta.'
C={0x391+i:c for i,c in enumerate('áéíóúüñÁÉÍÓÚÑ¡¿È')}
for i,c in zip((0x3a1,0x3a3,0x3a4,0x3a5,0x3a6,0x3a7,0x3a8,0x3a9,0x3b1),'ōūāŌīēĀĒŪ'): C[i]=c
C.update({0x3b6:'l. 1',0x3bb:'ño',0x3bd:'pr',0x3c6:'us'})
for i,c in ((0x410,'á'),(0x412,'é'),(0x413,'í'),(0x41d,'ñ'),(0x41e,'¿')): C.setdefault(i,c)
def _met(f,o):
    B=open(L+f'font_rom/{f}.bcfnt','rb').read(); F=FontePT(B); m={}
    for c,gi in F.cmap.items():
        l,g,a=struct.unpack_from('<bBB',B,F.cwdh(gi)); v=o.get(str(c))
        if v and len(v)>3: x0,x1=v[2],v[3]
        elif 0xff01<=c<=0xff5e or c in C0:
            cs=[i for i,col in enumerate(zip(*F.ler(gi))) if any(x>=8 for x in col)]
            if not cs: continue
            x0,x1=cs[0],cs[-1]+1
        else: continue
        m[c]=(l+x0,a-l-x1)
    return m
C0=set(range(0x391,0x3b2))
M12,M8=_met('FONT12',_12),_met('FONT8',_8)
GAP=5
KANA=re.compile('[ぁ-ゖァ-ヺ]'); KAN=re.compile('[一-鿿]'); JPX=re.compile('[ぁ-ゖァ-ヺ一-鿿]')
def raw(b): return bytes(b).decode('cp932','replace')
def gaps(s,M):
    return [(M[ord(a)][1]+M[ord(b)][0],a,b) for a,b in zip(s,s[1:]) if ord(a) in M and ord(b) in M]
def _d(s,G,M):
    t=[]; p=None
    for c in s:
        n=ord(c)
        if p in M and n in M and (p in G or n in G) and M[p][1]+M[n][0]>=GAP: t.append(' ')
        p=n
        if n in G: t.append(G[n])
        elif n in C: t.append(C[n])
        elif 0xff01<=n<=0xff5e: t.append(chr(n-0xfee0))
        elif n==0x3000: t.append(' ')
        else: t.append(c)
    s=''.join(t)
    if '\x01' in s:
        s=re.sub('(?<=[A-ZÁÉÍÓÚÑ])\x01(?=[A-ZÁÉÍÓÚÑ\x01]|$)','I',s)
        s=re.sub('(?<![a-záéíóúñA-Z\x01])\x01(?=[nmsrtdg][a-z ])','I',s).replace('\x01','l')
    return s
def es(b):
    s=raw(b)
    if KANA.search(s): return s
    a=_d(s,T12,M12)
    if not KAN.search(a): return a
    b8=_d(s,T8,M8)
    return b8 if len(KAN.findall(b8))<len(KAN.findall(a)) else a
def is_jp(s): return bool(JPX.search(s))

"""títulos das músicas no Museu (Extras): o menu da coletânea (ina_menu.cro) desenha a FONT12 sem compensar o recuo de cada letra,
e "Sugee!" virava "Suged". As letras com recuo diferente do comum ganham uma cópia com o mesmo recuo, em códigos sem uso."""
import struct
A0,A1,TAB,N=0x10956,0x10bcb,0x19c50,21; REC=-4
def _med(F,c): return struct.unpack_from('<bBB',F.data,F.cwdh(F.cmap[ord(c)]))
def monta(b,lg):
    b=bytearray(b); F=lg.F['FONT12']; u=lambda o:struct.unpack_from('<I',b,o)[0]; S=[u(u(0xC8)+i*12) for i in range(u(0xCC))]; R={}
    for i in range(u(0x12c)):
        o=u(0x128)+i*12; w,ty,sg,_,_,ad=struct.unpack_from('<IBBBBI',b,o); d=S[sg]+ad
        if A0<=d<A1: R[S[w&15]+(w>>4)]=(o,d,S[sg])
    assert sorted(R)==[TAB+4*k for k in range(N)],[hex(x) for x in R]
    T=[(k,bytes(b[d:b.index(b'\0',d)]).decode('ascii')) for k,(o,d,_) in sorted(R.items())]; var={}
    def letra(c):
        if c==' ': return '  '   # dois estreitos (6 px) ocupam menos bytes que um largo
        l,w,a=_med(F,c); m=F.ler(F.cmap[ord(c)]); tinta=[x for x in range(len(m[0])) if any(r[x]>=4 for r in m)]; x0,x1=tinta[0],tinta[-1]+1
        if l in (REC,REC+1): return c   # o recuo comum, ou o das maiúsculas (1 px): fica como está
        if c not in var:
            W=F.t['cell_w']; ch=lg.livres.pop(0); g=F.cmap[ord(ch)]; e=c in '!il'; F.escrever(g,[[0]*e+r[x0:x1]+[0]*(W-x1+x0-e) for r in m]); w=x1-x0+1+e; struct.pack_into('<bBB',F.data,F.cwdh(g),REC,w,w); var[c]=ch
        return var[c]
    o=A0; novo=bytearray(A1-A0)
    for k,t in T:
        t=t.replace(' ~',' (').replace('~',')'); q=''.join(map(letra,t)).encode('utf8')+b'\0'
        if o+len(q)>A1: raise ValueError(('não coube',o+len(q)-A1,t))
        novo[o-A0:o-A0+len(q)]=q; r,_,s=R[k]; struct.pack_into('<I',b,r+8,o-s); o+=len(q)
    b[A0:A1]=novo; print('museu',len(T),'títulos',len(var),'letras',A1-o,'bytes livres'); return bytes(b)

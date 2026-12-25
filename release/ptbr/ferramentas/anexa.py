"""troca arquivos num archive.fa já montado. python anexa.py archive.fa caminho=arquivo ..."""
import struct,sys; from base import Fa
def anexa(fa,T):
    e=Fa(fa); d=e.d; fe={}
    for i in range(e.de_cnt):
        o=e.de_off+i*24; fc=struct.unpack_from('<H',d,o+4)[0]; nb,ff=struct.unpack_from('<II',d,o+8); dn=e._name(struct.unpack_from('<I',d,o+20)[0])
        for q in range(fc):
            fo=e.fe_off+(ff+q)*16; p=dn+e._name(nb+struct.unpack_from('<I',d,fo+4)[0])
            if p in T: fe[p]=fo
    do=e.data_off; del d; assert set(fe)==set(T),set(T)-set(fe)
    try: e.d.close()
    except Exception: pass
    with open(fa,'r+b') as h:
        for p,f in T.items(): v=open(f,'rb').read(); h.seek(0,2); h.write(bytes(-h.tell()%16)); pos=h.tell(); h.write(v); h.seek(fe[p]+8); h.write(struct.pack('<II',pos-do,len(v)))
    n=Fa(fa); assert all(n.read(p)==open(f,'rb').read() for p,f in T.items()); print('trocados',len(T))
if __name__=='__main__': anexa(sys.argv[1],dict(a.split('=',1) for a in sys.argv[2:]))

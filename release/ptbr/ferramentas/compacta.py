"""copia um archive.fa trocando vídeos e sem o espaço morto dos arquivos substituídos.
python compacta.py origem destino [pasta de vídeos] ; confere todos os arquivos no fim"""
import struct,sys,os; from base import Fa
def compacta(a,b,troca):
    e=Fa(a); d=e.d; fe=[]
    for i in range(e.de_cnt):
        o=e.de_off+i*24; fc=struct.unpack_from('<H',d,o+4)[0]; nb,ff=struct.unpack_from('<II',d,o+8); dn=e._name(struct.unpack_from('<I',d,o+20)[0])
        for q in range(fc): fo=e.fe_off+(ff+q)*16; fe.append((dn+e._name(nb+struct.unpack_from('<I',d,fo+4)[0]),fo))
    assert len(fe)==len(e.index) and not set(troca)-set(e.index); cab=bytearray(d[:e.data_off]); ja={}
    with open(b,'wb') as h:
        h.write(cab)
        for p,fo in sorted(fe,key=lambda q:e.index[q[0]][0]):
            o,s=e.index[p]; k=p if p in troca else (o,s)
            if k not in ja: h.write(bytes(-h.tell()%16)); ja[k]=h.tell(); v=open(troca[p],'rb').read() if p in troca else d[o:o+s]; h.write(v)
            struct.pack_into('<II',cab,fo+8,ja[k]-e.data_off,os.path.getsize(troca[p]) if p in troca else s)
        h.seek(0); h.write(cab)
    n=Fa(b); assert list(n.index)==list(e.index)
    ruim=[p for p in e.index if (open(troca[p],'rb').read() if p in troca else e.read(p))!=n.read(p)]; assert not ruim,ruim[:5]
    print(len(e.index),'arquivos,',len(troca),'trocados, 0 diferentes;',os.path.getsize(a),'->',os.path.getsize(b))
if __name__=='__main__':
    T={}
    if sys.argv[3:]:
        sys.path.insert(0,'release/ptbr'); import gera_videos as G
        T={p:os.path.join(sys.argv[3],n) for n,p in G.lista()[0].items() if os.path.exists(os.path.join(sys.argv[3],n))}
    compacta(sys.argv[1],sys.argv[2],T)

import mmap,struct
from ie123kit.nucleo.contenedores.fa import FaArchive
class Fa(FaArchive):
    def __init__(s,p):
        s.ruta=p; s._indice=None; s._f=open(p,'rb'); s.d=mmap.mmap(s._f.fileno(),0,access=mmap.ACCESS_READ); d=s.d
        s.de_off,s.dh_off,s.fe_off,s.name_off,s.data_off=struct.unpack_from('<5i',d,4); s.de_cnt=struct.unpack_from('<H',d,24)[0]; s.fe_cnt=struct.unpack_from('<I',d,28)[0]
        s.entries=s._walk()
    def _name(s,b):
        o=s.name_off+b; e=s.d.find(b'\0',o); return s.d[o:e].decode('shift-jis','replace')
R='work/shared/release_v32/'
JP='work/shared/base_3ds/romfs/archive.fa'; ES=R+'es/archive.fa'; RO=R+'romaji/archive.fa'

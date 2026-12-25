"""nome PT do time por jogo e número de imagem"""
import struct
from base import *; from dec import raw,es
from monta_tab23 import tim
CT={'ie01':('inazuma1/data_iz/logic/team.pkb',320),'ie02':('inazuma2/data_iz/logic/team.pkb',320),'ie03':('inazuma3/data_iz/logic/team.pkb',352),'ie03o':('inazuma3_ogre/data_iz/logic/team.pkb',352)}
def times(g):
    p,r=CT[g]; d=Fa(JP).read(p); M={}
    for i in range(len(d)//r):
        a=raw(d[i*r:i*r+32].split(b'\0')[0]); M.setdefault(struct.unpack_from('<H',d,i*r+32)[0],(a,tim(a)))
    return M

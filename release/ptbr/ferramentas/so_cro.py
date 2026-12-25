"""refaz só os módulos CRO e os põe em teste_pt/cro_novo e na pasta de mods do emulador de teste"""
import os,sys
import monta_cro
from lugar_pt import prepara; from ligas import Ligas
ft={n:bytearray(open(f'work/shared/teste_pt/font/{n}.bcfnt','rb').read()) for n in ('FONT12','FONT12T','FONT8')}
mapa,f8,n,_,out=prepara(ft['FONT8']); ft['FONT8']=bytearray(f8)
lg=Ligas(ft,ocupados={c for s in out.values() for c in s}); log=[]
M='work/shared/teste_pt/emu/azahar2/user/load/mods/00040000000BB800/romfs/cro/'; os.makedirs(M,exist_ok=True)
for c in('ina_main1','ina_main2','ina_main3ogre'):
    b=monta_cro.monta(c,lg,log); a=open(f'work/shared/teste_pt/romfs/cro/{c}.cro','rb').read(); d=[i for i in range(len(b)) if a[i]!=b[i]]
    R=[]
    for i in d:
        if R and i-R[-1][1]<16: R[-1][1]=i
        else: R.append([i,i])
    print(c,len(b)==len(a),len(d),[(hex(x),hex(y),a[x:y+1][:40],b[x:y+1][:40]) for x,y in R])
    open(M+c+'.cro','wb').write(b)
assert not log,log

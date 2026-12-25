"""monta o romfs de teste em português em work/shared/teste_pt/romfs"""
import sys,os,shutil,collections,json,struct,glob,time
from base import *; from dec import *
import pares,monta_dlg,monta_tab1,monta_cro,monta_dlg23,monta_tab23
from lugar_pt import prepara,todos; from ligas import Ligas
from pt_cod import *
from ie123kit.nucleo.contenedores.fa import fe_offset_of
OUT='work/shared/teste_pt/romfs/'
def videos(e):
    r={}
    for f in glob.glob(L+'video/pt/*.moflex'):
        g,n=os.path.basename(f).split('-',1)
        dirs={'ie1':'inazuma1/','ie2':'inazuma2/','ie2_b':'inazuma2/','ie3':'inazuma3/','ie3_ogre':'inazuma3_ogre/','movie':'movie/'}[g]
        c=[p for p in e.index if p.startswith(dirs) and p.endswith('/'+n)]
        if g.startswith('ie2') and len(c)>1: c=[p for p in c if ('_b/' in p or 'blizzard' in p)==(g=='ie2_b')]
        assert len(c)==1,(f,c); r[c[0]]=f
    return r
def main():
    e,j=Fa(ES),Fa(JP); T=todos(); novo={}
    ft={n:bytearray(open(f'work/shared/teste_pt/font/{n}.bcfnt','rb').read()) for n in ('FONT12','FONT12T','FONT8')}
    mapa,f8,n,_,out=prepara(ft['FONT8']); ft['FONT8']=bytearray(f8)
    lg=Ligas(ft,ocupados={c for s in out.values() for c in s}); log=[]
    cro={c:monta_cro.monta(c,lg,log) for c in('ina_main1','ina_main2','ina_main3ogre')}; assert not log,log
    D={'objetivos':json.load(open(L+'leg/objetivos.json',encoding='utf8'))}; monta_tab1.D.update(D)
    n=json.load(open(L+'leg/nomes.json',encoding='utf8')); Ligas.PARES,_,_=pares.pares({x.get('pt_ap') or x['ap'] for x in n}); monta_tab1.LG=lg
    ob={}
    for a,b,_,_ in T['ie1']['objetivo']:
        t=monta_tab1.ach(raw(a),'objetivos'); q=t and enc(estreito(t))
        if q: assert len(q)<=45,(t,len(q)); ob[b]=q
    lu={k[2]:v for k,v in mapa.items() if k[0]=='ie1' and k[1] is None}
    lg2=collections.defaultdict(list); falta=collections.Counter()
    def f(m,nome):
        def g(b):
            if b in m: return m[b]
            falta[nome,raw(b)]+=1
        return g
    novo.update(monta_dlg.ie1(e,f(ob,'obj'),f(lu,'lugar'),lg2)); print({k:len(v) for k,v in lg2.items()}); print([x[:1] and x for x in falta][:20])
    assert not lg2['fala sem tradução'] and not lg2['fala longa']
    t1,_=monta_tab1.tudo(e,j); novo.update(t1); print({k:len(v) for k,v in monta_tab1.LOG.items() if k[:2]!='ok'})
    l23=collections.defaultdict(list); d23=monta_dlg23.tudo(e,mapa,l23); assert not set(d23)&set(novo); novo.update(d23)
    print({k:len(v) for k,v in l23.items()}); assert not any(l23.get(k) for k in('fala sem tradução','fala longa','objetivo longo'))
    monta_tab23.LG=lg; t2=monta_tab23.tudo(e,j,T); print('apelidos sem par',len(lg.sem),sorted(lg.sem)); print('grupos',len(lg.cod),'códigos livres',len(lg.livres)); assert not set(t2)&set(novo); novo.update(t2); print({k:len(v) for k,v in monta_tab23.LOG.items() if k[:2]!='ok'})
    import pickle
    pickle.dump(dict(lg.cod),open(L+'lg_cod.pkl','wb'))   # para audita_nomes.py ler os pares
    for f in sorted(glob.glob(L+'img/*.pkl')):   # imagens refeitas (img_junta.py)
        I=pickle.load(open(f,'rb')); assert 'z_resto' in f or not set(I)&set(novo),f; novo.update(I); print('imagens',os.path.basename(f),len(I))
    import gamestring; g='message/jp/GameString.'; novo[g+'bin'],novo[g+'tbl']=gamestring.gera(e.read(g+'bin'),e.read(g+'tbl'))
    import folga; print('folga',len(folga.folga(lg.F['FONT12'],folga.letras()+[ord(c) for c in lg.cod.values()])))
    import museu; cro['ina_menu']=museu.monta(open(R+'es/cro/ina_menu.cro','rb').read(),lg)   # depois da folga, que muda o recuo de algumas letras
    for n in ft: novo[f'font/{n}.bcfnt']=bytes(lg.F[n].data)
    V=videos(e); print('videos',len(V))
    os.makedirs(OUT+'cro',exist_ok=True); shutil.copyfile(ES,OUT+'archive.fa')
    for c in glob.glob(R+'es/cro/*.cro'): shutil.copyfile(c,OUT+'cro/'+os.path.basename(c))
    for k,v in cro.items(): open(OUT+f'cro/{k}.cro','wb').write(v)
    off=sorted(o for o,_ in e.index.values()); cont=collections.Counter(off)
    import bisect
    fe={}
    d=e.d
    for i in range(e.de_cnt):
        o=e.de_off+i*24; fc=struct.unpack_from('<H',d,o+4)[0]; nb,ff=struct.unpack_from('<II',d,o+8); dn=e._name(struct.unpack_from('<I',d,o+20)[0])
        for q in range(fc):
            fo=e.fe_off+(ff+q)*16; fe[dn+e._name(nb+struct.unpack_from('<I',d,fo+4)[0])]=fo
    with open(OUT+'archive.fa','r+b') as h:
        ap=0
        for p,v in list(novo.items())+list(V.items()):
            if isinstance(v,str): v=open(v,'rb').read()
            o,s=e.index[p]
            if bytes(d[o:o+s])==v: continue
            k=bisect.bisect_right(off,o); lim=(off[k] if k<len(off) else len(d))-o
            if len(v)<=lim and cont[o]==1: h.seek(o); h.write(v); pos=o
            else:
                h.seek(0,2); h.write(bytes(-h.tell()%16)); pos=h.tell(); h.write(v); ap+=1
            h.seek(fe[p]+8); h.write(struct.pack('<II',pos-e.data_off,len(v)))
    n=Fa(OUT+'archive.fa')
    for p,v in list(novo.items())+list(V.items()):
        if isinstance(v,str): v=open(v,'rb').read()
        assert n.read(p)==v,p
    dif=[p for p in e.index if p not in novo and p not in V and e.read(p)!=n.read(p)]; print('conferido; anexados',ap,'intactos diferentes',len(dif),'tam',os.path.getsize(OUT+'archive.fa'))
if __name__=='__main__': main()

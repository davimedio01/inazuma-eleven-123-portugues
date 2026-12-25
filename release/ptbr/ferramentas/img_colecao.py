"""títulos da galeria (col_img.py) no formato do img_junta.py"""
import collections
from PIL import Image
import col_img as C, img_ui as U
def um(a):
    i,x,t=a; C.FORCA[0]=i in C.DUAS; C.LX[:]=[195 if i==1310 else 172,290 if i==1170 else 130]
    return i,C.faz(U.arr(x,3),U.arr(x,4) if x[4] else None,t,U.pinta,U.compoe,U.SUAVE).tobytes()
def gera(fa,jp):
    from ie123kit.nucleo.graficos.texturas import iter_ctpk
    from concurrent.futures import ProcessPoolExecutor
    D,X,J,M=U.rotulos(); T=C.textos(); o={}
    with ProcessPoolExecutor(8) as p: r=list(p.map(um,[(i,X[i],T[i]) for i in T],chunksize=8))
    for i,b in r:
        if b!=X[i][3]:
            im=Image.frombytes('RGBA',X[i][2][:2],b)
            for p,n in X[i][7]: o[p,n]=im
    por=collections.defaultdict(set); z={}
    for p,n in o: por[p].add(n)
    for p,ns in por.items():
        for t in iter_ctpk(fa.read(p)):
            if t.nombre in ns: z[p,t.nombre]=(t.blob,o[p,t.nombre])
    return z

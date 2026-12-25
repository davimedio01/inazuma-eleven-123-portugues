from dec import *; import struct,re,json
from jinfmt import textos
def cadeia(a,k):
    o=[]
    while k+2<=len(a):
        i,n=a[k],a[k+1]; o.append((i,k,n,a[k+2:k+2+n])); k+=2+n
    return o,k
def partes(a,b,rows):
    """(jp,pos es,tam es) dos nós e da cauda"""
    B=textos(b); p=0; A=[]
    for j in rows:
        s=j.encode('cp932','ignore'); q=a.find(s,p)
        if q>=0 and struct.unpack_from('<H',a,q-2)[0] in (len(s),len(s)+1,len(s)+2): A.append((q,j)); p=q+len(s)
    k=a.find('ゆうじょうポイントが%s'.encode('cp932'))-2; mark=a[k-40:k]; m=b.find(mark)+40
    A=[x for x in A if x[0]<k]
    return A,B,cadeia(a,k),cadeia(b,m)
if __name__=='__main__':
    import csv; from base import *
    G='inazuma1/data_iz/logic/JinmyakuData.dat'; a,b=Fa(JP).read(G),Fa(ES).read(G)
    rows=[r['japones'] for r in csv.DictReader(open(L+'textos_ie1.csv',encoding='utf-8-sig'),delimiter=';') if 'Jinmyaku' in r['categoria']]
    A,B,(ca,fa),(cb,fb)=partes(a,b,rows); print(len(A),len(B),len(ca),fa==len(a),len(cb),fb==len(b))
    print([(x[0],raw(x[3])) for x in ca][:70]); print([(x[0],x[2]-len(x[3].rstrip(b'\0')),es(x[3])) for x in cb][:8]); print([x[0] for x in ca]==[x[0] for x in cb],b[-3:])
    print([j for _,j in A][-3:],[raw(t[2]) for t in B[-3:]])

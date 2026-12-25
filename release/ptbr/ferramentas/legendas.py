import csv,struct,json
from base import *; from dec import *
j,e=Fa(JP),Fa(ES)
def subs(b):
    o=[];p=0
    while p+12<=len(b):
        a,z,n=struct.unpack_from('<III',b,p)
        if a==0xffffffff: break
        o.append((a,z,b[p+12:p+12+n].split(b'\0')[0])); p+=12+n+(-n%4)
    return o
if __name__=='__main__':
    rows=[]; seen={}
    for p in sorted(j.index):
        if '/movie/' not in p or not p.endswith('.moflex'): continue
        q=p.replace('/movie/','/movie/txt/').replace('.moflex','.dat').replace('data_iz_blizzard/movie/txt/op00','data_iz/movie/txt/op00b')
        if q not in j.index: print('sem txt',p); continue
        A,B=subs(j.read(q)),subs(e.read(q))
        if [x[:2] for x in A]!=[x[:2] for x in B]: print('tempos diferem',p,len(A),len(B))
        for i in range(max(len(A),len(B))):
            a=A[i] if i<len(A) else None; b=B[i] if i<len(B) else None
            rows.append([p,i,(a or b)[0],(a or b)[1],raw(a[2]) if a else '',es(b[2]) if b else '',(b[0],b[1]) if b else ''])
    json.dump(rows,open(L+'legendas.json','w',encoding='utf8'),ensure_ascii=False)
    print(len(rows),len({(r[4],r[5]) for r in rows}),len({r[0] for r in rows}))

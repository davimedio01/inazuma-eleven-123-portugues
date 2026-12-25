import sys,re
from cro_ver import *
def soltos(f):
    """cadeias alteradas pelo espanhol que nenhuma referência aponta (itens de listas seguidas)"""
    A,B=pega(f); cob=set()
    for v,c,c2,js,j,e,n,m,s in bons(f): cob.update(range(v,v+len(s)+1))
    o=[];i=0;feito=set()
    for i in range(len(A)):
        if A[i]==B[i] or i in cob or i in feito: continue
        a=i
        while a and B[a-1]!=0: a-=1
        b=B.index(b'\0',i); s=B[a:b]
        if not s or len(s)>300: continue
        feito.update(range(a,b+1))
        try: t=s.decode('cp932')
        except Exception: continue
        if a in cob: continue
        j=z(A,a); 
        try: tj=j.decode('cp932')
        except Exception: tj='?'+j[1:].decode('cp932','replace')
        fim=b
        while B[fim]==0: fim+=1
        o.append((a,fim-a-1,len(s),len(j),tj,es(s),s))
    return o
if __name__=='__main__':
    for a,c,n,m,j,e,s in soltos(sys.argv[1]): print(f"{a:x} {c} {n}/{m}{'' if s[:1]>=b'~' else 'a'} {j.replace(chr(10),'¬')[:50]} | {e.replace(chr(10),'¬')}")

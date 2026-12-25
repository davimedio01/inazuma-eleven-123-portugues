import re,struct
from dec import raw,KANA,KAN
def textos(a):
    """posições (p,len) dos textos: u16 len + texto"""
    o=[]; p=0
    while p<len(a)-4:
        n=struct.unpack_from('<H',a,p)[0]
        if 8<=n<=200 and p+2+n<=len(a):
            t=a[p+2:p+2+n]; s=t.rstrip(b'\0')
            if len(t)-len(s)in(1,2) and len(s)>5 and b'\0' not in s:
                try: u=s.decode('cp932')
                except Exception: u=''
                if u and len(re.findall('[ぁ-んァ-ヶー一-龥！-～Α-ωa-zA-Z　！\[\]/ﾞ%、。・\\n]',u))>len(u)*.85: o.append((p,n,s)); p+=2+n; continue
        p+=1
    return o
if __name__=='__main__':
    from base import *
    G='inazuma1/data_iz/logic/JinmyakuData.dat'
    a,b=Fa(JP).read(G),Fa(ES).read(G); A,B=textos(a),textos(b); print(len(A),len(B))
    pa=pb=0; dif=0
    for (p,n,s),(q,m,t) in zip(A,B):
        if a[pa:p]!=b[pb:q]: dif+=1; print('dif',p,q,a[pa:p].hex()[:80],b[pb:q].hex()[:80])
        pa,pb=p+2+n,q+2+m
    print('resto igual',a[pa:]==b[pb:],len(a)-pa,dif)
    for (p,n,s),(q,m,t) in zip(A,B): print(n-len(s),m-len(t),raw(s),'|',raw(t).replace('\n','/'))

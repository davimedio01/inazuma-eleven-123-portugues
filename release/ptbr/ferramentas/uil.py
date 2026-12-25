"""rotula os pedaços: OCR + aproximação com ui_pt.txt (+ uim.txt manual) -> uil.json {n: ES canônico}"""
import json,pickle,re,unicodedata,difflib,sys,os
L0='work/shared/levantamento/'
def pt():
    D={}
    for l in open(L0+'leg/ui_pt.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l and l[0]!='#' and '=' in l[1:]:
            i=l.index('=',1); a,b=l[:i],l[i+1:]
            if a.startswith('"') and '"=' in l: i=l.index('"=')+1; a,b=l[:i],l[i+1:]
            D[a]=b
    return D
def nor(s):
    s=unicodedata.normalize('NFD',s.lower().replace('0','o').replace('1','l').replace('|','').replace('\\','l'))
    s=''.join(c for c in s if c.isalnum()); return s.replace('i','l').replace('rn','m')
def rotula(O,D):
    K={}
    for k in D: K.setdefault(nor(k),k)
    ks=list(K); R={}; M={}
    for n,(a,b) in O.items():
        best=(0,None)
        for t in {a,b}:
            q=nor(t)
            if len(q)<1: continue
            if q in M: s,c=M[q]
            elif q in K: s,c=1,K[q]
            else:
                s,c=0,None
                if len(q)>=4:
                    for k in ks:
                        if abs(len(k)-len(q))>max(2,len(q)*.25): continue
                        sm=difflib.SequenceMatcher(None,q,k,autojunk=False)
                        if sm.real_quick_ratio()<=s or sm.quick_ratio()<=s: continue
                        r=sm.ratio()
                        if r>s: s,c=r,K[k]
                M[q]=(s,c)
            if s>best[0]: best=(s,c)
        if best[0]>=.84 and best[1]: R[n]=(best[1],round(best[0],3))
    return R
if __name__=='__main__':
    O=json.load(open(L0+'uio.json',encoding='utf8')); D=pt(); R=rotula(O,D)
    json.dump(R,open(L0+'uil.json','w',encoding='utf8'),ensure_ascii=False)
    print(len(D),'textos;',len(R),'de',len(O),'rotulados; exatos',sum(v[1]==1 for v in R.values()))
    print(' ; '.join(f'{O[n][0] or O[n][1]}→{v[0]}({v[1]})' for n,v in R.items() if v[1]<.87)[:9000])

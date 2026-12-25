# dialogos unicos (espanhol) em ordem de historia + termos ja traduzidos
import csv,json,re,collections,sys
B='work/shared/levantamento/';L=B+'leg/'
J=lambda f:json.load(open(L+f,encoding='utf8'))
fur=lambda t:re.sub(r'\[([^/\]]*)/[^\]]*\]',r'\1',t)
def norm(e): return re.sub(' +',' ',re.sub(r'\\n',' ',e).replace('\\f','¶')).strip()
def linhas(ks):
    for k in ks:
        yield from ((k,r) for r in csv.DictReader(open(B+f'textos_{k}.csv',encoding='utf-8-sig'),delimiter=';'))
ALL=('ie1','ie2_fire','ie2_blizzard','ie3','ie3_ogre')
def termos():
    T=collections.defaultdict(collections.Counter)
    N=J('nomes_pt.json'); O=J('nomes.json')
    for a,b in zip(N,O):
        for q in b.get('es_ap') or ():
            if a['ap'] and q.strip(): T[q.strip()][a['ap']]+=1
        for q in b.get('es') or ():
            if ' ' in q.strip(): T[q.strip()][a['rom']]+=1
    D={}
    for f in ('golpes.json','itens.json','times.json','lugares.json'): D.update(J(f))
    for k,r in linhas(ALL):
        c=r['categoria']
        if c in('golpes: nome','itens: nome','nome de lugar','táticas: nome') or c.startswith('nomes de times'):
            j=r['japones']; p=D.get(j) or D.get(fur(j)); e=r['espanhol'].strip()
            if p and e and len(e)>4 and not re.search('[ぁ-んァ-ヶ一-龥]',e): T[e][p]+=3
    return T
if __name__=='__main__':
    T=termos(); txt=[]; 
    for k,r in linhas(ALL):
        if r['categoria'].startswith('dialogo') and r['estado'] in('traduzido','só no espanhol','latino'): txt.append(norm(r['espanhol']))
    U=set(txt); W=collections.Counter()
    for t in U: W.update(re.findall(r"[A-ZÁÉÍÓÚÑ][\wáéíóúñü'-]*",t))
    big='\n'.join(U); out=[]
    for e,c in T.items():
        if ' ' in e or '-' in e: n=big.count(e)
        else: n=W[e]
        if n>=2: out.append((n,e,c.most_common(3)))
    out.sort(reverse=True); print(len(out))
    print(' ; '.join(f"{e}={'|'.join(x for x,_ in c)}:{n}" for n,e,c in out))

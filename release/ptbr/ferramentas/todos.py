import json,os,sys,time
from concurrent.futures import ThreadPoolExecutor
from codifica import *
D=V+'pt/'; os.makedirs(D,exist_ok=True); LOG=V+'pt_log.jsonl'
feito={json.loads(l)['p'] for l in open(LOG,encoding='utf8')} if os.path.exists(LOG) else set()
ps=sorted((p for p in PT if p not in feito),key=lambda p:-os.path.getsize(V+'jp/'+local(p)))
def um(p):
    t=time.time(); o=os.path.getsize(V+'jp/'+local(p)); qp=18 if p.startswith('inazuma1') else 20
    try:
        while 1:
            r=grava(p,qp,D+local(p))
            if r[2]<=o*1.1 or qp>=26: break
            qp+=2
        with open(LOG,'a',encoding='utf8') as h: h.write(json.dumps(dict(p=p,qp=qp,quadros=r[0],lidos=r[1],tam=r[2],orig=o,psnr=r[3],s=round(time.time()-t)))+'\n')
    except (SystemExit,Exception) as e: print('ERRO',p,str(e)[:400],flush=True)
with ThreadPoolExecutor(11) as x: list(x.map(um,ps))
print('fim')

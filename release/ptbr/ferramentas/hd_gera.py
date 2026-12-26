"""pacote de texturas 4x (Real-ESRGAN) para o Azahar, a partir de hd_lista.pkl. python hd_gera.py <destino> [regex]; retoma de onde parou"""
import sys,os,re,pickle,subprocess,shutil,numpy as np,cv2; from base import *; from hd_lista import OUT; from multiprocessing import Pool
from ie123kit.nucleo.compresion import sszl; from ctx import decode; from PIL import Image
E=os.path.abspath('work/shared/herramientas/realesrgan/bin')+'/'; T='work/shared/levantamento/hd_tmp/'; _f=None
nome=lambda k: f'tex1_{k[2]}x{k[3]}_{k[0]:016X}_{k[1]}.png'
def tira(a):
    global _f
    p,ls,d=a
    if _f is None: _f=Fa(OUT)
    x=_f.read(p); x=bytes(sszl.unwrap(x)) if x[:4]==b'SSZL' else x; r=[]
    for k,i in ls:
        try: im=decode(x[i:]).convert('RGBA')
        except Exception as e: r.append((nome(k),str(e))); continue
        q=np.array(im); v=q[...,3]>8
        if not v.any() or np.ptp(q.reshape(-1,4),0).max()<6: r.append((nome(k),'lisa')); continue
        if not v.all():   # cor vizinha por baixo do transparente, para a ampliação não criar halo
            _,lb=cv2.distanceTransformWithLabels((~v).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t=np.zeros((lb.max()+1,3),np.uint8); t[lb[v]]=q[v][:,:3]; q[...,:3]=t[lb]
        q=np.pad(q,((8,8),(8,8),(0,0)),'edge'); Image.fromarray(q[...,:3]).save(d+nome(k),compress_level=1)
        if not v.all() or im.getextrema()[3][0]<255: Image.fromarray(q[...,3]).save(d+'a_'+nome(k),compress_level=1)
    return r
def junta(a):
    n,e,s,D=a; m=cv2.imread(s+n); h,w=m.shape[:2]
    # a IA desloca um pouco as cores: a parte suave da imagem volta a ser a do original
    g=cv2.imread(T+'rgb/'+n).astype(np.float32); d=cv2.GaussianBlur(g-cv2.resize(m,(w//4,h//4),interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),2.5); m=np.clip(m+cv2.resize(d,(w,h),interpolation=cv2.INTER_LINEAR),0,255).round().astype(np.uint8); m=m[32:h-32,32:w-32];  al=e+'a_'+n
    if os.path.exists(al): q=cv2.imread(al,0); q=cv2.resize(q,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)[32:h-32,32:w-32]; q=np.clip((q.astype(np.float32)-128)*1.6+128,0,255) if set(np.unique(cv2.imread(al,0)))<={0,255} else q; m=np.dstack([m,q.astype(np.uint8)])
    cv2.imwrite(D+n+'.p.png',m,[cv2.IMWRITE_PNG_COMPRESSION,4]); os.replace(D+n+'.p.png',D+n)
def main():
    D=sys.argv[1].rstrip('/')+'/'; os.makedirs(D,exist_ok=True); o=pickle.load(open('work/shared/levantamento/hd_lista.pkl','rb')); rx=re.compile(sys.argv[2] if sys.argv[2:] else '.')
    pula=set(open(D+'../hd_lisas.txt').read().split()) if os.path.exists(D+'../hd_lisas.txt') else set(); por={}; tem=set(os.listdir(D))
    for k,(p,n,i,mp) in o.items():
        if rx.search(p) and nome(k) not in tem and nome(k) not in pula: por.setdefault(p,[]).append((k,i))
    P=sorted(por); print(len(P),'arquivos',sum(map(len,por.values())),'texturas',flush=True); lotes=[]; ac=0
    for p in P:
        if not lotes or ac>8e6: lotes.append([]); ac=0
        lotes[-1].append(p); ac+=sum(k[2]*k[3] for k,_ in por[p])
    with Pool(5) as pool:
        for j,l in enumerate(lotes):
            e,s=T+'e/',T+'s/'; shutil.rmtree(T,ignore_errors=True); os.makedirs(e); os.makedirs(s); os.makedirs(T+'rgb/')
            r=[x for y in pool.map(tira,[(p,por[p],e) for p in l]) for x in y]; open(D+'../hd_lisas.txt','a').write(''.join(n+'\n' for n,m in r)); er=[x for x in r if x[1]!='lisa']
            ns=[n for n in os.listdir(e) if n[:2]!='a_']
            for n in ns: os.replace(e+n,T+'rgb/'+n)
            if ns: subprocess.run([E+'realesrgan-ncnn-vulkan.exe','-i',T+'rgb',"-o",s,'-m',E+'models','-n','realesrgan-x4plus-anime','-s','4','-f','png','-j','2:2:4'],capture_output=True,check=True); assert len(os.listdir(s))==len(ns); pool.map(junta,[(n,e,s,D) for n in ns])
            print(j+1,'/',len(lotes),len(ns),er[:2],flush=True)
    shutil.rmtree(T,ignore_errors=True); open(D+'pack.json','w').write('{"author":"davimedio01","version":"0.3.1","description":"Inazuma Eleven 1-2-3 PT-BR: imagens ampliadas 4x","options":{"skip_mipmap":true,"flip_png_files":true,"use_new_hash":true},"textures":{}}')
if __name__=='__main__': main()

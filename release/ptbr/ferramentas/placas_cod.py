import subprocess,os,glob,sys,numpy as np,shutil
from codifica import ENC,gira
P='work/shared/levantamento/video/'; V=P+'pl/'
def nome(n): return n.replace('inazuma','ie').replace('_blizzard','_b')
def cod(npy,qp):
    a=np.rot90(np.load(npy),-1,(1,2)); n=nome(os.path.basename(npy)[3:-4]); raw=V+n+'.yuv'; o=V+n+'.moflex'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','240x320','-r','24','-i','-','-pix_fmt','yuv420p','-f','rawvideo',raw],stdin=subprocess.PIPE); p.communicate(np.ascontiguousarray(a).tobytes())
    r=subprocess.run([ENC,'-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','yuv420p','-s:v','240x320','-r','24','-i',raw,'-an','-c:v','mobiclip','-mobiclip','1','-moflex','1','-qp',str(qp),'-pix_fmt','yuv420p','-threads','1','-x264opts','mvrange=32','-f','moflex',o],capture_output=True,text=True); os.remove(raw); assert r.returncode==0,r.stderr[-300:]
    gira(o); return n,os.path.getsize(o),os.path.getsize(V+'es_'+os.path.basename(npy)[3:-4]+'.moflex')
if __name__=='__main__':
    qp=int(sys.argv[1])
    for f in sorted(glob.glob(V+'pt_*.npy')):
        if len(sys.argv)>2 and sys.argv[2] not in f: continue
        n,a,b=cod(f,qp); print(n,a,b); shutil.copy(V+n+'.moflex',P+'pt/'+n+'.moflex')
    for n in ('inazuma1-am0301','inazuma1-am0602','inazuma1-am1201','inazuma3_ogre-a3m26a','inazuma3_ogre-a3m29a','inazuma3_ogre-a3m34a','inazuma3_ogre-a3m37a'): shutil.copy(V+'jp_'+n+'.moflex',P+'pt/'+nome(n)+'.moflex')

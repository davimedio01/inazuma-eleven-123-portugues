"""vídeo ampliado 2x com IA (Real-ESRGAN, modelo de animação), só para o emulador.
python ia.py <caminho no archive> <qp> [s] -> video/ia/<nome>.moflex (480x640 em pé)"""
import subprocess,sys,os,shutil,time; from codifica import *
E=os.path.abspath('work/shared/herramientas/realesrgan/bin')+'/'; I=V+'ia/'
def filtro2(p,s): y=210 if '/pv_' in p else 206; return f"drawbox=0:{y*s}:{320*s}:{(240-y)*s}:black:fill,ass={ass(p)},transpose=1"
def quadros(p,s=2):
    a=I+'q/'+local(p)[:-7]+'/'; b=a[:-1]+f'_x{s}/'
    if os.path.exists(b+'fim'): return b
    for d in (a,b): shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    subprocess.run(['ffmpeg','-v','error','-y','-i',V+'jp/'+local(p),'-vf','transpose=2',a+'%05d.png'],check=True); n=len(os.listdir(a))
    subprocess.run([E+'realesrgan-ncnn-vulkan.exe','-i',a,'-o',b,'-m',E+'models','-n','realesr-animevideov3','-s',str(s),'-f','png'],check=True,capture_output=True)
    assert len(os.listdir(b))==n; open(b+'fim','w').write(str(n)); shutil.rmtree(a); return b
def faz(p,qp,s=2):
    b=quadros(p,s); raw=I+local(p)+'.yuv'; o=I+local(p); t=f'{240*s}x{320*s}'
    subprocess.run(['ffmpeg','-v','error','-y','-r','24','-i',b+'%05d.png','-vf',filtro2(p,s),'-pix_fmt','yuv420p','-f','rawvideo',raw],check=True)
    r=subprocess.run([ENC,'-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','yuv420p','-s:v',t,'-r','24','-i',raw,'-an','-c:v','mobiclip','-mobiclip','1','-moflex','1','-qp',str(qp),'-pix_fmt','yuv420p','-threads','1','-x264opts','mvrange=32','-f','moflex',o],capture_output=True,text=True)
    os.remove(raw); assert not r.returncode,r.stderr[-400:]; gira(o); return os.path.getsize(o)
if __name__=='__main__': t=time.time(); print(faz(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]) if sys.argv[3:] else 2),round(time.time()-t),'s')

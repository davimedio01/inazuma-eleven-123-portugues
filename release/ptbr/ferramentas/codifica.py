import subprocess,sys,os,time
from grava import *
ENC=os.path.abspath('work/shared/herramientas/media_tools/mobipeg-v2.1-x86-2026/ffmpeg.exe')
def gira(f,r=1):
    d=bytearray(open(f,'rb').read()); n=0; p=d.find(b'\x4c\x32')
    while p>=0:
        if d[p+14:p+16]==b'\x03\x0d': d[p+28]=(r<<4)|(d[p+28]&15); n+=1
        p=d.find(b'\x4c\x32',p+2)
    assert n; open(f,'wb').write(d); return n
def grava(p,qp,dest):
    raw=dest+'.yuv'; o=dest+'.tmp'
    subprocess.run(['ffmpeg','-v','error','-y','-i',V+'jp/'+local(p),'-vf',filtro(p),'-pix_fmt','yuv420p','-f','rawvideo',raw],check=True)
    nf=os.path.getsize(raw)//(240*320*3//2)
    r=subprocess.run([ENC,'-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','yuv420p','-s:v','240x320','-r','24','-i',raw,'-an','-c:v','mobiclip','-mobiclip','1','-moflex','1','-qp',str(qp),'-pix_fmt','yuv420p','-threads','1','-x264opts','mvrange=32','-f','moflex',o],capture_output=True,text=True)
    if r.returncode or not os.path.exists(o): os.remove(raw); raise SystemExit(f'{p} codigo {r.returncode} {r.stderr[-300:]}')
    gira(o); os.replace(o,dest)
    # PSNR contra o que devia ter sido gravado
    q=subprocess.run(['ffmpeg','-hide_banner','-i',dest,'-f','rawvideo','-pix_fmt','yuv420p','-s:v','240x320','-r','24','-i',raw,'-lavfi','[0:v]setpts=N/24/TB[a];[1:v]setpts=N/24/TB[b];[a][b]psnr','-f','null','-'],capture_output=True,text=True).stderr
    os.remove(raw); i=q.rfind('PSNR'); fr=q.rfind('frame='); 
    return nf,int(q[fr+6:].split()[0]),os.path.getsize(dest),q[i:i+75].strip()
if __name__=='__main__':
    p,qp=sys.argv[1:3]; t=time.time(); d=V+'teste/'; os.makedirs(d,exist_ok=True)
    print(p.split('/')[-1],'qp',qp,grava(p,qp,d+f'{qp}_'+local(p)),'orig',os.path.getsize(V+'jp/'+local(p)),round(time.time()-t),'s')

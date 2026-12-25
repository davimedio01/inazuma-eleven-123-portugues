import subprocess,os,sys,re,numpy as np; from PIL import Image,ImageDraw
V='work/shared/levantamento/video/pl/'
def lê(f):
    i=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split(',')[:2]; w,h=map(int,i)
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-an','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; return np.frombuffer(b,np.uint8)[:len(b)//(w*h*3)*w*h*3].reshape(-1,h,w,3)
def folha(so,out):
    N=[f[3:] for f in sorted(os.listdir(V)) if f.startswith('es_') and re.search(so,f)]; o=Image.new('RGB',(1920,250*len(N))); d=ImageDraw.Draw(o)
    for k,n in enumerate(N):
        a,b=lê(V+'jp_'+n),lê(V+'es_'+n); m=min(len(a),len(b)); print(n,a.shape,b.shape)
        df=np.array([np.abs(a[i,::3,::3].astype(int)-b[i,::3,::3]).mean() for i in range(m)]); r=[]; g=df.copy()
        for _ in range(3): i=int(g.argmax()); r.append(i); g[max(0,i-m//6):i+m//6]=-1
        d.text((2,250*k),f'{n} {m} quadros {sorted(r)} dif {df.max():.1f}',fill='yellow')
        for q,i in enumerate(sorted(r)):
            for z,v in enumerate((a,b)):
                im=Image.fromarray(v[i]); im=im.transpose(Image.ROTATE_90) if im.width<im.height else im; o.paste(im.resize((320,240)),((q*2+z)*320,250*k+10))
    o.save('work/shared/levantamento/'+out)
if __name__=='__main__': folha(sys.argv[1],sys.argv[2])

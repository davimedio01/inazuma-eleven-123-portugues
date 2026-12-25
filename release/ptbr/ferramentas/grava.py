# queima as legendas PT no video japones -> yuv420p em pe (240x320), pronto para o codificador
import json,subprocess,sys,os
L='work/shared/levantamento/'; V=L+'video/'
PT=json.load(open(L+'leg/pt.json',encoding='utf8'))
CAB='''[Script Info]
ScriptType: v4.00+
PlayResX: 320
PlayResY: 240
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: D,Arial,15,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,1,0,2,2,2,13,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
def t(s): c=round(s/30*100); return f'{c//360000}:{c//6000%60:02d}:{c//100%60:02d}.{c%100:02d}'
def local(p):
    a,b=p.split('/',1); return a.replace('inazuma','ie')+('_b' if 'blizzard' in b else '')+'-'+os.path.basename(b)
def ass(p):
    os.makedirs(V+'ass',exist_ok=True); f=V+'ass/'+local(p)[:-7]+'.ass'
    open(f,'w',encoding='utf8').write(CAB+''.join(f'Dialogue: 0,{t(a)},{t(b)},D,,0,0,0,,{x}\n' for a,b,x in PT[p])); return f
def filtro(p,volta=True):
    y=210 if '/pv_' in p else 206
    return f"transpose=2,drawbox=0:{y}:320:{240-y}:black:fill,ass={ass(p)}"+(",transpose=1" if volta else "")
if __name__=='__main__':
    p=sys.argv[1]
    subprocess.run(['ffmpeg','-v','error','-y','-i',V+'jp/'+local(p),'-vf',filtro(p,False),'-c:v','libx264','-crf','14','-pix_fmt','yuv420p',V+'prev_'+local(p)[:-7]+'.mp4'],check=True)

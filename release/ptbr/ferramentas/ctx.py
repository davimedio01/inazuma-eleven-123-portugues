"""decodifica/codifica CTPK de qualquer formato usado nos menus (acrescenta ETC1 puro, formato 12, ao ctpk do kit)"""
from ie123kit.nucleo.graficos import ctpk
from ie123kit.nucleo.graficos.ctpk import metadata
from PIL import Image
import texture2ddecoder as td, etcpak
def _bl(w,h): return [(x+dx,y+dy) for y in range(0,h,8) for x in range(0,w,8) for dx,dy in((0,0),(4,0),(0,4),(4,4))]
def decode(b):
    _,w,h,f,o,s=metadata(b)
    if f!=12: return ctpk.decode(b).convert('RGBA')
    im=Image.new('RGBA',(w,h))
    for i,(x,y) in enumerate(_bl(w,h)): im.paste(Image.frombytes('RGBA',(4,4),td.decode_etc1(b[o+8*i:o+8*i+8][::-1],4,4),'raw','BGRA'),(x,y))
    return im
def encode(b,im):
    _,w,h,f,o,s=metadata(b)
    if f!=12: return ctpk.encode(b,im)
    a=decode(b); r=bytearray(b)
    for i,(x,y) in enumerate(_bl(w,h)):
        q=im.crop((x,y,x+4,y+4)).convert('RGBA')
        if q.tobytes()!=a.crop((x,y,x+4,y+4)).tobytes(): r[o+8*i:o+8*i+8]=etcpak.compress_etc1_rgb(q.tobytes(),4,4)[::-1]
    return bytes(r)

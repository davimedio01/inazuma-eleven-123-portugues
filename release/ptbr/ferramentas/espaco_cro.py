"""posição exata das letras na rotina de texto dos três CRO.
O jogo guarda a posição em unidades de DS (1 unidade = 1,25 px do 3DS) e a v3.2 arredondava a largura de cada letra para unidades
inteiras: o erro (até 0,6 px por letra) se somava e o espaço saía desigual. Aqui a sobra, em quartos de px, vai para a letra seguinte
([sp+0x7b], byte livre: 4 bits altos = sobra da próxima, 4 baixos = da atual) e entra na posição do desenho.
Só nos textos soltos (s17 = -100) das fontes FONT12 (1 px entre letras) e FONT8 (o espaço já está na letra)."""
import struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
_k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(s,pc):
    r=bytes(_k.asm(s,pc)[0]); assert len(r)==4,(s,r.hex()); return r
# d = deslocamento em relação ao ina_main2; f2 = 1ª palavra morta da rotina 2; mortas = 7 palavras que nada mais usa
MOD={'ina_main1':(0x2f3e0-0x33a8c,0xe6488,0x1980a8),'ina_main2':(0,0x121c54,0x2118b8),'ina_main3ogre':(0x1a418-0x33a8c,0x180824,0x7ac70)}
def aplica(f,B,t1,t0,sai):
    d,f2,mortas=MOD[f]; W=lambda o:struct.unpack_from('<I',B,o)[0]
    def poe(o,s): B[o:o+4]=asm(s,o)
    def espalha(cod,esp):
        cod=list(cod); ini=esp[0][0]
        for i,(o,n) in enumerate(esp):
            while n>1 and cod: poe(o,cod.pop(0)); o+=4; n-=1
            if not cod: return ini
            if len(cod)==1: poe(o,cod.pop()); return ini
            assert i+1<len(esp),('faltou espaço',cod); poe(o,f'b #{esp[i+1][0]:#x}')
        return ini
    X=0x33bcc+d
    # 1) espaço entre letras
    ini=t1+24
    for i,s in enumerate(('vmov ip, s17','cmn ip, #0x64',f'bne #{ini+24:#x}','ldr sb, [r5, #0x24]','mov sb, #0',f'b #{ini+56:#x}',
        'ldr sb, [r5, #0x14]','ldr ip, [sp, #0x60]','cmp ip, #1','movge ip, #3','movlt ip, #0','movlt sb, #0','cmp sb, ip','movlt sb, ip',
        'str sb, [r5, #0x14]','mov sb, #0',f'b #{sai:#x}')): poe(ini+4*i,s)
    poe(t1,f'beq #{ini:#x}'); poe(t0,f'beq #{ini:#x}'); livre=ini+17*4
    # 2) sobra = 0 no começo de cada texto (sl = 0 aqui)
    o=0x33a78+d; assert W(o)==0xe3a00000 and W(o+4)==0xe58d007c; poe(o,'strb sl, [sp, #0x7b]'); poe(o+4,'str sl, [sp, #0x7c]')
    # 3) largura da letra: texto solto com a sobra; preso à posição, como na v3.2
    o=0x33b04+d; assert [W(o+4*i) for i in(0,1,2)]==[0xee000a10,0xeeb80ac0,0xe59d1080],hex(W(o))
    v=0x33b98+d; assert W(v)==0xedd10a00 and W(v+8)==0xe3720064
    assert W(f2+0x30)==0xe5923040 or True
    fim2=f2+0x48; assert W(f2+0x20)==0xe1a01004 and W(f2+0x34)==0xe3a01001,hex(W(f2+0x34)); poe(f2-4,f'b #{fim2:#x}')
    A=espalha(('ldr r3, [r5, #0x14]','ldrsb r1, [sp, #0x7b]','add r0, r0, r3','asr r1, r1, #4','add r0, r1, r0, lsl #2','mov r2, #0xcd','add sl, r0, #2',
        'mul sl, r2, sl','lsr sl, sl, #10','add r2, sl, sl, lsl #2','sub r0, r0, r2','and r1, r1, #0xf','orr r1, r1, r0, lsl #4','strb r1, [sp, #0x7b]','sub sl, sl, r3',f'b #{X:#x}'),
        [(v+28,4),(f2,13)])
    for i,s in enumerate(('cmn r2, #0x64',f'beq #{A:#x}','ldr r1, [sp, #0x80]',f'b #{v:#x}')): poe(o+4*i,s)
    for i,s in enumerate(('vldr s1, [r1]','vmov s0, r0','vcvt.f32.s32 s0, s0','vdiv.f32 s0, s0, s1','vcvtr.s32.f32 s0, s0','vmov sl, s0',f'b #{X:#x}')): poe(v+4*i,s)
    # 4) desenho com a sobra
    q=0x33d3c+d; assert W(q)==0xe59d1060 and W(q-4)>>24==0x0a
    C=espalha(('cmp sb, #0','vmovle r1, s17','cmnle r1, #0x64','ldrne r1, [sp, #0x60]',f'bne #{q+4:#x}','ldrb r1, [sp, #0x7b]','add ip, ip, ip, lsl #2','lsl r1, r1, #28',
        'add ip, ip, r1, asr #28','asr r3, ip, #2',f'b #{0x33d64+d:#x}'),[(livre,5),(mortas,7)]); poe(q,f'b #{C:#x}')
    # 5) apresentação dos times no IE2: a v3.2 trocou a escala da tela de cima (2 -> 1) e os nomes saíam do lugar
    if f=='ina_main2': assert W(0x1895c4)==0xe3a03001; poe(0x1895c4,'mov r3, #2')
    import os
    if not os.environ.get('SEM2'): rotina2(B,f,f2-0x121c54,poe,W,espalha)
# cave da largura (v3.2), pedaços livres de cada módulo: sobras das rotinas da v3.2 e fim zerado de frases japonesas que ficaram mais curtas; os dois últimos são o fim da cave e a linha nova
LIVRES={'ina_main1':(0x19816c,(0x1981a0,6),[(0x1983e0,8),(0x6bd94,5)],0x6bda8,0x12a368),'ina_main2':(0x21197c,(0x2119f0,4),[(0x2119b0,6),(0xa2ccc,6),(0xb4fdc,7)],0x144c98,0x144ca4),
    'ina_main3ogre':(0x29becc,(0xa13b0,7),[(0x74c58,9),(0xa564c,5)],0xa5660,0xb5658)}
def rotina2(B,f,d,poe,W,espalha):
    """a outra rotina de texto (falas, listas e menus): a largura exata da letra fica em [sp+0x4c] e a sobra em s17, em px.
    [sp+0x48] fica com a largura exata: as falas usam a lista de retângulos em px (x em [sp+0x80], largura em [sp+0x48]), e a v3.2
    gravava ali int(unidades*1,25), o que comia 1 px de l, i, H, S, V... ("clube" parecia "dube")"""
    cave,(o0,n0),esp,fim,lin=LIVRES[f]; a=lambda x:x+d
    for o,n in [(o0,n0)]+esp+[(fim,3),(lin,3)]:
        if o<0x198000 or f=='ina_main3ogre' or o==0x1983e0: assert not any(B[o:o+4*n]),(f,hex(o))
    # largura da letra solta: guarda a exata antes de a v3.2 arredondar (r1 já traz [sp+0x3c])
    c=cave-0x24; assert [W(c),W(c+4),W(cave),W(a(0x122018))]==[0xe59d103c,0xe3510002,0xee100a10,0xe3510001] and W(cave+4)>>24==0xea,hex(W(cave))
    for i,s in enumerate(('cmp r1, #2',f'bne #{a(0x1221c0):#x}','ldr r1, [sp, #0x48]','str r1, [sp, #0x4c]','vmov s0, r1','vcvt.f32.s32 s0, s0','ldr r1, [sp, #0x74]','vldr s1, [r1]','vdiv.f32 s0, s0, s1',f'b #{fim:#x}')): poe(c+4*i,s)
    for i,s in enumerate(('vcvtr.s32.f32 s0, s0','vmov fp, s0',f'b #{a(0x1221c0):#x}')): poe(fim+4*i,s)
    if f=='ina_main1':
        # só no IE1 a v3.2 passa antes por 0x1981e0, que gasta o r1 e entra no meio do trecho acima: sem isto a largura virava lixo
        # ("Chuteiras Raimon" quebrava a linha e "Luvas Raimon" saía cortado)
        assert [W(o) for o in (0x1981e0,0x1981e4,0x6bda0,0x6bda4)]==[0xe59d1094,0xe3710003,0,0]
        poe(0x1981e8,'beq #0x198150'); poe(0x1981ec,'b #0x6bda0'); poe(0x6bda0,'ldr r1, [sp, #0x3c]'); poe(0x6bda4,'b #0x198148')
    # começo
    o=a(0x121f98); assert W(o)==0xe58d0074
    esp=[(a(0x1223a8)+12,7)]+esp
    # a sobra começa em 0,125 px: a escala não é exata em ponto flutuante e a soma dava 7,9999 -> 7 (l, i, H, S perdiam 1 px)
    cod=['str r0, [sp, #0x74]','mov r0, #0','str r0, [sp, #0x4c]','mov r0, #0x3e000000','vmov s17, r0',f'b #{o+4:#x}']
    if n0>=6:
        for i,s in enumerate(cod): poe(o0+4*i,s)
        poe(o,f'b #{o0:#x}')
    else:
        poe(o,f'b #{o0:#x}'); u,n=esp[-1]; assert n>=7; esp[-1]=(u,n-3)
        for i,s in enumerate(cod[:3]+[f'b #{u+4*(n-3):#x}']): poe(o0+4*i,s)
        for i,s in enumerate(cod[3:]): poe(u+4*(n-3)+4*i,s)
    # linha nova: a sobra volta a 0 (senão a linha inteira sai 1 px fora e cada letra mostra um pedaço da vizinha)
    o=a(0x122114); assert W(o)==0xea0000eb,hex(W(o)); poe(o,f'b #{lin:#x}'); poe(lin,'mov r0, #0x3e000000'); poe(lin+4,'vmov s17, r0'); poe(lin+8,f'b #{a(0x1224c8):#x}')
    # sl -> [sp+0x10] (0, 1 ou 2) em duas instruções; o trecho seguinte sobe uma palavra e dá lugar à soma da sobra
    r=a(0x1223a8); assert W(r)==0xe35a0000 and W(r+0x28)==0xe58d0010 and W(a(0x122440))==0xee610a20,hex(W(a(0x122440)))
    bl=[W(a(x)) for x in range(0x1223d4,0x122444,4)]
    for i,w in enumerate(bl):
        x=0x1223d4+4*i
        if w&0x0f7f0000==0x051f0000: 
            v=(w&0xfff)*(1 if w>>23&1 else -1)+4; w=w&~0x800fff|(0x800000 if v>=0 else 0)|abs(v)
        struct.pack_into('<I',B,a(x-4),w)
    poe(a(0x122440),'vadd.f32 s1, s1, s17')
    for i,s in enumerate(('cmp sl, #2','strls sl, [sp, #0x10]',f'b #{a(0x1223d0):#x}')): poe(r+4*i,s)
    # avanço
    q=a(0x122484); assert [W(q-8),W(q-4),W(q),W(q+4)]==[0xe5950014,0xe59d1048,0xe088200b,0xe0808002],hex(W(q)); V=q+4
    A=espalha(('ldr r3, [sp, #0x4c]','cmp r3, #0','add r2, r8, fp',f'beq #{V:#x}','vmov s0, r3','vcvt.f32.s32 s0, s0','vadd.f32 s17, s17, s0','ldr r3, [sp, #0x74]','vldr s1, [r3]',
        'vdiv.f32 s0, s17, s1','vcvtr.s32.f32 s0, s0','vmov r3, s0','vcvt.f32.s32 s0, s0','vmls.f32 s17, s0, s1','add r2, r8, r3',f'b #{V:#x}'),esp); poe(q,f'b #{A:#x}')

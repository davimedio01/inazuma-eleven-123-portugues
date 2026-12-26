import sys,struct
import espaco_cro
from ligas import *
from cro_solto import *
def texto(E,q):
    """o trecho em q é texto? (só bytes de Shift-JIS válidos)"""
    p=q
    while E[p]:
        if 0x81<=E[p]<=0x9f or 0xe0<=E[p]<=0xfc:
            if not(0x40<=E[p+1]<=0xfc) or E[p+1]==0x7f: return False
            p+=2
        elif 0x20<=E[p]<=0x7e or E[p] in(10,13): p+=1
        else: return False
    return True
def cola(E,B,offs):
    """listas de menu: textos seguidos separados por um só zero, sem referência própria (o jogo anda de zero em zero).
    E = módulo da v3.2, B = traduzido (bytearray); junta de novo os textos que ficaram mais curtos"""
    R=set(refs(E).values()); feito=set(); n=0
    seguinte=lambda o:o not in R and E[o-1]==0 and E[o-2]!=0
    for o in sorted(offs):
        if o in feito or not seguinte(o): continue
        ini=o
        while seguinte(ini):
            p=E.rindex(b'\0',0,ini-1)+1
            if not texto(E,p): break
            ini=p
        M=[]; q=ini
        while True:
            M.append(q); feito.add(q); f=E.index(b'\0',q); q=f+1
            if E[q]==0 or q in R or q-ini>400 or not texto(E,q): break   # dados colados na lista (cor FF 7F) não andam junto
        if all(m%4==0 for m in M): continue
        fim=E.index(b'\0',M[-1])+1
        while E[fim]==0 and fim not in R: fim+=1
        T=[z(bytes(B),m) for m in M]
        for c,l in (('Inventar.','Inventário'),('Enredo','História'),('Partid.','Partidinha')):   # abreviado só porque a palavra não cabia no lugar dela; na lista junta cabe
            U=[enc(estreito(l)) if t==enc(estreito(c)) else t for t in T]
            if sum(len(t)+1 for t in U)<=fim-ini: T=U
        novo=b''.join(t+b'\0' for t in T); assert len(novo)<=fim-ini,(hex(ini),len(novo),fim-ini)
        if B[ini:fim]!=novo.ljust(fim-ini,b'\0'): n+=1; print('lista',hex(ini),[raw(x) for x in novo.split(b'\0')[:-1]])
        B[ini:fim]=novo.ljust(fim-ini,b'\0')
    return n
def monta(f,lig,log):
    A,B=pega(f); B=bytearray(B); info={}
    for v,c,c2,js,j,e,n,m,s in bons(f): info[v]=(min(c,c2) if c2>=0 else c,n,m if v in js else None,s)
    for a,c,n,m,j,e,s in soltos(f): info.setdefault(a,(c,n,m,s))
    refs_=sorted({v for v in refs(bytes(B)).values() if 0<v<len(B)})
    import bisect
    for l in open(L+f'leg/cro/{f}.txt',encoding='utf8').read().split('\n'):
        if not l.strip(): continue
        o,t=l.split(' ',1); o=int(o,16); t=t.replace('¬','\n').replace('　',' ')
        if o in info: c,n,m,s=info[o]
        else:
            fim=B.index(b'\0',o); s=bytes(B[o:fim]); n=len(s); m=None; p=bisect.bisect_right(refs_,o); lim=refs_[p] if p<len(refs_) else len(B)
            while B[fim]==0 and fim<lim: fim+=1
            c=fim-o-1
        c=min(c,(max(n,m or 0)|3)) if (o%4==0 and (o+c+1)%4==0) else c
        pac=not(o%4==0 and (o+c+1)%4==0)
        x=re.sub(rb'%\d*[sd]',b'',s); asc=len(re.findall(rb'(?<![\x81-\x9f\xe0-\xef])[A-Za-z]',x)); lar=len(re.findall(rb'\x82[\x60-\x9a]|[\x88-\x9f\xe0-\xef][\x40-\xfc]',x))
        if f=='ina_main1' and o==0x1a3e8c:   # "Qual espaço?": o jogo desenha com as letras coladas; um espaço estreito entre elas resolve
            q=enc(estreito(' '.join(t))); assert len(q)<=30 and not any(B[o+14:o+32]); B[o:o+31]=q.ljust(31,b'\0'); continue
        if asc>lar:
            q=enc(estreito(t.replace('\n','\\n')).replace('\\n','\n')); q=q if len(q)<=c else None
        else: q=lig.cabe(t,n if pac and n==m else c)
        if q is None and f!='ina_main1':   # estes dois módulos já misturam letra estreita e larga
            q=enc(estreito(t.replace('\n','\\n')).replace('\\n','\n')); q=q if len(q)<=(n if pac and n==m else c) else None; asc=lar+1
        if q is None: log.append((hex(o),t,c,n,m)); continue
        if pac and n==m and asc<=lar: q+=b'\x81\x40'*((n-len(q))//2)+b' '*((n-len(q))%2)
        assert len(q)<=c and not any(B[o+n:o+c+1]),(hex(o),t)
        B[o:o+c+1]=q+bytes(c+1-len(q))
    cola(pega(f)[1],B,[int(l.split(' ',1)[0],16) for l in open(L+f'leg/cro/{f}.txt',encoding='utf8').read().split('\n') if l.strip()])
    if f=='ina_main2':
        # sem a marca -4 da v3.2, a FONT12 saía com 15 px por letra (perfil, itens, golpes). Agora sai proporcional,
        # como no main1 e no main3ogre, com 1 px entre letras (3 na tela de cima, onde o próprio jogo desconta 2; [r5+0x14] é restaurado na saída da função)
        c=bytes.fromhex('60c09de5'+'01005ce3'+'03c0a003'+'01c0a013'+'14c085e5'+'0b0000ea')
        assert B[0x33688:0x3369c].hex()=='60c09de501005ce3389096a50d0000aa34c09de5',B[0x33688:0x3369c].hex(); B[0x33688:0x336a0]=c
    # letra pequena (FONT8) sempre proporcional, e FONT12 com pelo menos 1 px entre letras (3 em cima): nomes longos deixam de
    # sair cortados ou com letras soltas nas chapas (64 px) e "ol"/"ri" deixam de se colar
    t1,t0,fixo,sai={'ina_main1':(0x2ef98,0x2efa0,0x2efdc,0x2f024),'ina_main2':(0x33644,0x3364c,0x33688,0x336d0),'ina_main3ogre':(0x19fd0,0x19fd8,0x1a014,0x1a05c)}.get(f,(0,0,0,0))
    if t1:
        w=lambda *h:b''.join(struct.pack('<I',x) for x in h); pulo=lambda de,p,c:c|((p-de-8)>>2&0xffffff)
        assert B[t1:t1+4][3]==0x0a and B[t0:t0+4][3]==0x0a
        # espaço entre letras: 3 nos textos soltos da tela de cima (o jogo desconta 2), 1 nos outros, 0 nos nomes das chapas (s17 = onde parou
        # o texto anterior; -100 = texto solto, senão é o nome logo depois do número, numa posição que o jogo já estica 25%)
        assert bytes.fromhex('008adced') in bytes(B[t1-48:t1])
        g=B.find(bytes.fromhex('fc96d2e1')); assert t1-60<g<t1 and B.count(bytes.fromhex('fc96d2e1'))==1   # largura fixa que o jogo impõe nas chapas da partida (8 px por letra, cabiam 6 letras)
        B[g:g+4]=w(0xe3a09000)
    # a v3.2 tratava como japonês (largura fixa) todo texto com algum código >= 0x88, que é onde moram os pares de letras e os acentos:
    # etiquetas de nome saíam "S h ishi d o". Não sobra japonês: sempre proporcional (o jogo 3 já era assim)
    for o,v,h in {'ina_main1':((0x1980a0,0xe4d13001,0xe3a01000),(0x1980a4,0xe3530088,0xe12fff1e),(0x1981f0,0xe3510088,0xe3a01000)),
                  # painel de cima da partida ("Condição de vitória"): a v3.2 ligou aqui a posição absoluta e cada letra andava quase o dobro
                  'ina_main2':((0x2118b0,0xe4d13001,0xe3a01000),(0x2118b4,0xe3530088,0xe12fff1e),(0x211a84,0xe3510088,0xe3a01000),(0x17b8bc,0xe5817000,0xe5813000))}.get(f,()):
        assert B[o:o+4]==struct.pack('<I',v),(f,hex(o)); B[o:o+4]=struct.pack('<I',h)
    # avisos ("Adicione o novo jogador.") e listas que pediam largura fixa por letra, feita para japonês: agora proporcional
    for o,v,h in {'ina_main2':((0xc9910,'strh sb, [r0, #0x6c]','strh sl, [r0, #0x6c]'),(0x1d94a0,'strhgt r4, [r0, #0x6c]','nop')),'ina_main3ogre':((0x2391e4,'strh r4, [r0, #0x6c]','nop'),)}.get(f,()):
        assert B[o:o+4]==espaco_cro.asm(v,o),(f,hex(o)); B[o:o+4]=espaco_cro.asm(h,o)
    # letra estreita no IE1: a v3.2 usava uma tabela de larguras inteiras (0x198290) feita para outra fonte, e "Jogadores" saía colado; agora vale a largura da letra
    if f=='ina_main1':
        for o,v,h in ((0x198214,0x28bd8004,'nop'),(0x198228,None,'nop')):
            if v: assert struct.unpack_from('<I',B,o)[0]==v,hex(struct.unpack_from('<I',B,o)[0])
            else: assert B[o:o+4]==espaco_cro.asm('ldrblo r0, [ip, r1]',o)
            B[o:o+4]=espaco_cro.asm(h,o)
    # nome completo centralizado no IE1: a rotina da v3.2 regravava em cada letra a altura da primeira junto com o número da fonte (4 bits de
    # cima do mesmo campo). A altura já está certa, então não se regrava (suspeito do travamento dos menus no 3DS, em docs/LICOES.md)
    if f=='ina_main1':
        assert B[0x198e70:0x198e78]==bytes.fromhex('08109de5ba10cae1'); B[0x198e74:0x198e78]=espaco_cro.asm('nop',0)
    # Recordes no IE3: a v3.2 alargou os textos da tela (de 128 para 152 pontos, que ocupam 256) e eles deixaram de caber na memória reservada.
    # Sem espaço o jogo lê o endereço 0 e trava no 3DS. Faltavam 24 KB: a reserva passa de 48 para 96 KB, no pedido e no limite
    if f=='ina_main3ogre':
        for a,v,n in ((0x197004,'0319a0e3','0619a0e3'),(0x1848a8,'03c963e2','06c963e2')):
            assert B[a:a+4]==bytes.fromhex(v); B[a:a+4]=bytes.fromhex(n)
    if t1: espaco_cro.aplica(f,B,t1,t0,sai)
    return bytes(B)
if __name__=='__main__':
    ft={n:bytearray(open(f'work/shared/teste_pt/font/{n}.bcfnt','rb').read()) for n in ('FONT12','FONT12T','FONT8')}
    lg=Ligas(ft); log=[]; print('livres',len(lg.livres)); r=monta(sys.argv[1],lg,log); print('grupos',len(lg.cod),list(lg.cod)[:60])
    for x in log: print(*x)

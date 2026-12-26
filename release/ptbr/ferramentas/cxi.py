"""CXI decifrado só para teste local no emulador: base + arquivos trocados"""
import struct,os,sys,hashlib
def h(p,n):
    v=p^123456789
    for i in range(0,len(n),2): v=((v>>5)|(v<<27))&0xffffffff; v^=n[i]|(n[i+1]<<8)
    return v
def pr(n):
    if n<3: return 3
    if n<19: return n|1
    while any(n%k==0 for k in (2,3,5,7,11,13,17)): n+=1
    return n
def arvore(raizes):
    """funde diretórios; os últimos têm prioridade. {caminho: arquivo real}"""
    f={}
    for r in raizes:
        for d,_,a in os.walk(r):
            for x in a: f[os.path.relpath(os.path.join(d,x),r).replace(os.sep,'/')]=os.path.join(d,x)
    return f
def romfs(out,f):
    dirs=['']; filhos={'':[]}; arqs={'':[]}
    for p in sorted(f):
        ps=p.split('/'); a=''
        for x in ps[:-1]:
            b=(a+'/'+x).strip('/')
            if b not in filhos: filhos[b]=[]; arqs[b]=[]; filhos[a].append(b); 
            a=b
        arqs[a].append(p)
    ordem=['']
    for d in ordem: ordem.extend(filhos[d])
    pad4=lambda n:(n+3)&~3; U=lambda s:s.encode('utf-16le')
    dof={};o=0
    for d in ordem: dof[d]=o; o+=0x18+pad4(len(U(d.split('/')[-1])))
    dl=o; fof={};o=0;off=0;ordf=[a for d in ordem for a in arqs[d]]; fd={}
    for a in ordf: fof[a]=o; o+=0x20+pad4(len(U(a.split('/')[-1]))); off=(off+15)&~15; fd[a]=(off,os.path.getsize(f[a])); off+=fd[a][1]
    fl=o; N=0xffffffff; nd,nf=pr(len(ordem)),pr(len(ordf)); HD,HF=[N]*nd,[N]*nf
    DM=bytearray(); FM=bytearray(); pai=lambda d:d.rsplit('/',1)[0] if '/' in d else ''
    for d in ordem:
        n=U(d.split('/')[-1]); P=pai(d); s=filhos[P] if d else []; i=s.index(d) if d else 0
        k=h(dof[P],n)%nd; 
        DM+=struct.pack('<6I',dof[P],dof[s[i+1]] if i+1<len(s) else N,dof[filhos[d][0]] if filhos[d] else N,fof[arqs[d][0]] if arqs[d] else N,HD[k],len(n))+n+bytes(-len(n)%4); HD[k]=dof[d]
    for a in ordf:
        n=U(a.split('/')[-1]); P=pai(a); s=arqs[P]; i=s.index(a); k=h(dof[P],n)%nf
        FM+=struct.pack('<IIQQII',dof[P],fof[s[i+1]] if i+1<len(s) else N,fd[a][0],fd[a][1],HF[k],len(n))+n+bytes(-len(n)%4); HF[k]=fof[a]
    a1=0x28;a2=a1+4*nd;a3=a2+len(DM);a4=a3+4*nf; ini=(a4+len(FM)+15)&~15; b=out.tell()
    l3=ini+off
    iv=b'IVFC'+struct.pack('<III',0x10000,0x20,0)+struct.pack('<QQII',0,0,12,0)*2+struct.pack('<QQII',0,l3,12,0)+struct.pack('<II',0x5c,0)
    out.write(iv+bytes(0x1000-len(iv)))
    out.write(struct.pack('<10I',0x28,a1,4*nd,a2,len(DM),a3,4*nf,a4,len(FM),ini)+struct.pack(f'<{nd}I',*HD)+DM+struct.pack(f'<{nf}I',*HF)+FM); out.write(bytes(b+0x1000+ini-out.tell()))
    for a in ordf:
        out.write(bytes(b+0x1000+ini+fd[a][0]-out.tell()))
        with open(f[a],'rb') as i:
            while (c:=i.read(1<<24)): out.write(c)
    return out.tell()-b
IPS='release/ptbr/code.ips'   # proteção contra número de fonte inválido (docs/LICOES.md)
def ips(b,p):
    """aplica um remendo IPS simples, sem trechos repetidos"""
    b=bytearray(b); assert p[:5]==b'PATCH' and p[-3:]==b'EOF'; o=5
    while o<len(p)-3:
        a,n=int.from_bytes(p[o:o+3],'big'),int.from_bytes(p[o+3:o+5],'big'); assert n; b[a:a+n]=p[o+5:o+5+n]; o+=5+n
    return bytes(b)
def exefs(d):
    B={'.code':'code.bin','banner':'banner.bin','icon':'icon.bin'}; c=[(n,open(d+'/'+x,'rb').read()) for n,x in B.items()]
    if os.path.exists(IPS): c[0]=(c[0][0],ips(c[0][1],open(IPS,'rb').read()))
    H=b'';D=b'';hs=[]
    for n,x in c: H+=n.encode().ljust(8,b'\0')+struct.pack('<II',len(D),len(x)); D+=x+bytes(-len(x)%512); hs.append(hashlib.sha256(x).digest())
    return H.ljust(0x100,b'\0')+b''.join(reversed(hs)).rjust(0x100,b'\0')+D
def cxi(saida,base,mods,tid=0x00040000000BB800):
    ex=bytearray(open(base+'/exheader.bin','rb').read()); ex[0xd]&=0xfe
    E=exefs(base+'/exefs')
    with open(saida,'w+b') as o:
        o.write(bytes(0x200)+bytes(ex)+E); o.write(bytes(-o.tell()%0x1000)); r=o.tell(); n=romfs(o,arvore([base+'/romfs']+mods)); o.write(bytes(-o.tell()%512)); t=o.tell()
        H=bytearray(0x200); H[0x100:0x104]=b'NCCH'; struct.pack_into('<IQHHIQ',H,0x104,t//512,tid,0x3000,2,0,tid); H[0x150:0x15a]=b'CTR-P-AETJ'
        H[0x160:0x180]=hashlib.sha256(ex[:0x400]).digest(); struct.pack_into('<I',H,0x180,0x400); H[0x18c]=1; H[0x18d]=3; H[0x18f]=4
        struct.pack_into('<IIII',H,0x1a0,5,len(E)//512,1,0); struct.pack_into('<IIII',H,0x1b0,r//512,(t-r)//512,1,0); o.seek(0); o.write(H)
    return t
if __name__=='__main__': print(cxi(sys.argv[1],sys.argv[2],sys.argv[3:]))

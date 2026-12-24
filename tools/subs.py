"""subs.py: text/subs*.txt -> exe with the subtitle engine (build/files/SLPS_*). cue lines: 'start end|line / line' (seconds), '#MOVIE' headers"""
import struct,sys,re,glob,os,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
from iso import Disc
W=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))).replace('\\','/')+'/'; B=0x80010000; BLOB0=0x800b40a8
FT=ImageFont.truetype('C:/Windows/Fonts/tahoma.ttf',13); GH=14
def glyphs():
    ws,gs=[],[]
    for c in range(32,128):
        ch=chr(c) if c<127 else 'O'; rows=[0]*GH
        im=Image.new('1',(24,20)); D=ImageDraw.Draw(im); D.fontmode='1'; D.text((3,0),ch,font=FT,fill=1); bb=im.getbbox(); w=round(FT.getlength(ch))
        if bb:
            assert bb[0]>=2 and bb[1]>=2 and bb[3]<=GH+2,(ch,bb); off=min(3,bb[0]); w=max(w+(bb[0]<3),bb[2]-off+1)
            for y in range(GH):
                for x in range(16):
                    if im.getpixel((x+off,y+2)): rows[y]|=0x8000>>x
        ws.append(w); gs+=rows
    return ws,gs
GWT,GBT=glyphs(); MAXW=304
def width(s): return sum(GWT[ord(c)-32] for c in s)
ST=str.maketrans({'’':"'",'‘':"'",'“':'"','”':'"','…':'...','—':'--','–':'-','é':'e','ō':'o','ū':'u'})
def wrap(t):
    if ' / ' in t: return t.split(' / ')
    if width(t)<=MAXW: return [t]
    ws=t.split(' '); best=None
    for i in range(1,len(ws)):
        a,b=' '.join(ws[:i]),' '.join(ws[i:]); m=max(width(a),width(b))
        if best is None or m<best[0]: best=(m,a,b)
    return [best[1],best[2]]
def load():
    S={}; k=None; errs=[]; dur={}
    for fn in sorted(glob.glob(W+'text/subs*.txt')):
        for ln,l in enumerate(open(fn,encoding='utf8'),1):
            l=l.rstrip()
            if not l or l[0]==';': continue
            if l[0]=='#': k=l[1:].split()[0]; assert k not in S,(fn,k); S[k]=[]; continue
            m=re.match(r'(\d+(?:\.\d+)?) (\d+(?:\.\d+)?)\|(.+)$',l)
            if not m: errs.append((fn,ln,l)); continue
            a,b,t=float(m[1]),float(m[2]),m[3].translate(ST); L=wrap(t)
            if len(L)>2 or max(map(width,L))>MAXW+4: errs.append((os.path.basename(fn),ln,'wide',[width(x) for x in L],l))
            S[k].append([a,b,'\n'.join(L)])
    fast=[]
    for k,c in S.items():
        c.sort(key=lambda x:x[0])
        for x,y in zip(c,c[1:]+[[9999,0,'']]):
            need=x[0]+max(.9,.35+len(x[2])/19); x[1]=min(y[0]-.07 if y[0]<9999 else 9999,max(x[1]+.25,need))
            if len(x[2])/max(.1,x[1]-x[0])>21: fast.append((k,round(x[0],1),round(x[1]-x[0],1),x[2].replace('\n',' / ')))
    return S,errs,fast
def bpe(ts):
    seqs=[list(t.encode('ascii')) for t in ts]; P=[]
    for t in range(128,256):
        c=collections.Counter()
        for s in seqs: c.update(zip(s,s[1:]))
        if not c: break
        (a,b),n=c.most_common(1)[0]
        if n<3: break
        P.append((a,b))
        for i,s in enumerate(seqs):
            o=[];j=0
            while j<len(s):
                if j+1<len(s) and s[j]==a and s[j+1]==b: o.append(t); j+=2
                else: o.append(s[j]); j+=1
            seqs[i]=o
    return [bytes(s) for s in seqs],bytes(x for p in P for x in p).ljust(256,b'?')
def movies():
    """name -> list of (LOC as stored in memory, sector count), one per disc"""
    r=collections.defaultdict(list); bcd=lambda v:v//10<<4|v%10
    for n in (1,2,3):
        for p,(a,z,d) in Disc(n).files.items():
            if p.endswith('.STR'): q=a+150; r[p.split('/')[-1][:-4]].append((bcd(q//4500)|bcd(q//75%60)<<8|bcd(q%75)<<16,(z+2047)//2048))
    return r
def make():
    from mipscc import build as cc
    S,errs,fast=load(); M=movies(); hm=1
    while 1:
        H={k:[(q^q>>10^z*hm)&0xffff for q,z in v] for k,v in M.items()}; al=[x for v in H.values() for x in v]
        if len(set(al))==len(al) and 0 not in al: break
        hm+=2
    texts=sorted({t for c in S.values() for _,_,t in c}); cod,pair=bpe(texts); T=dict(zip(texts,cod)); keys=[]
    # Our data lives in the never-used ends of the game's two 40960-byte drawing buffers (heaviest scene uses ~15.9K of each),
    # so the game keeps every byte of its own heap (MGAME1 on disc 2 needs it all).
    TS=0x2e00; TA=[0x80098888-TS,0x800a2888-TS]; mem=[bytearray(),bytearray()]; ch={}
    for k in S:
        if not S[k]: continue
        q=bytearray()
        for s,e,t in S[k]:
            a=max(1,round(s*15)+1); n=max(1,min(255,round((e-s)*15/2))); q+=struct.pack('<HB',a,n)+T[t]+b'\0'
        ch[k]=bytes(q+b'\xff\xff')
    for k in sorted(ch,key=lambda k:(-len(ch[k]),k)):
        i=0 if len(mem[0])+len(ch[k])<=TS else 1; o=TA[i]-TA[0]+len(mem[i]); mem[i]+=ch[k]; assert o<65536
        keys+=[x for h in H[k] for x in (h,o)]
    keys+=[0,0]; blob=b''.join(ch.values())
    d=bytearray(open(W+'orig/exe1.bin','rb').read()); d+=bytes(BLOB0-B+0x800-len(d))
    syms=dict(LoadImage=0x8003c6e0,DrawSync=0x8003c434,ClearImage=0x8003c5b8,Find=0x800136e8,Overlays=0x80027b88,FRAME=0x80085354+0x450,BUFI=0x80085354+0x3e8,SPR=0x80085354+0x304,BLOB=TA[0])
    tab=[('GB',struct.pack(f'<{len(GBT)}H',*GBT)),('KEYS',struct.pack(f'<{len(keys)}H',*keys)),('PAIR',pair),('GW',bytes(GWT))]
    m=mem[1]
    for n,b in tab: m+=bytes(-len(m)%4); syms[n]=TA[1]+len(m); m+=b
    m+=bytes(-len(m)%16)
    src=open(W+'src/eng.c').read()
    for a,b in (('HMUL',str(hm)),('BOTY','176'),('BOTH','30'),('TOPY','0'),('TOPH','28')): src=re.sub(rf'\b{a}\b',b,src)
    open(W+'build/eng.c','w').write(src); code,lab=cc(W+'build/eng.c',TA[1]+len(m),syms); m+=code
    assert len(m)<=TS and len(mem[0])<=TS,('no room',len(mem[0]),len(m),TS)
    for q in mem: q+=bytes(TS-len(q))
    # start-up copy: the program file carries the data behind its own end (0x800b40a8, later the heap); a small loop moves it into place
    # after the start-up code has cleared the buffers and before the heap is set up
    hi=lambda v:(v+0x8000)>>16&0xffff
    SRC=BLOB0+0x60; lo=lambda v:v&0xffff; cp=[]
    def li(r,v): cp.extend([0x3c000000|r<<16|hi(v),0x24000000|r<<21|r<<16|lo(v)])
    li(8,SRC); 
    for t in TA:
        li(9,t); li(10,t+TS); cp.extend([0x8d0b0000,0x25080004,0xad2b0000,0x25290004,0x152afffb,0])   # lw t3,(t0) / t0+=4 / sw t3,(t1) / t1+=4 / bne t1,t2 / nop
    cp.extend([0x08000000|(0x800133e4>>2&0x3ffffff),0]); cp=struct.pack(f'<{len(cp)}I',*cp); assert len(cp)<=0x60; data=cp.ljust(0x60,b'\0')+bytes(mem[0])+bytes(mem[1]); end=BLOB0
    d+=data
    def w32(a,v): struct.pack_into('<I',d,a-B+0x800,v&0xffffffff)
    def r32(a): return struct.unpack_from('<I',d,a-B+0x800)[0]
    jal=lambda t:0x0c000000|(t>>2&0x3ffffff)
    assert [r32(0x800133dc+4*i) for i in range(5)]==[0x24020004,0,0,0,0]
    w32(0x800133dc,0x08000000|(BLOB0>>2&0x3ffffff)); w32(0x800133e4,0x24020004)
    for a,old,new in ((0x80032da0,0x800136e8,lab['find']),(0x80033638,0x80027b88,lab['overlays'])): assert r32(a)==jal(old); w32(a,jal(new))
    d+=bytes(-len(d)%2048); struct.pack_into('<I',d,0x1c,len(d)-0x800)
    for n in (1,2,3):
        x=next(p for p in Disc(n).files if p.startswith('/SLPS')); assert Disc(n).read(x)==open(W+'orig/exe1.bin','rb').read()[:Disc(n).files[x][1]],x
        open(W+'build/files/'+x[1:],'wb').write(d)
    print('subtitles:',sum(map(len,S.values())),'cues,',len(S),'movies; text',sum(map(len,texts)),'->',len(blob),'code',len(code),'total',len(data),'heap start',hex(end),'exe',len(d))
    for e in errs: print('ERR',*e)
    if fast: print('fast cues',len(fast)); [print('  ',*f) for f in fast[:int(os.environ.get('FAST',0))]]
    json.dump({k:v for k,v in lab.items() if isinstance(v,int)},open(W+'sym.json','w'))
if __name__=='__main__': make()

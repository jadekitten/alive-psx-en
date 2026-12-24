"""Edit TIMs inside RLLR containers. C=Cont('/DATA/X.RLD'); C.im(i) -> Pic with .a (index array), .pal rgb ; C.save()"""
import sys,struct,functools; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np, rld, tim
from iso import Disc
from PIL import Image,ImageDraw,ImageFont
D1=Disc(1); W=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))).replace('\\','/')+'/'; WF='C:/Windows/Fonts/'
@functools.lru_cache(None)
def F(n,s): return ImageFont.truetype(WF+n+'.ttf',s)
class Font:
    """1-bit font: name,size, extra letter spacing"""
    def __init__(s,n,sz,sp=0,asc=None): s.f=F(n,sz); s.sz=sz; s.sp=sp; s.c={}; s.asc=asc or round(s.f.getmetrics()[0])
    def g(s,ch):
        if ch not in s.c:
            w=round(s.f.getlength(ch)); im=Image.new('1',(w+8,s.sz*2)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((4,s.sz+2),ch,font=s.f,fill=1,anchor='ls'); s.c[ch]=(w+s.sp,np.asarray(im).copy())
        return s.c[ch]
    def w(s,t): return sum(s.g(c)[0] for c in t)
    def mask(s,t):
        """mask array, baseline row = sz+2, x origin = 4"""
        M=np.zeros((s.sz*2,s.w(t)+10),bool); x=0
        for c in t:
            w,m=s.g(c); M[:,x:x+m.shape[1]]|=m[:,:M.shape[1]-x]; x+=w
        return M
TAH=Font('tahoma',11); TAH10=Font('tahoma',10); TAHB=Font('tahomabd',11); VER=Font('verdana',11); VERB=Font('verdanab',11); TAH12=Font('tahoma',12); SEG=Font("segoeui",12); TAH13=Font('tahoma',13); VERB12=Font('verdanab',12); ARN=Font('arial',11)
class Pic:
    def __init__(s,b):
        s.b=bytearray(b); t=tim.parse(bytes(b)); s.t=t; s.bpp=t['bpp']; s.a=np.array(t['img']).copy(); s.h,s.w=s.a.shape
        if s.bpp<16: s.clut=np.array(t['clut']).reshape(-1)[:1<<s.bpp].copy(); s.pal=tim.rgb(s.clut)
    def near(s,rgb,avoid0=False):
        d=((s.pal.astype(int)-np.array(rgb))**2).sum(1)
        for i,c in enumerate(s.clut):
            if c==0 and sum(rgb)>0: d[i]=1<<30      # colour 0 = see-through
        return int(d.argmin())
    def setpal(s,pal16): s.clut[:]=pal16; s.pal=tim.rgb(s.clut); o=s.t['cv'][2]; s.b[o:o+len(s.clut)*2]=s.clut.astype('<u2').tobytes()
    def fill(s,x0,y0,x1,y1,c): s.a[max(0,y0):y1,max(0,x0):x1]=c
    def put(s,m,x,y,c):
        H,Wd=m.shape; y0=max(0,-y);x0=max(0,-x); y1=min(H,s.h-y);x1=min(Wd,s.w-x)
        if y1<=y0 or x1<=x0: return
        s.a[y+y0:y+y1,x+x0:x+x1][m[y0:y1,x0:x1]]=c
    def text(s,x,base,t,c,f=TAH,out=None,al='<',shear=0,xs=1):
        """draw with baseline at y=base ; out = outline colour (list = rings from outside to inside)"""
        m=f.mask(t); wd=f.w(t)
        if shear:
            n=np.zeros((m.shape[0],m.shape[1]+12),bool)
            for r in range(m.shape[0]): k=max(0,round((f.sz+4-r)*shear)); n[r,k:k+m.shape[1]]=m[r]
            m=n
        if al=='^': x-=wd//2
        elif al=='>': x-=wd
        rings=out if isinstance(out,(list,tuple)) else ([out] if out is not None else [])
        for k,o in enumerate(rings):
            r=len(rings)-k; g=np.pad(m,r); q=np.zeros_like(g)
            for dy in range(-r,r+1):
                for dx in range(-r,r+1):
                    if abs(dx)+abs(dy)<=r+(r>1)*0+ (1 if r==1 else 0): q|=np.roll(np.roll(g,dy,0),dx,1)
            s.put(q,x-4-r,base-f.sz-2-r,o)
        s.put(m,x-4,base-f.sz-2,c); return x,x+wd
    def bytes(s):
        o=s.t['ofs']; a=s.a.astype('u1' if s.bpp<16 else '<u2')
        if s.bpp==4: r=(a[:,0::2]|a[:,1::2]<<4).astype('u1').tobytes()
        else: r=a.tobytes()
        s.b[o:o+len(r)]=r; return bytes(s.b)
    def img(s): return Image.fromarray(s.pal[s.a]) if s.bpp<16 else Image.fromarray(tim.rgb(s.a))
class Cont:
    def __init__(s,p):
        s.p=p; s.o=D1.read(p); s.ch,e=rld.chunks(s.o); s.items=[[c[3],c[4]] for c in s.ch]; s.pics={}; s.name=p.strip('/').replace('/','_').rsplit('.',1)[0]
    def im(s,i):
        if i not in s.pics: s.pics[i]=Pic(s.items[i][1])
        return s.pics[i]
    def save(s,show=True):
        for i,p in s.pics.items(): n=p.bytes(); assert len(n)==len(s.items[i][1]); s.items[i][1]=n; 
        r=rld.pack([tuple(x) for x in s.items])+bytes(4); cap=(len(s.o)+2047)//2048*2048
        ok=len(r)<=len(s.o); print(f'{s.p}: {len(r)} / {len(s.o)} (sectors {cap}) {"ok" if ok else "OVER" if len(r)>cap else "slack"}')
        open(W+'build/files/'+s.p.strip('/').replace('/','_'),'wb').write(r.ljust(len(s.o),b'\0'))
        if show:
            import os; os.makedirs(W+'pngE',exist_ok=True)
            for i,p in s.pics.items(): p.img().save(W+f'pngE/{s.name}_{i:03}.png')
def wrap(t,f,w):
    L=[];cur=''
    for q in t.split(' '):
        n=cur+' '+q if cur else q
        if f.w(n)>w and cur: L.append(cur); cur=q
        else: cur=n
    L.append(cur); return L
ST=str.maketrans({'’':"'",'‘':"'",'“':'"','”':'"','…':'...','—':'-','–':'-'})

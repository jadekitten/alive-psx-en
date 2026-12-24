import struct,numpy as np
from PIL import Image
def parse(b,o=0):
    """returns dict(bpp,clut(np n x w x3),img idx array or rgb,vram,end)"""
    if len(b)<o+20 or b[o:o+4]!=b'\x10\0\0\0': return None
    f=struct.unpack_from('<I',b,o+4)[0]
    if f not in(0,1,2,8,9): return None
    p=o+8; cl=None; cv=None
    if f&8:
        n,x,y,w,h=struct.unpack_from('<IHHHH',b,p)
        if n!=12+w*h*2 or p+n>len(b): return None
        c=np.frombuffer(b,'<u2',w*h,p+12).reshape(h,w); cl=c; cv=(x,y,p+12); p+=n
    n,x,y,w,h=struct.unpack_from('<IHHHH',b,p)
    if w==0 or h==0 or w>1024 or h>512 or n<12+w*h*2-4 or p+12+w*h*2>len(b): return None
    d=np.frombuffer(b,'u1',w*h*2,p+12).reshape(h,w*2)
    m=f&7
    if m==0: d=np.stack([d&15,d>>4],2).reshape(h,w*4)
    elif m==2: d=np.frombuffer(b,'<u2',w*h,p+12).reshape(h,w)
    return dict(bpp=(4,8,16)[m],clut=cl,cv=cv,img=d,v=(x,y),ofs=p+12,end=p+n)
def rgb(c): c=c.astype(int); return np.stack([(c&31)*8,(c>>5&31)*8,(c>>10&31)*8],-1).astype('u1')
def render(t,row=0):
    if t['bpp']==16: return Image.fromarray(rgb(t['img']))
    if t['clut'] is None: return Image.fromarray((t['img']*(16 if t['bpp']==4 else 1)).astype('u1'))
    pal=rgb(t['clut'].reshape(-1)); n=1<<t['bpp']; pal=pal[row*n:row*n+n]
    if len(pal)<n: pal=np.vstack([pal,np.zeros((n-len(pal),3),'u1')])
    return Image.fromarray(pal[t['img']])
def scan(b):
    o=b.find(b'\x10\0\0\0'); r=[]
    while o>=0:
        t=parse(b,o)
        if t: r.append((o,t)); o=b.find(b'\x10\0\0\0',t['end'])
        else: o=b.find(b'\x10\0\0\0',o+1)
    return r

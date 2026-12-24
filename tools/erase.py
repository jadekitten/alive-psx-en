import cv2,numpy as np
def quant(p,rgb,sub=None):
    ok=[i for i,c in enumerate(p.clut) if c!=0]; P=p.pal[ok].astype(int); f=rgb.reshape(-1,3).astype(int); o=np.zeros(len(f),int)
    for k in range(0,len(f),20000): o[k:k+20000]=((f[k:k+20000,None]-P[None])**2).sum(2).argmin(1)
    return np.array(ok)[o].reshape(rgb.shape[:2])
def erase(p,box,fn=None,grow=1,noise=0,seed=1,rad=3):
    """remove text inside box: pixels chosen by fn(rgb)->mask (None = everything) are inpainted from around, then put back to the palette"""
    x0,y0,x1,y1=box; rgb=p.pal[p.a].astype(np.uint8); m=np.zeros(p.a.shape,np.uint8); s=rgb[y0:y1,x0:x1]
    m[y0:y1,x0:x1]=1 if fn is None else fn(s.astype(int))
    if grow and fn is not None: m=cv2.dilate(m,np.ones((2*grow+1,2*grow+1),np.uint8)); q=np.zeros_like(m); q[y0:y1,x0:x1]=1; m&=q
    r=cv2.inpaint(rgb,m,rad,cv2.INPAINT_TELEA).astype(float)
    if noise: r+=np.random.RandomState(seed).normal(0,noise,r.shape[:2])[...,None]
    new=quant(p,np.clip(r,0,255)); M=m>0; p.a[M]=new[M]
def rowfill(p,box,src):
    """brushed metal: copy columns src=(x0,x1) of the same rows, mirrored, over the box"""
    x0,y0,x1,y1=box; a,b=src
    for y in range(y0,y1):
        r=p.a[y,a:b]; t=np.concatenate([r,r[::-1]]); n=(x1-x0)//len(t)+2; k=(y*7)%len(t); p.a[y,x0:x1]=np.tile(t,n)[k:k+x1-x0]

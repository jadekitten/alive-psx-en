"""Mode2/2352 sector writer with EDC/ECC."""
import numpy as np
T=np.zeros(256,'u4')
for i in range(256):
    e=i
    for _ in range(8): e=(e>>1)^(0xD8018001 if e&1 else 0)
    T[i]=e
F=np.zeros(256,'u1');B=np.zeros(256,'u1')
for i in range(256):
    j=(i<<1)^(0x11d if i&0x80 else 0); F[i]=j&255; B[i^(j&255)]=i
def edc(m):
    c=np.zeros(len(m),'u4')
    for k in range(m.shape[1]): c=(c>>8)^T[(c^m[:,k])&255]
    return c
def _ecc(a,maj,mino,mm,mi):
    n=maj*mino; idx=np.empty((maj,mino),int)
    for M in range(maj):
        i=(M>>1)*mm+(M&1)
        for m in range(mino):
            idx[M,m]=i; i+=mi
            if i>=n: i-=n
    d=a[:,idx]; x=np.zeros(d.shape[:2],'u1'); y=np.zeros_like(x)
    for m in range(mino): x^=d[:,:,m]; y^=d[:,:,m]; x=F[x]
    x=B[F[x]^y]; return np.concatenate([x,x^y],1)
def fix(s):
    """s: (n,2352) array; recompute form1/form2 EDC + form1 ECC in place"""
    f2=(s[:,18]&0x20)>0
    if f2.any():
        t=s[f2]; t[:,2348:2352]=edc(t[:,16:2348]).astype('<u4').view('u1').reshape(-1,4); s[f2]=t
    if (~f2).any():
        t=s[~f2]; t[:,2072:2076]=edc(t[:,16:2072]).astype('<u4').view('u1').reshape(-1,4)
        a=t[:,12:].copy(); a[:,:4]=0
        a[:,2064:2064+172]=_ecc(a,86,24,2,86); a[:,2236:2340]=_ecc(a,52,43,86,88)
        t[:,2076:2352]=a[:,2064:2340]; s[~f2]=t
def write1(img,lba,data,eof=True):
    n=(len(data)+2047)//2048
    if n==0: return 0
    b=np.frombuffer(data.ljust(n*2048,b'\0'),'u1').reshape(n,2048)
    for o in range(0,n,4096):
        k=min(4096,n-o); s=np.array(img[lba+o:lba+o+k]); s[:,16:24]=np.frombuffer(b'\0\0\x08\0'*2,'u1')
        if eof and o+k==n: s[-1,16:24]=np.frombuffer(b'\0\0\x89\0'*2,'u1')
        s[:,24:2072]=b[o:o+k]; fix(s); img[lba+o:lba+o+k]=s
    return n
if __name__=='__main__':
    im=np.memmap('orig/god.bin','u1','r').reshape(-1,2352)
    for l in(16,24,500,72900,120000,86800):
        s=np.array(im[l:l+40]); o=s.copy(); fix(s); print(l,'same' if (s==o).all() else np.argwhere(s!=o)[:4], hex(o[0,18]))

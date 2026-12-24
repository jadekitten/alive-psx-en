import struct,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/'+'orig/disc%d.bin'
class Disc:
    def __init__(s,n): s.n=n; s.f=open(R%n,'rb'); s.files={}; s._walk()
    def sec(s,l,c=1):
        s.f.seek(l*2352); b=s.f.read(2352*c)
        return b''.join(b[i*2352+24:i*2352+2072] for i in range(c))
    def raw(s,l,c=1): s.f.seek(l*2352); return s.f.read(2352*c)
    def _walk(s):
        p=s.sec(16); s.vol=p[40:72]; s.space=struct.unpack_from('<I',p,80)[0]
        r=p[156:190]; s._dir('',struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0])
    def _dir(s,path,l,n):
        b=s.sec(l,(n+2047)//2048)
        for q in range(0,len(b),2048):
            i=q
            while i<q+2048 and b[i]:
                L=b[i]; e=b[i:i+L]; nm=e[33:33+e[32]]
                if nm not in(b'\0',b'\1'):
                    a,z=struct.unpack_from('<I',e,2)[0],struct.unpack_from('<I',e,10)[0]
                    full=path+'/'+nm.decode('latin1').split(';')[0]
                    s.files[full]=(a,z,bool(e[25]&2))
                    if e[25]&2: s._dir(full,a,z)
                i+=L
    def read(s,p): a,z,_=s.files[p]; return s.sec(a,(z+2047)//2048)[:z]

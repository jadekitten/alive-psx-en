"""build.py [1 2 3]: build/files -> English/*.bin/.cue/.m3u . Originals only read."""
import sys,os,shutil,struct,re,hashlib,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from iso import Disc
from disc import fix
import mkscore
from concurrent.futures import ThreadPoolExecutor
W=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))).replace('\\','/')+'/'; O=W+'English/'; os.makedirs(O,exist_ok=True); BF=W+'build/files/'
NAME='Alive (English) (Disc %d)'
def plan(n):
    """-> orig {path:(lba,sectors)}, moved/changed {path:(lba,sectors)}, data {path:bytes}, new end"""
    D=Disc(n); end=os.path.getsize(f'{W}orig/disc{n}.bin')//2352; org={p:(a,(z+2047)//2048) for p,(a,z,d) in D.files.items() if not d}; new={}; dat={}
    for p in sorted(org,key=lambda p:org[p][0]):
        f=BF+p.strip('/').replace('/','_')
        if p=='/SCORE.BIN' or not os.path.exists(f): continue
        b=open(f,'rb').read(); k=(len(b)+2047)//2048; a,z=org[p]; dat[p]=b
        if k<=z: new[p]=(a,z)
        else: new[p]=(end,k); end+=k
    return D,org,new,dat,end
def msf(l): l+=150; B=lambda v:v//10<<4|v%10; return bytes((B(l//4500),B(l//75%60),B(l%75)))
def make(n,P,score,tail,exe):
    D,org,new,dat,end=P[n]; src=f'{W}orig/disc{n}.bin'; dst=O+NAME%n+'.bin'; tot=end+(len(tail[n])+2047)//2048 if tail else end
    S0=os.path.getsize(src)
    if not os.path.exists(dst) or os.path.getsize(dst)<S0: shutil.copyfile(src,dst)
    with open(dst,'r+b') as f: f.truncate(tot*2352)
    a=np.memmap(src,'u1','r').reshape(-1,2352); b=np.memmap(dst,'u1','r+').reshape(-1,2352); N0=len(a); W1={}   # lba -> sector payload
    def put(l,d,k=None):
        k=k or (len(d)+2047)//2048; d=d.ljust(k*2048,b'\0')
        for i in range(k): W1[l+i]=d[i*2048:i*2048+2048]
    dat=dict(dat); dat['/SCORE.BIN']=score; loc=dict(new); loc['/SCORE.BIN']=org['/SCORE.BIN']
    ex=next(p for p in org if p.startswith('/SLPS'))
    if exe: dat[ex]=exe; loc[ex]=org[ex]; assert (len(exe)+2047)//2048<=org[ex][1],('exe grew',len(exe),org[ex])
    for p,d in dat.items(): put(loc[p][0],d,loc[p][1])
    # directory records of moved files, volume size
    secs={}
    def sec(l):
        if l not in secs: secs[l]=bytearray(D.sec(l))
        return secs[l]
    r=D.sec(16)[156:190]; todo=[(struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0],'')]
    while todo:
        l,z,pa=todo.pop()
        for q in range((z+2047)//2048):
            s=D.sec(l+q); i=0
            while i<2048 and s[i]:
                nm=s[i+33:i+33+s[i+32]]
                if nm not in(b'\0',b'\1'):
                    full=pa+'/'+nm.decode('latin1').split(';')[0]; A,Z=struct.unpack_from('<I',s,i+2)[0],struct.unpack_from('<I',s,i+10)[0]
                    if s[i+25]&2: todo.append((A,Z,full))
                    elif full in new and new[full][0]!=A:
                        t=sec(l+q); na=new[full][0]; nz=len(dat[full]); t[i+2:i+10]=struct.pack('<I',na)+struct.pack('>I',na); t[i+10:i+18]=struct.pack('<I',nz)+struct.pack('>I',nz)
                i+=s[i]
    t=sec(16); t[80:88]=struct.pack('<I',tot)+struct.pack('>I',tot)
    if tail: put(end,tail[n]); 
    for l,s in secs.items(): W1[l]=bytes(s)
    if tail and 'index' in tail: 
        for l,s in tail['index'][n].items(): W1[l]=s
    # sectors no longer different from the original go back to the original (repeat builds)
    man=dst+'.changed'; import json
    old=set(json.load(open(W+f'build/disc/ch{n}.json'))) if os.path.exists(W+f'build/disc/ch{n}.json') else set(range(0))
    for l in old:
        if l<N0 and l not in W1: b[l]=a[l]
    L=sorted(W1); tmpl=np.array(a[org['/SCORE.BIN'][0]])
    for q in range(0,len(L),2000):
        ls=L[q:q+2000]; s=np.stack([np.array(a[l]) if l<N0 else tmpl.copy() for l in ls])
        for k,l in enumerate(ls):
            if l>=N0: s[k,12:15]=np.frombuffer(msf(l),'u1'); s[k,16:24]=np.frombuffer(b'\0\0\x08\0'*2,'u1')
            assert s[k,15]==2 and not s[k,18]&0x20,('form 2',l)
            s[k,24:2072]=np.frombuffer(W1[l],'u1')
        fix(s); b[np.array(ls)]=s
    # nothing may be left unwritten after the old end
    miss=[l for l in range(N0,tot) if l not in W1]; assert not miss,miss[:5]
    b.flush(); json.dump(L,open(W+f'build/disc/ch{n}.json','w'))
    open(O+NAME%n+'.cue','w',newline='\r\n').write(f'FILE "{NAME%n}.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
    return n,len(L),N0,tot,[p for p in new if new[p][0]>=N0]
def main(ds):
    if not os.environ.get('NOSUB'):
        import subs; subs.make()
    P={n:plan(n) for n in (1,2,3)}; score,used=mkscore.patch({n:(P[n][1],P[n][2]) for n in P}); print('table entries updated',used); tail=exe=None
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(lambda n:make(n,P,score,tail,exe),ds): print('disc',r[0],'sectors written',r[1],'size',r[2],'->',r[3],'moved',len(r[4]))
    open(O+'Alive (English).m3u','w').write(''.join(NAME%i+'.cue\n' for i in (1,2,3)))
if __name__=='__main__': main([int(x) for x in sys.argv[1:]] or [1,2,3])

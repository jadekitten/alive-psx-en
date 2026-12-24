"""RLLR container: 'RLLR' then chunks {u32 stored,u32 raw,u32 type(0 raw,1 RLE),payload padded to 4}; ends with u32 0.
RLE: c<0x83 = c literals (+1 pad byte when c is even), else byte repeated c&0x7f times (3..127)"""
import struct
def unrle(b,n):
    o=bytearray();i=0
    while i<n:
        c=b[i]; i+=1
        if c<0x83: o+=b[i:i+c]; i+=c+((c+1)&1)
        else: o+=b[i:i+1]*(c&0x7f); i+=1
    return bytes(o)
def rle(d):
    o=bytearray();i=0;n=len(d);lit=bytearray()
    def fl():
        k=0
        while k<len(lit):
            p=lit[k:k+0x81]; o.append(len(p)); o.extend(p); k+=len(p)
            if len(p)%2==0: o.append(0)
        lit.clear()
    while i<n:
        j=i+1
        while j<n and j-i<127 and d[j]==d[i]: j+=1
        if j-i>=4 or (j-i==3 and not lit): fl(); o+=bytes([0x80|(j-i),d[i]]); i=j
        else: lit.append(d[i]); i+=1
    fl(); return bytes(o)
class Null(bytes): pass   # empty placeholder entry (stored size 0xffffffff)
def chunks(b):
    """[(off,stored,raw,type,data)] ; also returns end offset"""
    o=[]; 
    if b[:4]!=b'RLLR': return o,0
    i=4
    while i+12<=len(b):
        a,c,t=struct.unpack_from('<III',b,i)
        if a==0: break
        if a==0xffffffff: o.append((i,0,c,t,Null())); i+=12; continue
        d=b[i+12:i+12+a]
        if t: d=unrle(d,a)
        assert len(d)==c,(hex(i),a,c,t,len(d))
        o.append((i,a,c,t,d)); i+=12+((a+3)&~3)
    return o,i
def pack(items):
    """items [(type,data)] -> bytes"""
    o=bytearray(b'RLLR')
    for t,d in items:
        if isinstance(d,Null): o+=struct.pack('<III',0xffffffff,0,t); continue
        p=rle(d) if t else d; o+=struct.pack('<III',len(p),len(d),t)+p+bytes(-len(p)%4)
    return bytes(o)

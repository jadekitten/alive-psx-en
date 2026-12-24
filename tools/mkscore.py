"""SCORE.BIN: save titles, link box positions, file tables. patch(loc) -> bytes ; loc[disc][path]=(lba,sectors)"""
import struct,json,sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
W=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))).replace('\\','/')+'/'; O=open(W+'orig/score.bin','rb').read()
BX={'1_6':0x3bb58,'1_12':0x3bb6c,'2_6a':0x3bb80,'2_6b':0x3bb94,'2_14':0x3bba8,'3_14':0x3bbbc,'4_12':0x3bbd0,'4_15':0x3bbe4,'4_17':0x3bbf8,'5_5':0x3bc0c}
T="Living Room|Living Room|Hotel 12F|Hotel 3F|Linen Room|Locker Room|Boiler Room|Hotel Parking|Old Town|ElecTown|ElecTown 2|Akira's Apt.|Akira's Apt.|Apt. Park|Apt. Park|Rail Yard|Stadium|Stadium|Hiroki's Museum|Outside Museum|Hiroki's Museum|Forest|Security Armory|Security Armory|Factory|Security Co.|President's Rm.|President's Rm.".split('|')
def full(s): return ''.join('　' if c==' ' else {"'":'’','.':'．'}.get(c,chr(ord(c)+0xfee0)) for c in s)
def walk(b,o=8):
    while o<len(b):
        n,op=struct.unpack_from('<HH',b,o)
        if not 1<=op<=0x140 or n>4000: o+=4; continue
        yield o,n,op; o+=4+n*4
def patch(loc=None):
    b=bytearray(O); k=0; key='Ａｌｉｖｅ（'.encode('cp932'); reg=0; prev=None; used=0; import unicodedata
    for o,n,op in walk(O):
        if op==0x125 and O[o+8:o+8+len(key)]==key:
            old=O[o+8:o+4+n*4].split(b'\0')[0].decode('cp932'); tm=unicodedata.normalize('NFKC',old).split(' ')[-1]; ds=old[6]
            t=(full(f'Alive{unicodedata.normalize("NFKC",ds)} {T[k]} {tm}')).encode('cp932'); cap=(n-1)*4
            assert len(t)<cap,(k,T[k],len(t),cap); b[o+8:o+8+cap]=t.ljust(cap,b'\0'); k+=1
        elif op==0x2e and o>0x40000 and loc:
            i,ms,sz=struct.unpack_from('<III',O,o+4); nm=O[o+16:o+4+n*4].split(b'\0')[0].decode('latin1'); 
            d=1 if o<0x41200 else 2 if o<0x41b60 else 3; bcd=lambda v:(v>>4)*10+(v&15); lba=(bcd(ms>>16&255)*60+bcd(ms>>8&255))*75+bcd(ms&255)-150
            hit=[p for p,(a,z) in loc[d][0].items() if a==lba]
            if len(hit)==1 and hit[0] in loc[d][1]:
                na,nz=loc[d][1][hit[0]]; q=na+150; B=lambda v:v//10<<4|v%10; struct.pack_into('<II',b,o+8,B(q//4500)<<16|B(q//75%60)<<8|B(q%75),nz); used+=1
            elif len(hit)!=1: raise SystemExit(('no file for',hex(o),nm,lba,d))
    assert k==len(T)
    J=json.load(open(W+'build/links_raw.json'))
    for a,o in BX.items():
        n,op=struct.unpack_from('<HH',O,o); assert op==0x9c; struct.pack_into('<II',b,o+12,27+J[a][0]+0,56+J[a][1])
    return bytes(b),used
if __name__=='__main__': print(len(patch()[0])==len(O))

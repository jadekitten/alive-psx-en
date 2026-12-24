from pix import *
from erase import *
from scipy.ndimage import distance_transform_edt as edt
SYM=Font('segoeui',12)
def nnfill(p,box,fn,grow=0):
    """replace text pixels by the nearest non-text pixel (flat map art)"""
    x0,y0,x1,y1=[max(0,v) for v in box]; x1=min(x1,p.w);y1=min(y1,p.h); s=p.pal[p.a[y0:y1,x0:x1]].astype(int); m=np.zeros(p.a.shape,bool); m[y0:y1,x0:x1]=fn(s)
    if grow: q=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0; k=np.zeros_like(m); k[y0:y1,x0:x1]=True; m=q&k
    Y0,X0,Y1,X1=max(0,y0-6),max(0,x0-6),min(p.h,y1+6),min(p.w,x1+6); M=m[Y0:Y1,X0:X1]
    i=edt(M,return_distances=False,return_indices=True); A=p.a[Y0:Y1,X0:X1]; p.a[Y0:Y1,X0:X1]=np.where(M,A[i[0],i[1]],A)
bw=lambda s:(s.max(2)<75)|(s.min(2)>225)
wh=lambda p:p.near((248,248,248))
def bk(p): return min((i for i in range(len(p.clut)) if p.clut[i]!=0),key=lambda i:p.pal[i].astype(int).sum())
def lab(p,box,x,y,t,al='<',halo=True,f=TAH10,fn=bw,clear=True):
    if clear: nnfill(p,box,fn)
    p.text(x,y,t,bk(p),f,al=al,out=wh(p) if halo else None)
def vlab(p,box,xc,yc,t,f=TAH10):
    nnfill(p,box,bw); m=f.mask(t); r,c=np.where(m); m=m[r.min():r.max()+1,c.min():c.max()+1]; m=np.rot90(m); h,w=m.shape; x,y=xc-w//2,yc-h//2
    g=np.pad(m,1); o=np.zeros_like(g)
    for dy in(-1,0,1):
        for dx in(-1,0,1): o|=np.roll(np.roll(g,dy,0),dx,1)
    p.put(o,x-1,y-1,wh(p)); p.put(m,x,y,bk(p))
def tbox(p,box,t,f=TAH,al='<'):
    x0,y0,x1,y1=box; s=p.a[y0+2:y1-2,x0+2:x1-2]; bg=int(np.bincount(s.ravel()).argmax()); hi=int(p.a[y0,(x0+x1)//2]); lo=int(p.a[y1-1,(x0+x1)//2]); g=p.near((0,232,0)); w=f.w(t)+8
    p.fill(x0,y0,x1,y1,bg)
    if al=='<': x1=max(x1,x0+w)
    else: x0=min(x0,x1-w)
    p.fill(x0,y0,x1,y1,bg); p.fill(x0,y0,x1,y0+1,hi); p.fill(x0,y1-1,x1,y1,lo); p.fill(x1-1,y0,x1,y1,lo); p.fill(x0,y0,x0+1,y1,hi); p.text((x0+x1)//2,(y0+y1)//2+4,t,g,f,al='^')
def rows(p,box):
    """pink message boxes: rows are one (dithered) gradient"""
    x0,y0,x1,y1=box; 
    for y in range(y0,y1):
        r=p.a[y]; rgb=p.pal[r].astype(int); 
        for q in(0,1):
            xs=np.arange(x0+(x0+q)%2,x1,2); v=r[xs]; g=v[rgb[xs].min(1)<150]; g=g if len(g) else v; r[xs]=np.bincount(g).argmax()
def msg(p,t,bot=None):
    H=bot or p.h; rows(p,(2,2,p.w-2,H-2)); L=t.split('/'); f=next((f for f in(TAH12,TAH,TAH10) if max(f.w(z) for z in L)<=p.w-6 ),TAH10)
    if max(f.w(z) for z in L)>p.w-6: print('!! msg',t)
    if len(L)==2 and H<30: f=TAH if f is TAH12 else f; pit=11; y=10
    elif len(L)==3: f=TAH10; pit=10; y=9
    else: pit=13; y=(H-pit*len(L))//2+pit-2
    for z in L: p.text(p.w//2,y,z,wh(p),f,al='^'); y+=pit
OUT=[]
# ---------------- ITEM
C=Cont('/DATA/ITEM.RLD'); OUT.append(C)
for i,t in {8:'Password required',9:'Choose an item from the/list to use the/Decoder Card on',10:'The Decoder Card has/unlocked the secret data',11:'It can\'t be used/on this item',12:'You have obtained an ID/that opens Original Data 1',13:'You have obtained an ID/that opens Original Data 2',14:'You have obtained an ID/that opens Original Data 3',15:'The Decoder Card has/unlocked Secret Data 2',16:'This is a card key./It holds no viewable data',17:'Secret Data 2 is unlocked'}.items(): msg(C.im(i),t)
for i,t in enumerate("Atsuko's ID Card|Peep Neck|SPEAKY|Sugita's ID Card|Area A Map|DOLPHIN Pistol|Hotel Map|Decoder Card|Navigator|Morimoto's ID Card|Takase's ID Card|Kamiya's ID Card|Hiroki's ID Card|Urata's ID Card|Himeno's ID Card|Security Co. Key|GEAR BOMB|W Edge|M72A2LAW|Micro Uzi|44POLICE SPECIAL".split('|')):
    p=C.im(20+i); p.a[:]=np.bincount(p.a.ravel()).argmax(); f=TAH if TAH.w(t)<=88 else TAH10; p.text(0,9,t,wh(p),f)
    if f.w(t)>88: print('!! item',t)
for i,(n,dark,b) in {41:('Atsuko Kawada',1,(84,121,140,133)),42:('Keita Morimoto',1,(80,124,143,136)),43:('Ryuichi Takase',1,(72,124,140,136)),46:('Rina Kamiya',1,(88,123,136,135)),47:('Hiroki Nakae',1,(85,124,140,135)),48:('Shirou Himeno',0,None),49:('Hidetaka Sugita',1,(80,122,143,134)),57:('Ryou Urata',0,None)}.items():
    p=C.im(i); x1={43:89,48:68,57:66}.get(i,75); y0=17 if i!=57 else 17
    for y in range(17,31):
        src=p.a[y+14,3:x1].copy() if y+14<57 else p.a[y+13,3:x1]; p.a[y,3:x1]=src
    if i in(48,57): 
        c=wh(p); o=p.near((40,40,72))
    else: c=min((k for k in range(len(p.clut)) if p.clut[k]),key=lambda k:abs(p.pal[k].astype(int)-np.array((24,28,60))).sum()); o=None
    p.text(5,27,n,c,TAHB if TAHB.w(n)<x1-5 else TAH,out=o)
    if b:
        rgb=p.pal[p.a[b[1]:b[3],b[0]:b[2]]].astype(int); med=np.median(rgb.sum(2)); erase(p,b,(lambda s:s.sum(2)<med-50) if i!=41 else (lambda s:s.sum(2)>med+45),1,noise=3)
        w=TAH10.w(n); cc=p.near((56,16,24)) if i!=41 else p.near((248,216,200)); p.text(min(b[2]-1,143),b[3]-3,n,cc,TAH10,al='>')
p=C.im(56); r=p.near((232,0,0)); p.fill(4,3,82,39,r); p.a[3:39,4:82][~np.fromfunction(lambda y,x:((x>4)|(y>4))&((x<73)|(y>4))&((x>4)|(y<31))&((x<73)|(y<31)),(36,78))]=r
p.text(12,17,'HOTEL',wh(p),Font('arialbd',14),out=[bk(p)]); p.text(43,35,'LISTEL',wh(p),Font('arialbi',19),al='^',out=[bk(p),bk(p)])
# ---------------- FILE
C=Cont('/DATA/FILE.RLD'); OUT.append(C)
for i,t in {0:'Checking the/Memory Card',1:'The Memory Card in/Slot 1 will be used',2:'Please insert a Memory Card/into Memory Card slot 1',4:'3 or more free/blocks are needed',6:'Formatting the/Memory Card',7:'Saving game data. Do not/remove the Memory Card',8:'Memory Card is damaged',9:'Saved',10:'Save canceled',11:'There is no/saved data',12:'Loading game data. Do not/remove the Memory Card',13:'Loaded',14:'Please insert DISC 1',15:'Please insert DISC 2',16:'Please insert DISC 3',17:'Failed to load/the game data',18:'2 or more free/blocks are needed'}.items(): msg(C.im(i),t)
msg(C.im(3),'Not formatted./Format it?',28); msg(C.im(5),'Is it OK to overwrite?',26)
p=C.im(21); b=int(np.bincount(p.a.ravel()).argmax()); p.fill(13,0,55,14,b); p.fill(67,0,120,14,b); p.text(15,11,'OK',wh(p),TAH12); p.text(69,11,'Cancel',wh(p),TAH12)
p=C.im(23); p.a[:]=np.bincount(p.a.ravel()).argmax(); p.text(1,12,'No data',wh(p),TAH12)
S='''Hotel: Living Room|7|20:00
Hotel: Living Room|7|20:10
Hotel: 12F|7|20:15
Hotel: 3F|7|20:25
Hotel: Linen Room|7|20:55
Hotel: Locker Room|7|20:45
Hotel: Boiler Room|7|20:35
Hotel: Underground Parking|7|21:15
Old Town|7|21:30
Electric Town|7|22:00
Electric Town, Outside|7|22:10
Akira's Apartment|7|22:38
Akira's Apartment|7|22:45
Apartment Front, Park|8|6:11
Apartment Front, Park|8|10:32
Rail Yard|8|19:18
Stadium|8|21:15
Stadium|8|21:33
Hiroki's Museum|8|23:45
Hiroki's Museum, Outside|8|23:55
Hiroki's Museum|9|0:04
Forest Road|9|20:32
Security Co. Armory|9|22:08
Security Co. Armory|9|22:48
Abandoned Factory|10|0:37
Security Company|10|2:37
Security Co. President's Office|10|3:22
Security Co. President's Office|10|3:55'''.split('\n')
for i,l in enumerate(S):
    a,d,t=l.split('|'); p=C.im(24+i); p.a[:]=np.bincount(p.a.ravel()).argmax(); c=wh(p); f=TAH12 if TAH12.w(a)<148 else TAH; p.text(1,12,a,c,f); p.text(190,12,'Jan. '+d,c,TAH12,al='>'); p.text(234,12,t,c,TAH12,al='>')
    if f.w(a)>150: print('!! place',a,f.w(a))
# ---------------- BASE button help
C=Cont('/DATA/BASE.RLD'); OUT.append(C)
def arrow(p,x,y,k,c):
    """9x9 arrows drawn by hand"""
    if k in '←→':
        p.fill(x,y,x+9,y+1,c)
        for d in range(1,4):
            X=x+d if k=='←' else x+8-d; p.a[y-d,X]=c; p.a[y+d,X]=c
    elif k in '↑↓':
        p.fill(x+4,y-4,x+5,y+5,c)
        for d in range(1,4):
            Y=y-4+d if k=='↑' else y+4-d; p.a[Y,x+4-d]=c; p.a[Y,x+4+d]=c
    elif k=='○':
        for a in range(64): t=a*np.pi/32; p.a[int(round(y+4*np.sin(t))),int(round(x+4+4*np.cos(t)))]=c
    elif k=='×':
        for d in range(-3,4): p.a[y+d,x+4+d]=c; p.a[y+d,x+4-d]=c
DY=2
for i,t in {23:'←→Choose Mode   ○OK   ×Exit PDA',24:'↑↓Select   ○OK   ×Cancel',25:'○Next',26:'↑↓Choose Reply   ○OK',27:'←→Keyword   ↑↓Turn Page   ○OK   ×Cancel',28:'↑↓Turn Page   ×Cancel',29:'↑↓Choose Floor   ○OK   ×Cancel',30:'○Details   ×Cancel',31:'×Cancel'}.items():
    p=C.im(i); b=int(np.bincount(p.a.ravel()).argmax()); cnt=np.bincount(p.a.ravel(),minlength=16); cnt[b]=0; c=int(cnt.argmax()); p.a[:]=b
    W_=sum(12 if z in '←→↑↓○×' else TAH12.g(z)[0] for z in t); x=(p.w-W_)//2
    for z in t:
        if z in '←→↑↓○×': arrow(p,x,p.h//2+DY-1,z,c); x+=12
        else: x=p.text(x,p.h//2+DY+4,z,c,TAH12)[1]
# ---------------- HELP / LOGO
C=Cont('/DATA/HELP.RLD'); OUT.append(C)
for i in range(3):
    p=C.im(i); b=int(np.bincount(p.a.ravel()).argmax()); p.a[:]=b; p.text(160,88,f'HELP {i+1}',wh(p),Font('arialbd',22),al='^')
C=Cont('/LOGO.BIN'); OUT.append(C); p=C.im(1); p.a[:]=np.bincount(p.a.ravel()).argmax()
for k,z in enumerate(wrap('This software is still in development. It may not work correctly, and unexpected faults may be found.',TAH13,250)+wrap('Please understand that discs cannot be exchanged even if a malfunction should occur.',TAH13,250)): p.text(36,75+18*k,z,wh(p),TAH13)
# ---------------- ETC
def big(p,x,y,t,s,al='<'):
    f=Font('ariblk',s) if 0 else Font('arialbd',s); p.text(x+1,y+1,t,bk(p),f,al=al,out=[bk(p)]); p.text(x,y,t,wh(p),f,al=al)
for n in (1,2,3):
    C=Cont(f'/ETC/DISK{n}.BIN' if '/ETC/DISK1.BIN' in D1.files else f'/ETC/DISK{n}.RLD'); OUT.append(C); p=C.im(0); X=18 if n<3 else 130; Y=0 if n<3 else 4
    text=lambda s:(s.min(2)>205)
    for bx in ((X-3,80+Y,X+175,146+Y),(20 if n<3 else 20,190,304,220)): erase(p,bx,text,4,noise=2)
    big(p,X+2,106+Y,'Please insert',22); big(p,X+2,134+Y,f'DISC {n}',26); big(p,162,211,'Do not press the RESET button',16,'^'); msg(C.im(1),'Wrong disc')
def E_(n): return Cont(f'/ETC/{n}.BIN' if f'/ETC/{n}.BIN' in D1.files else f'/ETC/{n}.RLD')
C=E_('EPILOGUE'); OUT.append(C); p=C.im(0); erase(p,(18,54,310,216),lambda s:(s.min(2)>170)&(s.max(2)-s.min(2)<50),2,noise=0)
L='''Having lost everything, Atsuko returned to Area E with
Akira. She graduated from the POLICE CENTER, but she
never became a member of the POLICE...

The Security Company was merged into the POLICE.
Under five newly elected area mayors, an even stronger
Security Monitoring System was established, and it went
on governing the five areas.

Daily life, protected by the Security Monitoring System.
But freedom beyond its limits is never allowed.
And so the people returned to their usual days,
never doubting a thing...'''.split('\n'); y=68
for z in L:
    if not z: y+=8; continue
    if TAH.w(z)>290: print('!! epi',z,TAH.w(z))
    p.text(20,y,z,wh(p),TAH,out=[bk(p)]); y+=14
C=E_('SETUMEI'); OUT.append(C); p=C.im(0); keep=p.a[62:84].copy(); b=int(np.bincount(p.a.ravel()).argmax()); p.a[:]=b; p.a[62:84]=keep
for y,z in ((35,'If you save now, a button called'),(97,'will appear on the start screen.'),(113,'It automatically plays back'),(129,'the story of ALIVE as you experienced it.'),(166,'Do you want to save?')): p.text(160,y,z,wh(p),TAH13,al='^')
p.text(160,211,'THEATER MODE can only be stopped with the RESET button.',wh(p),TAH,al='^')
# ---------------- hotel maps
C=Cont('/DATA/LISTEL.RLD'); OUT.append(C)
for i,t,tb in ((0,'Hotel Listel 12F',(36,14,109,31)),(2,'Hotel Listel 3F',(36,14,105,31))):
    p=C.im(i); vlab(p,(9,53,17,102),13,78,'Linen Room'); lab(p,(81,44,148,57),114,53,'Staff Passage','^'); lab(p,(41,109,89,121),65,118,'Fire Stairs','^'); lab(p,(135,106,209,119),137,116,'Guest Elevator'); lab(p,(89,123,154,136),91,132,'Emergency Elevator'); tbox(p,tb,t)
    if i==2: lab(p,(90,75,129,86),110,84,'Air Duct','^',halo=False,fn=lambda s:s.max(2)<75)
p=C.im(1); lab(p,(33,13,71,24),52,22,'Lockers','^'); vlab(p,(93,11,103,53),98,34,'Boiler'); lab(p,(63,72,140,85),101,82,'Guest Elevator','^'); lab(p,(2,89,45,102),2,99,'Fire Stairs'); lab(p,(122,88,144,101),133,98,'Front Desk','^'); lab(p,(84,106,151,118),86,115,'Emergency Elevator'); lab(p,(116,126,155,139),135,136,'Main Entrance','^'); tbox(p,(190,108,259,125),'Hotel Listel 1F',al='>')
p=C.im(3); tbox(p,(12,38,77,54),'B2 Parking'); lab(p,(64,124,112,137),110,133,'Fire Stairs','>'); lab(p,(162,123,228,136),164,133,'Emergency Elevator')
p=C.im(4); tbox(p,(11,110,74,126),'Room 1208'); lab(p,(71,16,119,26),95,25,'Roof Balcony','^'); lab(p,(79,55,124,67),101,64,'Bedroom','^'); lab(p,(135,59,185,70),160,68,'Living Room','^'); lab(p,(196,65,230,77),197,74,'Bathroom')
p=C.im(5); tbox(p,(4,4,70,15),'Hotel Listel',TAH10); lab(p,(31,125,63,138),32,135,'Hotel',halo=False,fn=lambda s:s.max(2)<75)
for i,t in ((10,'B2F'),(11,'3F'),(12,'12F'),(13,'1F')):
    p=C.im(i); r=p.near((248,0,0)); p.fill(8,1,p.w-1,p.h-2,r); p.fill(6,4,9,p.h-5,r); p.text((p.w+5)//2,12,t,bk(p),TAH13,al='^')
# ---------------- area maps
C=Cont('/DATA/MAP.RLD'); OUT.append(C); dk=lambda s:s.max(2)<75
p=C.im(2); lab(p,(164,16,189,28),188,26,'[Akira]','>'); lab(p,(232,7,270,19),270,16,'East Town','>'); lab(p,(170,74,200,86),171,83,'Electric Town'); lab(p,(129,88,159,100),144,98,'Old Town','^',fn=dk); lab(p,(86,121,150,133),87,130,'Hotel Listel')
p=C.im(3); lab(p,(16,42,54,53),36,52,'Museum','^'); lab(p,(79,35,98,47),80,45,'Stadium',fn=dk); lab(p,(116,99,146,111),118,109,'Rail Yard',fn=dk); lab(p,(157,87,169,99),163,97,'Pass','^',fn=dk); lab(p,(229,112,268,124),268,122,'East Town','>'); lab(p,(228,136,252,142),251,141,'[Akira]','>')
p=C.im(4); lab(p,(100,36,138,47),119,46,'Museum','^',fn=dk); lab(p,(181,13,201,25),183,23,'Stadium',fn=dk); lab(p,(256,53,268,65),268,62,'Pass','>',fn=dk); lab(p,(45,98,75,110),60,107,'Warehouses','^'); lab(p,(185,95,227,107),206,105,'Security Co.','^')
if __name__=="__main__":
    for c in OUT: c.save()

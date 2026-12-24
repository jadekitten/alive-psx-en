from mkmisc import *
def tile(ps):
    T=np.zeros((32,32),int); ok=(ps.pal.astype(int).min(1)>75)&(ps.pal.astype(int).max(1)<150)&(np.ptp(ps.pal.astype(int),axis=1)<20)
    for y in range(32):
        for x in range(32):
            v=np.concatenate([ps.a[yy,x::32] for yy in range(26,172) if yy%32==y]); v=v[ok[v]]; T[y,x]=np.bincount(v).argmax()
    return T
def G(n):
    b=D1.read(f'/MGAME{n}.BIN'); ch,_=rld.chunks(b); s=rld.chunks(ch[2][4])[0]; return b,ch,s
KEEP={(1,73):[(8,24,43,61),(8,72,43,109),(8,118,43,155),(91,57,166,137),(80,152,98,170),(192,32,229,66),(192,104,229,139)],(1,74):[(13,83,31,101),(13,107,31,125),(13,133,50,170)],(1,75):[(8,32,43,69),(8,68,43,105),(8,104,43,141),(8,140,43,172)],
(2,44):[(8,24,43,61),(8,72,43,109),(8,118,43,155),(91,57,166,137),(128,135,165,172),(192,32,229,66)],(2,45):[(8,72,248,106),(96,144,147,171)],(2,46):[(8,32,43,69),(8,68,43,105),(8,104,43,141),(8,140,43,172)]}
R='~'  # text between ~ ~ is red
def put(p,x,y,t,f=TAH10):
    lt=p.near((216,216,216)); dk=p.near((56,56,56)); rd=p.near((200,0,0)) 
    for k,z in enumerate(t.split('~')):
        if not z: continue
        c=rd if k%2 else dk; m=f.mask(z)
        for dx,dy in ((1,1),(1,0),(0,1)): p.put(m,x-4+dx,y-f.sz-2+dy,c)
        x=p.text(x,y,z,p.near((248,248,248)) if k%2 else lt,f)[1]
    if x>255: print('!! game text',t,x)
def para(p,x,y,t,w,pit=11,f=TAH10):
    red=False
    for l in t.split('/'):
        cur='';L=[]
        for q in l.split(' '):
            n=cur+' '+q if cur else q
            if f.w(n.replace('~',''))>w and cur: L.append(cur); cur=q
            else: cur=n
        L.append(cur)
        for z in L:
            s=('~' if red else '')+z
            if z.count('~')%2: red=not red
            put(p,x,y,s,f); y+=pit
    return y
def page(p,T,k,tab,prev,nxt):
    A=p.a.copy(); 
    for y in range(18,182):
        for x in range(256): 
            if y<26 and x>150: continue
            p.a[y,x]=T[y%32,x%32]
    for x0,y0,x1,y1 in KEEP[k]: p.a[y0:y1,x0:x1]=A[y0:y1,x0:x1]
    p.a[:18]=A[:18]; p.a[18:26,150:]=A[18:26,150:]
    if k in((1,73),(2,44)): p.fill(92,86,96,102,p.near((0,8,8)))
    p.a[171:182,94:162]=A[171:182,94:162]; p.a[171:182,94:162]=A[171:182,94:162]
    navy=p.near((0,40,72)); act=p.near((248,248,248)); ina=p.near((0,88,168))
    for i,(x0,x1,t) in enumerate(((5,42,'Characters'),(54,103,'How to Use'),(121,148,'Details'))):
        p.fill(x0,3,x1,14,navy); p.text((x0+x1)//2,12,t,act if i==tab else ina,TAH10 if i==0 else TAH,al='^')
    g=p.near((216,216,216))
    for x0,x1,t,on in ((100,122,'Prev',prev),(133,152,'Next',nxt)): p.fill(x0,173,x1,181,g); p.text(x0+1,180,t,p.near((0,0,0)) if on else p.near((144,144,144)),TAH10)
    p.fill(3,184,253,190,g); x=60; bl=p.near((0,0,0)); y=190
    x=56; arrow(p,x,186,'○',bl) if 0 else None
    for y0 in range(182,192):
        r=p.a[y0]; 
    p.fill(3,183,253,191,g); a=p.text(128,190,'O, X or START button: close Help',bl,TAH10,al='^')
def box(p,t,f=None):
    """label with an English line below: rewrite the upper line"""
    if p.h>=24 and p.w>30:
        a=p.a; col=int(np.bincount(a.ravel()).argmax()); sep=next((y for y in range(9,p.h-3) if (a[y,4:p.w-14]!=col).mean()>.95),None)
    else: sep=None; col=int(np.bincount(p.a[2:-2,3:-3].ravel()).argmax())
    fg=max((k for k in range(16) if k!=col),key=lambda k:(p.a[3:-3,3:-3]==k).sum()); bot=sep if sep else p.h-2
    r=np.where((p.a[4:8]==fg).any(0))[0]; xr=int(r.max()); p.fill(2,2,xr-1,bot,col); L=t.split('/'); w=xr-3
    f=next((q for q in (TAH12,TAH,TAH10) if max(q.w(z) for z in L)<=w),None)
    if len(L)>1: f=TAH if f is TAH12 else f
    if not f: print('!! label',t,w,TAH10.w(t)); f=TAH10
    if len(L)==1: p.text(2+w//2,2+(bot-2+f.sz-3)//2+(f.sz>11)*0,t,fg,f,al='^')
    else:
        for i,z in enumerate(L): p.text(6,11+i*12,z,fg,f)
def yn(p,sel):
    pass
YES={}
def main():
    for n in (1,2):
        b,ch,s=G(n); P={}
        def im(i):
            if i not in P: P[i]=Pic(s[i][4])
            return P[i]
        if n==1:
            lab_={0:'Starting...',1:'Connecting',2:'*** ALERT ***',3:'Finding password',4:'Done',5:'This password is required',6:'Will you enter the code?',7:'The door lock is no longer invisible',11:'Reported to host system as abnormal activity./Connection will be cut in 30 seconds.',12:'Connect',13:'Refuse',14:'Link',15:'Running visualizer',65:'Door unlocked',71:'Head for the escape exit',72:'Connection was cut off'}
            hp=66; st=68; ti=51
        else:
            lab_={0:'Starting...',1:'Connecting',2:'Connect',3:'Refuse',4:'Link',5:'Running visualizer',38:'Time is up. The connection was cut off',39:'Door successfully unlocked',47:'Door unlocked',49:'Running the program that/unlocks the hotel doors'}
            hp=6; st=8; ti=37
        for i,t in lab_.items(): box(im(i),t)
        def strip(i,x0,t):
            p=im(i); w=p.w-3; col=int(np.bincount(p.a[2:-2,x0+2:-3].ravel()).argmax()); fg=max((k for k in range(16) if k!=col),key=lambda k:(p.a[2:-2,x0+2:-3]==k).sum()); r=np.where((p.a[4:8]==fg).any(0))[0]; x1=int(r.max())-1
            p.fill(x0,2 if p.h>11 else 1,x1,p.h-2 if p.h>11 else p.h-1,col); f=TAH if TAH.w(t)<=x1-x0-2 else TAH10
            if f.w(t)>x1-x0: print('!! strip',t,x1-x0,f.w(t))
            p.text((x0+x1)//2,p.h-3,t,fg,f,al='^')
        strip(hp,2,'See Help to read again'); strip(st,33,'Help')
        if n==1: strip(67,2,'Press O to start')
        else: strip(7,32,'to begin')
        p=im(ti); a=p.a; col=int(np.bincount(a[16:29,2:44].ravel()).argmax()); fg=max((k for k in range(16) if k!=col),key=lambda k:(a[16:29,3:44]==k).sum()); p.fill(3,16,45,30,col); p.text(4,26,'Link time',fg,TAH)
        if n==1:
            for i,sel in ((8,None),(9,0),(10,1)):
                p=im(i); a=p.a; h=p.h; mid=39
                for k,(x0,x1,t) in enumerate(((6,38,'YES'),(42,77,'NO'))):
                    y0,y1=(2,13) if h==16 or i==8 else (12,23); 
                    reg=a[y0:y1,x0:x1]; col=int(np.bincount(reg.ravel()).argmax()); fg=max((q for q in range(16) if q!=col),key=lambda q:(reg==q).sum()); p.fill(x0,y0,x1,y1,col); p.text((x0+x1)//2,y1-1,t,fg,TAH12,al='^')
        hs=(73,74,75) if n==1 else (44,45,46); T=None
        # the background tile repeats every 32 pixels
        q=im(hs[2]); T=tile(q)
        for j,i in enumerate(hs): 
            q=im(i); T=tile(im(hs[2])) if (q.clut==im(hs[2]).clut).all() else tile(q); page(q,T,(n,i),j,j>0,j<2)
        if n==1:
            p=im(73); para(p,48,32,'"Gate"/~Dungeon exit~',90); para(p,48,80,'"Daruma"/Enemy/~Less time~',43 if 0 else 60,10)
            para(p,48,126,'"Lantern"/Helper/~Stops time~',60,10); para(p,48,156,'~for a while~',60) if 0 else None; put(p,92,54,'Radar screen'); put(p,101,164,'You are here')
            para(p,192,78,'"Lucky Cat"/Helper/~More time~',62,10); para(p,192,150,'"Torii"/Code input',62,10)
            p=im(74); para(p,14,34,'When the software starts, the password for the lock is found. Combine it with your user code at the ~"Torii" gates~ in the dungeon to complete the password.',228,11)
            put(p,34,88,'White bit ->'); para(p,42,99,'~Flips~ the bit in the same place in your code.',206); put(p,34,113,'Black bit ->'); put(p,42,124,'No change. The bit stays as it is.')
            para(p,54,141,'~When the password is complete, the "Gate" appears on the map. Go there to open the door lock.~',194)
            p=im(75); para(p,48,41,'"Daruma"/A defense program of the security system. Touching it cuts your access time.',204,10); para(p,48,77,'"Torii"/The place to combine the code issued by the security system with yours.',204,10); para(p,48,115,'"Lucky Cat"/Adds a little to your access time.',204); para(p,48,149,'"Lantern"/Stops the countdown of your access time for a while.',204,10)
        else:
            p=im(44); para(p,48,32,'"Crane"/~Checkpoint~',90); para(p,48,80,'"Daruma"/Enemy/~Less time~',60,10); para(p,48,126,'"Lantern"/Helper/~Stops time~',60,10); put(p,92,54,'Radar screen'); put(p,168,160,'You are here'); para(p,192,78,'"Lucky Cat"/Helper/~More time~',62,10)
            p=im(45); para(p,10,34,'~Destroy all the "Crane" security checkers in time.~ Each has a barrier, ~broken by ramming it 3 times.~ The "Cranes" ~keep appearing and vanishing at regular intervals.~',238,11)
            # barrier band: repaint labels
            band=p.near((176,40,40)); 
            # caption row of the band: flat dithered red; copy from the empty part between the pictures
            for y in range(94,106):
                src=p.a[y-20,10:40] if 0 else None
            for y in range(92,106):
                s0=p.a[72+((y-72)%32) if 0 else y,9:39].copy(); p.a[y,40:248]=np.resize(np.concatenate([s0,s0[::-1]]),208)
            na=p.near((0,40,88)); xx=np.where((abs(p.pal[p.a[80]].astype(int)-np.array((0,40,88))).sum(1)<60))[0]
            p.fill(9,73,28,83,int(p.a[74,9])); p.text(9,82,'Wall',p.near((248,248,248)),TAH10)
            for x,t in ((60,'Stage 1'),(108,'Stage 2'),(156,'Stage 3'),(204,'Broken')): put(p,x-TAH10.w(t)//2,103,t)
            para(p,10,116,'"Darumas" move around with a ~wall~ that blocks you. Hit the Daruma or its wall and you ~take damage and lose link time.~',238,10)
            wq=p.near((216,216,216)); put(p,70,159,'Wall'); p.fill(90,156,109,157,wq); put(p,40,169,'(~Less time~)'); put(p,160,159,'Daruma'); put(p,160,169,'(~Less time~)')
            for x in range(134,158): p.a[161-(x-134)*5//24,x]=wq
            p=im(46); para(p,48,41,'"Daruma"/A defense program of the security system. Touching it cuts your access time.',204,10); para(p,48,77,'"Crane"/Eight of these make up the door lock. Clear (destroy) them all and the door opens.',204,10); para(p,48,115,'"Lucky Cat"/Adds a little to your access time.',204); para(p,48,149,'"Lantern"/Stops the countdown of your access time for a while.',204,10)
        it=[[c[3],c[4]] for c in s]
        for i,p in P.items(): it[i][1]=p.bytes()
        inner=rld.pack([tuple(x) for x in it]); 
        o=[[c[3],c[4]] for c in ch]; print(n,'inner',len(ch[2][4]),len(inner)); inner=inner+bytes(max(0,len(ch[2][4])-len(inner))); o[2][1]=inner
        r=rld.pack([tuple(x) for x in o])+bytes(4); print('MGAME',n,len(r),len(b)); open(W+f'build/files/MGAME{n}.BIN','wb').write(r.ljust(len(b),b'\0'))
        for i,p in P.items(): p.img().save(W+f'pngE/MGAME{n}_{i:03}.png')
if __name__=='__main__':
    main()
    # disc 2: "change discs" picture (16-bit)
    p=Pic(Disc(2).read('/BASE_2.TIM')); rgb=tim.rgb(p.a).astype(np.uint8).reshape(240,320,3); m=np.zeros((240,320),np.uint8); m[125:205,10:318]=(rgb[125:205,10:318].min(2)>180); m=cv2.dilate(m,np.ones((9,9),np.uint8)); r=cv2.inpaint(rgb,m,4,cv2.INPAINT_TELEA)
    im=Image.fromarray(r); d=ImageDraw.Draw(im); 
    for y,t in ((145,'Please insert Disc 2 and'),(185,'press the RESET button.')):
        for dx,dy in((2,2),(1,2),(2,1),(1,1)): d.text((160+dx,y+dy),t,font=F('arialbd',22),fill=(0,0,0),anchor='mm')
        d.text((160,y),t,font=F('arialbd',22),fill=(255,255,255),anchor='mm')
    a=np.asarray(im).astype(int)>>3; v=a[...,0]|a[...,1]<<5|a[...,2]<<10; v[v==0]=0x0421; p.a[:]=v|(p.a&0x8000); open(W+'build/files/BASE_2.TIM','wb').write(p.bytes()); im.save(W+'pngE/BASE_2.png')

from pix import *
import re,json,collections
OP=[x for x in sys.argv[1:] if x in "123456" or x=="base"] or ['1','2','3','4','5','6','base']
RED=(224,16,16); YEL=(255,214,49); LNK=(255,204,0); WHT=(255,255,255); ORG=(255,120,0)
LINK={}
BOXID={'1_6':102,'1_12':103,'2_6a':104,'2_6b':105,'2_14':106,'3_14':107,'4_12':108,'4_15':109,'4_17':110,'5_5':111}
def toks(t):
    """[(word,link?)] ; link words glued"""
    o=[]
    for q in re.split(r'(\{[^}]*\}\S*)',t):
        if q.startswith('{'):
            a,b=q[1:].split('}'); o.append((a,b))
        else: o+=[(w,None) for w in q.split()]
    return o
def flow(paras,regs,f,pitch):
    """regs: list of pages -> list of (y,x0,x1). returns placed [(page,y,x,text,link,tail)] , ok"""
    out=[]; lines=[(p,y,a,b) for p,r in enumerate(regs) for y,a,b in r]; k=0; sp=f.w(' ')
    for t in paras:
        ind=0; hang=0
        if t.startswith('='): t=t[1:]; hang=10
        if t.startswith('^') or t.startswith('>'):
            if k>=len(lines): return out,False
            p,y,a,b=lines[k]; w=f.w(t[1:]); x=(a+b-w)//2 if t[0]=='^' else b-w; out.append((p,y,x,t[1:],None,'')); k+=1; continue
        if k>=len(lines): return out,False
        x=lines[k][2]; first=True
        for w,l in toks(t):
            tw=f.w(w+(l or '')); p,y,a,b=lines[k]
            while x+tw>b:
                k+=1
                if k>=len(lines): return out,False
                p,y,a,b=lines[k]; x=a+hang
                if a+hang+tw>b: return out,False
            out.append((p,y,x,w,l is not None,l or '')); x+=tw+sp
        k+=1
    return out,True
def head(p,dt,tm):
    c=p.a[12:16].copy()
    ln=[y for y in range(9,16) if (p.a[y]!=np.bincount(p.a.ravel()).argmax()).mean()>.9][:1]
    bg=np.bincount(p.a.ravel()).argmax(); top=ln[0] if ln else 12
    p.fill(0,0,p.w,top,bg); w=p.near(WHT); p.text(66,top-3,dt,w,TAHB); p.text(172,top-3,tm,w,TAHB); return bg,w,top
def page_lines(y0,yend,pitch,hole=None,w=262):
    r=[];y=y0
    while y+10<=yend:
        x1=w
        if hole and y+10>hole[1]-1 and y-1<hole[3]: x1=hole[0]-3
        r.append((round(y),1,x1)); y+=pitch
    return r
def headline(p,L,x,y,w,cw=None):
    red,yel,wh=p.near(RED),p.near(YEL),p.near(WHT)
    for k,t in enumerate(L):
        f=[Font(*a) for a in (('verdanaz',13),('verdanaz',12),('trebucbi',13),('verdanaz',11),('trebucbi',12),('arialbi',12),('arialbi',11),('trebucbi',11),('arialbi',10))]
        q=next((z for z in f if z.w(t)+8<=w),None)
        if q is None: print('!! headline',t); q=f[-1]
        p.text(x+3,y+10,t,red if k%2==0 else yel,q,out=[yel if k%2==0 else red]); y+=14
    return y
ADS={}
def ad(n,i):
    def r(fn): ADS[(n,i)]=fn; return fn
    return r
exec(open(W+'tools/ads.py',encoding='utf8').read())
def adtop(p):
    """y of ad frame"""
    return None
AT={(1,6):89,(1,8):101,(1,11):101,(1,14):43,(1,16):51,(2,10):65,(2,15):52,(4,9):62,(4,20):81}
def clean(p,boxes,thr=205):
    """take white lettering and its shadow out of a photo"""
    import cv2
    rgb=p.pal[p.a].astype('u1').copy(); m=np.zeros(p.a.shape,'u1')
    for x0,y0,x1,y1 in boxes: b=rgb[y0:y1,x0:x1].min(2)>thr; m[y0:y1,x0:x1]=b
    k=np.zeros((5,5),'u1'); k[1:5,1:5]=1; m=cv2.dilate(m,np.ones((3,3),'u1')); m|=np.roll(np.roll(m,1,0),1,1)
    out=cv2.inpaint(rgb,m,3,cv2.INPAINT_TELEA); pal=p.pal.astype(int); ok=np.array([c!=0 for c in p.clut])
    for y,x in zip(*np.nonzero(m)): d=((pal-out[y,x].astype(int))**2).sum(1); d[~ok]=1<<30; p.a[y,x]=d.argmin()
def label(p,x,y,t):
    x=max(TAH10.w(t)//2+3,min(p.w-3-TAH10.w(t)//2,x)); p.text(x,y,t,p.near(WHT),TAH10,out=int(p.near((8,8,8))),al='^')
def news(n):
    C=Cont(f'/DATA/NEWSD{n}.RLD'); arts=[];cur=None
    for l in open(W+'text/news.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l.startswith('@'):
            m=re.match(r'@NEWSD(\d) (\d+)-(\d+) \| ([^|]*?) \| ([^|]*?)(?: \| (\w+))?$',l); cur=None
            if m[1]==str(n): cur=dict(p=list(range(int(m[2]),int(m[3])+1)),d=m[4],t=m[5],o=m[6],h=[],b=[]); arts.append(cur)
        elif cur is not None and l and l[0]!=';': (cur['h'] if l[0]=='#' else cur['b']).append(l.lstrip('#').translate(ST))
    for A in arts:
        P=[C.im(i) for i in A['p']]; H=[]
        for k,p in enumerate(P):
            bg,w,top=head(p,A['d'],A['t']); a=AT.get((n,A['p'][k]),p.h)
            keep=None
            if k==0 : keep=p.a[top+1:34].copy()
            if k==0 :
                gr=np.array([c[1]>c[0] and c[1]>=c[2]+20 for c in p.pal.astype(int)]); bad=~gr[keep]; bad[:28-top-1]=False; keep[bad]=bg
            old=p.a.copy(); p.fill(0,top+1,p.w,a,bg)
            if k==0: p.a[top+1:34]=keep
            H.append((bg,w,top,a))
        bg,w,top,a=H[0]
        if A['o']=='photo':
            y=headline(P[0],A['h'],2,34,258); A['b'].remove('~'); regs0=[[]]
        else:
            y=headline(P[0],A['h'],0,37,146); regs0=None
        best=None
        for f,pitch in ((TAH,12),(TAH,11.6),(TAH,11),(TAH10,11),(TAH10,10.5),(TAH10,10)):
            regs=[]
            for k,p in enumerate(P):
                yend=H[k][3]
                if k==0:
                    if regs0 is not None: regs.append([]); continue
                    regs.append(page_lines(y+2,yend,pitch,(148,41,260,121)))
                else: regs.append(page_lines(H[k][2]+4,yend,pitch,(162,41,258,121) if A['o']=='hole2' else None))
            pl,ok=flow(A['b'],regs,f,pitch)
            if ok:
                want=[k for k in BOXID if k.rstrip('ab')in [f'{n}_{i}' for i in A['p']]]; got=[f'{n}_{A["p"][q[0]]}' for q in pl if q[4]]
                if sorted(k.rstrip('ab') for k in want)!=sorted(got): print('  link page',want,got); best=best or (f,pitch,pl); continue
                best=(f,pitch,pl); break
        if not best: print('!! overflow',n,A['p'],A['h'][0]); continue
        f,pitch,pl=best; used=max(q[0] for q in pl)+1
        print(n,A['p'],'font',f.sz,pitch,'pages used',used,'/',len(P),'' if used==len(P) or A['p'][-1] in [q[1] for q in AT if q[0]==n] else '** empty last page')
        for pg,yy,x,t,l,tail in pl:
            p=P[pg]; c=p.near(LNK) if l else p.near(WHT)
            a,b=p.text(x,yy+9,t,c,f)
            if tail: p.text(b,yy+9,tail,p.near(WHT),f)
            if l: LINK[f'{n}_{A["p"][pg]}'+({'ABC':'a','Yok':'b'}[t[:3]] if (n,A['p'][pg])==(2,6) else '')]=(a-1,yy-2,b+1,yy+13)
        for k,i in enumerate(A['p']):
            if (n,i) in ADS: ADS[(n,i)](P[k])
    if n==1:       # the four mayors: names written over the photo
        p=C.im(2); clean(p,[(24,3,58,35),(76,3,110,35),(3,48,34,79),(59,48,91,79)])
        for x,y,L in ((41,12,('Mayor B','Kuniaki','Ota (49)')),(94,12,('Mayor D','D. Dojima','(50)')),(17,57,('Mayor C','Chizuko','Chono (48)')),(73,57,('Mayor E','E. Ejima','(47)'))):
            for k,z in enumerate(L): label(p,x,y+10*k,z)
    if n==4:
        p=C.im(3); clean(p,[(5,59,112,79)]); label(p,56,67,'Photo not related'); label(p,56,77,'to the article')
    if n==5:       # money diagrams
        p=C.im(2); clean(p,[(49,26,80,40),(166,26,198,40),(4,48,35,61),(39,64,71,77),(80,61,124,74),(119,32,174,51),(157,62,218,77),(212,48,243,61)],150)
        for x,y,z in ((64,37,'Mayor C'),(181,37,'Mayor D'),(20,58,'Mayor B'),(55,75,'Mayor A'),(102,72,'7th Man'),(146,42,'Central'),(148,52,'Ace Bank'),(189,74,'Police Chief'),(227,58,'Mayor E')): label(p,x,y,z)
        p=C.im(4); clean(p,[(9,75,64,86),(68,61,124,80),(189,75,235,86)],140)
        for x,y,z in ((36,85,'Police Chief'),(97,69,'Central'),(97,79,'Ace Bank'),(212,85,'7th Person')): label(p,x,y,z)
    if n==3: messages(C)
    C.save()
def messages(C):
    cur=None;A=[]
    for l in open(W+'text/msg.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l.startswith('@M'): a,b=l[3:].split('-'); cur=dict(p=list(range(int(a),int(b)+1)),b=[]); A.append(cur)
        elif l and l[0]!=';': cur['b'].append(l.translate(ST))
    for M in A:
        P=[C.im(i) for i in M['p']]
        for p in P: p.fill(0,16,p.w,p.h,np.bincount(p.a[20:].ravel()).argmax())
        for f,pitch in ((TAH,12),(TAH,11.6),(TAH,11),(TAH10,11),(TAH10,10.5)):
            regs=[page_lines(17,p.h,pitch,(188,13,268,141) if M['p'][0]==20 and k==0 else None) for k,p in enumerate(P)]
            pl,ok=flow(M['b'],regs,f,pitch)
            if ok: break
        else: print('!! msg overflow',M['p'])
        print('msg',M['p'],f.sz,pitch,max(q[0] for q in pl)+1)
        for pg,yy,x,t,l,tail in pl: P[pg].text(x,yy+9,t,P[pg].near(WHT),f)
def base():
    C=Cont('/DATA/NEWSBASE.RLD'); cur=None; A=[]; S={}; Bx={}
    for l in open(W+'text/newsbase.txt',encoding='utf8'):
        l=l.rstrip('\n').translate(ST)
        if l.startswith('@N'): m=re.match(r'@N (\d+)-(\d+)(.*)',l); cur=dict(p=list(range(int(m[1]),int(m[2])+1)),b=[],h=[],o=m[3]); A.append(cur); mode='n'
        elif l.startswith('@'): mode=l[1]
        elif not l or l[0]==';': continue
        elif mode=='n': (cur['h'] if l[0]=='#' else cur['b']).append(l.lstrip('#'))
        else: k,t=l.split('|',1); (S if mode=='L' else Bx)[int(k)]=t
    L2=Cont('/DATA/NEWSL1.RLD')
    for M in A:
        P=[C.im(i) for i in M['p']]
        for p in P: q=np.bincount(p.a.ravel()).argmax(); 
        groups=[(M['b'],P)]
        if 'dolly' in M['o']: k=M['b'].index('%'); groups=[(M['b'][:k],P[:3]),(M['b'][k+1:],P[3:])]
        for body,PP in groups:
            y0=[4]*len(PP)
            for p in PP: p.bg=np.bincount(p.a.ravel()).argmax(); 
            if PP[0] is P[0] and M['h']:
                p=P[0]; p.fill(0,0,p.w,p.h,p.bg); y0[0]=headline(p,M['h'],0,2,126)+4
            else: PP[0].fill(0,0,PP[0].w,PP[0].h,PP[0].bg)
            for p in PP[1:]: p.fill(0,0,p.w,p.h,p.bg)
            for f,pitch in ((TAH,12),(TAH,11.5),(TAH,11),(TAH10,11),(TAH10,10.5),(TAH10,10)):
                regs=[page_lines(y0[k],p.h,pitch,None,p.w-2) for k,p in enumerate(PP)]; pl,ok=flow([b.replace('!-','^-') for b in body],regs,f,pitch)
                if ok: break
            else: print('!! base overflow',M['p'])
            print('base',M['p'],f.sz,pitch,'pages',max(q[0] for q in pl)+1,'/',len(PP))
            for pg,yy,x,t,l,tail in pl: PP[pg].text(x,yy+9,t,PP[pg].near(WHT),f)
    for i,t in S.items():
        p=C.im(i); p.a[:]=np.bincount(p.a.ravel()).argmax(); f=next((z for z in (TAH13,TAH12,TAH) if z.w(t)<=p.w-2),None)
        if not f: print('!! strip',i,t,TAH.w(t)); f=TAH
        p.text(1,12,t,p.near(WHT),f)
    for i,t in Bx.items():
        p=C.im(i); wh=p.near(WHT); m=p.a==wh; m[:2]=m[-2:]=False; m[:,:2]=m[:,-2:]=False
        for y in range(p.h):
            r=p.a[y][~m[y]]; r=r[r!=wh]; p.a[y][m[y]]=np.resize(r,m[y].sum())
        p.text(p.w//2,10,'Filed under',wh,TAH,al='^'); p.text(p.w//2,20,'"'+t+'"',wh,TAH,al='^')
    # category label
    p=C.im(0); box=p.a[2:22,2:45]; w=p.near((40,40,40)); 
    sub=p.a[:, 3:5].copy()
    for y in range(3,21): p.a[y,4:44]=np.resize(p.a[y,2:4],40)
    p.text(23,15,'Category',p.near((8,8,8)),TAH10,al='^')
    exec(open(W+'tools/nbpics.py',encoding='utf8').read(),dict(globals(),C=C))
    C.items[108],C.items[109]=C.items[109],C.items[108]
    json_links=json.load(open(W+'build/links_raw.json'))
    red=None
    for k,(x0,y0,x1,y1) in json_links.items():
        i=BOXID[k]; p=C.im(i); r=1 if i!=0 else 1; p.a[:]=np.bincount(p.a.ravel()).argmax(); c=p.near((248,0,0)); w=min(p.w,x1-x0); h=min(p.h,y1-y0)
        if x1-x0>p.w: print('!! box',k,x1-x0,p.w)
        p.fill(0,0,w,1,c);p.fill(0,h-1,w,h,c);p.fill(0,0,1,h,c);p.fill(w-1,0,w,h,c)
    C.save()
if __name__=='__main__':
    for o in OP:
        if o!='base': news(int(o))
    import os
    if LINK:
        f=W+'build/links_raw.json'; J=json.load(open(f)) if os.path.exists(f) else {}; J.update(LINK); json.dump(J,open(f,'w')); print(J)
    if 'base' in OP: base()

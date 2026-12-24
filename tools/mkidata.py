from pix import *
from erase import *
import re
from mknews import flow,page_lines
lum=lambda s:s.sum(2)/3
B=[];cur=None
for l in open(W+'text/idata.txt',encoding='utf8'):
    l=l.rstrip('\n').translate(ST)
    if l.startswith('@'):
        a,b=(l.split('|',1)+[''])[:2]; q=a[1:].split(); cur=dict(k=q[0],f=q[1],p=[int(x) for x in q[2:]],t=b.strip(),b=[]); B.append(cur)
    elif cur and l and l[0]!=';': cur['b'].append(l)
CC={}
def C(f): 
    if f not in CC: CC[f]=Cont(f'/IDATA/{f}.RLD')
    return CC[f]
DB=Font('tahoma',11)
def fitflow(paras,regs,what):
    for f,pitch in ((TAH12,14),(TAH12,13),(TAH,13),(TAH,12),(TAH,11.5),(TAH,11),(TAH10,11),(TAH10,10.5)):
        pl,ok=flow(paras,[page_lines(a,b,pitch,None,268) for a,b in regs],f,pitch)
        if ok: return f,pitch,pl
    print('!! overflow',what); return f,pitch,pl
def dtext(p,x,y,parts):
    for t,c in parts: x=p.text(x,y,t,c,TAH)[1]
    return x
for b in B:
    P=[C(b['f']).im(i) for i in b['p']]
    if b['k'] in 'PM':
        for k,p in enumerate(P):
            bg=int(np.bincount(p.a[22:].ravel()).argmax()); wh=p.near((248,248,248)); 
            for y in range(2,21): p.a[y,3:108]=p.a[y,110 if b['k']=='P' else 109]
            hi,lo=p.near((176,184,248)),p.near((64,64,176))
            p.text(6,15,'Profile' if b['k']=='P' else 'Communication Data',hi,Font('verdanab',10) if b['k']=='P' else Font('tahomabd',10),out=[p.near((8,8,8)),lo])
            p.fill(18 if k==0 else 2,22,270,38,bg); p.fill(2,38,270,141,bg)
            if k==0:
                f=next((f for f in (TAH12,TAH,TAH10) if f.w(b['t'])<=250)); p.text(18,35,b['t'],wh,f)
        body=[l[2:] for l in b['b']] if b['k']=='M' else b['b']
        f,pitch,pl=None,None,None
        for f,pitch in ((TAH12,14),(TAH12,13),(TAH,13),(TAH,12),(TAH,11.5),(TAH,11),(TAH10,11)):
            # flow each paragraph in turn so that colours are kept
            regs=[page_lines(43 if k==0 else 25,140,pitch,None,266) for k in range(len(P))]; out=[]; ok=True
            lines=[(k,r) for k,R in enumerate(regs) for r in R]; n=0
            for l,t in zip(b['b'],body):
                col='y' if b['k']=='M' and l[0]=='y' else 'w'
                for z in wrap(t,f,262):
                    if n>=len(lines): ok=False; break
                    k,(y,_,_)=lines[n]; out.append((k,y,z,col)); n+=1
                if not ok: break
            if ok: break
        if not ok: print('!! overflow',b['f'],b['p'])
        used=max(o[0] for o in out)+1
        if used<len(P): print('  short',b['f'],b['p'],used)
        for k,y,z,c in out: P[k].text(4,y+10,z,P[k].near((248,248,248)) if c=='w' else P[k].near((248,192,24)),f)
    elif b['k']=='S':
        j=b['b'].index('~'); sp=b['b'][:j]; body=b['b'][j+1:]
        for k,p in enumerate(P):
            wh=p.near((248,248,248)); x0=96
            # spec column: gradient rows, copied from the clean part of the row (right of the text)
            top={'ID06':4}.get(b['f'],1)
            for y in range(top,72):
                r=p.a[y]; rgb=p.pal[r].astype(int); a=98 if y>16 else {'ID305':103,'ID306':103,'ID06':112,'ID02':98}.get(b['f'],150)
                if y<=16 and b['f'] in('ID307','ID10','ID303','ID03'): a=165
                for q in (0,1):
                    xs=np.arange(a+(a+q)%2,270,2); v=r[xs]; g=v[rgb[xs].sum(1)<330]; g=g if len(g) else v; r[xs]=np.bincount(g).argmax()
            for y in range(74,141):
                r=p.a[y]; rgb=p.pal[r].astype(int); L=rgb.sum(1)/3; good=[x for x in range(3,269) if L[x]<75]
                for x in range(3,269):
                    if L[x]>=75: c=min((q for q in good if (q-x)%2==0),key=lambda q:abs(q-x)); r[x]=p.a[y,c]
            t0=20 if b['f']!='ID06' else 14; pit=12
            for n,l in enumerate(sp):
                a,v=l.split('\t'); y=t0+8+n*pit; p.text(102,y,a,wh,TAH)
                for m,z in enumerate(wrap(v,TAH,112)): p.text(154 if b['f']!='ID02' else 156,y+m*11,z,wh,TAH)
        
        f,pitch,pl=None,None,None
        for f,pitch in ((TAH12,14),(TAH,13),(TAH,12),(TAH,11.5),(TAH,11),(TAH10,11),(TAH10,10.5)):
            pl,ok=flow(body,[[(y,5,264) for y,_,_ in page_lines(77,140,pitch,None,264)] for _ in P],f,pitch)
            if ok: break
        if not ok: print('!! overflow',b['f'])
        if max(q[0] for q in pl)+1<len(P): print('  short',b['f'],max(q[0] for q in pl)+1)
        for pg,y,x,t,l,tl in pl: P[pg].text(x,y+9,t,P[pg].near((248,248,248)),f)
    elif b['k']=='C':
        p=P[0]; p.a[:]=4; X=110; Y=28; k,t=b['t'][0],b['t'][2:].split('|'); G,R,H=1,2,3
        def L(n,*a): dtext(p,X,Y+12*n,a)
        if k=='A':
            L(0,('Specimen no.: ',H),(t[0],R)); L(1,('Physical values',H)); 
            for n,(a,v) in enumerate(zip(('Height','Weight','Lung capacity','Pulse'),t[1:5])): L(2+n,(f'{a}: {v}',G))
            L(7,('Physical abilities',H)); L(8,('Jumping: '+t[5],G)); L(9,('Reflexes: '+t[6],G))
        elif k=='B':
            for n,(a,v) in enumerate(zip(('Stamina','Combat ability','Killing ability'),t)): L(n,(f'{a}: {v}',G))
            L(4,('Mental values',H))
            for n,(a,v) in enumerate(zip(('IQ','Language','Mathematics','Perception','Secrecy'),t[3:])): L(5+n,(f'{a}: {v}',G))
        elif k=='D':
            for n,(a,v) in enumerate(zip(('Emotional expression','Emotional control','Adaptability'),t)): L(n,(f'{a}: {v}',G))
            L(4,('Problem values',H))
            for n,(a,v) in enumerate(zip(('Obedience','Defiance','Illnesses','Mental breakdowns'),t[3:])): L(5+n,(f'{a}: {v}',G))
        elif k=='K':
            L(0,('Medical chart',H)); n=1
            for z in wrap('Aptitude: '+t[0],TAH,158)+wrap(t[1],TAH,158): L(n,(z,G)); n+=1
            L(n+1,('Times produced: '+t[2],G))
        elif k=='S':
            rows=[('Specimen: '+t[0],G),None,('Born: '+t[2],G),('Clone index: '+t[3],G)]
            if 'N' in t[4]: rows.append(('Pain nerves surgically removed',G))
            if 'H' in t[4]: rows.append(('Heart defect; pacemaker fitted',G))
            rows+=[('Maker: Ryou Urata',G),('Parent cell: '+t[5],G),('Career: '+t[6],G)]
            for n,q in enumerate(rows): 
                if q: 
                    if TAH.w(q[0])>160: print('!! wide',q[0],TAH.w(q[0]))
                    L(n,q)
            L(1,('Specimen no.: ',G),(t[1],R)); n=len(rows); L(n,('Captured: ',G),(t[7],R)); 
            if t[8]=='D': L(n+1,('Died: ',G),('Jan. 11, 2003',R))
        elif k=='E': L(0,('Died: ',G),('Jan. 11, 2003',R))
exec(open(W+'tools/idpics.py',encoding='utf8').read())
for c in CC.values(): c.save()

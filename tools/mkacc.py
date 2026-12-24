"""PDA call strips"""
from pix import *
import re
def run(n):
    C=Cont(f'/DATA/ACCESS{n}.RLD'); bad=0; un=set(range(len(C.items)))
    for l in open(W+f'text/acc{n}.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]==';' or '|' not in l: continue
        i,t=l.split('|',1); i=int(i); t=t.translate(ST); p=C.im(i); un.discard(i)
        if i==2:           # signal gauge: keep the green panel and the bar, change only the caption
            z=p.a[:,2:43].copy(); lum=p.pal[z].sum(2); ink=p.a[4:16,2:43].ravel()[p.pal[p.a[4:16,2:43]].sum(2).argmin()]
            for y in range(4,18):
                ok=z[y][lum[y]>150]
                if len(ok): m=z[y]; d=lum[y]<=150; m[d]=np.resize(ok,d.sum())
            p.a[:,2:43]=z; p.text(4,14,t,ink,TAH); continue
        bg=np.bincount(p.a.ravel()).argmax(); cnt=np.bincount(p.a.ravel(),minlength=16)
        ink=max((k for k in range(16) if k!=bg and p.clut[k]&0x7fff and cnt[k]),key=lambda k:cnt[k],default=0)
        p.a[:]=bg
        if '||' in t or p.w==224 and p.h==48:
            o=t.split('||'); H=p.h//len(o)
            for k,q in enumerate(o):
                q=q.strip(); L=q.split(' / ') if ' / ' in q else wrap(q,TAH12,188); f=TAH12
                if len(L)>2 or max(map(f.w,L))>188: f=TAH; L=wrap(q.replace(' / ',' '),f,188)
                if len(L)*12>H: print('!!',n,i,'choice too long',q); bad+=1
                y=H*k+(H-len(L)*12)//2+10-(3 if k and len(L)>1 else 0)
                for j,z in enumerate(L): p.text(20 if j else 14,y,z,ink,f,al='<'); y+=12
            continue
        al='<'
        if t[0] in '^>': al=t[0]; t=t[1:]
        rows=p.h//16; f=TAH12; P=[x.strip() for x in t.split(' / ')]
        if p.w<200:       # name / label strips
            f=TAH12 if TAH12.w(t)<=p.w-2 else TAH
            if f.w(t)>p.w: print('!!',n,i,'label too wide',t); bad+=1
            p.text(0 if al=='<' else p.w//2,12,t,ink,f,al=al); continue
        def lay(f): return sum([wrap(x,f,p.w-2) for x in P],[])
        L=lay(f); pitch=16
        if len(L)>rows:
            L2=sum([wrap(x,f,p.w-2) for x in [' '.join(P)]],[])
            if len(L2)<=rows: L=L2
            else:
                f=TAH; L=lay(f)
                if len(L)>rows: L=wrap(' '.join(P),f,p.w-2)
                if len(L)>rows:
                    pitch=p.h/len(L)
                    if pitch<12: print('!!',n,i,rows,len(L),t); bad+=1
        for k,z in enumerate(L):
            y=round(k*pitch)+12 if pitch==16 else round(k*pitch)+10
            p.text({'<':0,'^':p.w//2,'>':p.w}[al],y,z,ink,f,al=al)
    print('untouched',sorted(un),'bad',bad); C.save()
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    with ProcessPoolExecutor(3) as X: list(X.map(run,(1,2,3)))

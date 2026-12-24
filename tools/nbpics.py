from erase import *
lum=lambda s:s.sum(2)/3
for i,(b,a,n) in {65:('June 20, 1964','56','A68121350'),66:('June 20, 1993','27','G73004569'),67:('May 12, 1970','49','A15003538'),68:('Unknown','Unknown','G54960333')}.items():
    p=C.im(i)
    for y0 in (66,80,94): erase(p,(6,y0,126,y0+13),lambda s:lum(s)<98,1,noise=5,seed=y0)
    c=min((i for i in range(len(p.clut)) if p.clut[i]!=0),key=lambda i:p.pal[i].astype(int).sum())
    for y,l,v in ((77,'Born',b),(91,'Age',a),(105,'ID no.',n)): p.text(10,y,l,c,TAH); p.text(46,y,v,c,TAH)
def cap(p,boxes,lines):
    w=p.near((248,248,240)); g=p.near((8,64,24))
    for bx in boxes: erase(p,bx,lambda s:((s.min(2)>150)&(s.max(2)-s.min(2)<70))|((s[...,1]>s[...,0]+12)&(s[...,1]>s[...,2]+5)),2,noise=4)
    for x,y,t,f,al in lines: p.text(x,y,t,w,f,al=al,out=[g,g])
B=lambda n:Font('timesbd',n)
cap(C.im(93),[(18,80,108,104)],[(68,100,'ABC Bomb',B(20),'^')])
cap(C.im(95),[(6,68,48,86),(10,82,74,106)],[(10,84,'Area A',B(15),'<'),(12,102,'Electric Town',B(18),'<')])
cap(C.im(99),[(4,84,112,106)],[(66,101,'Cloning Technology',B(13),'^')])
cap(C.im(101),[(6,68,50,86),(12,82,104,106)],[(10,84,'Area A',B(15),'<'),(14,102,'Museum',B(20),'<')])

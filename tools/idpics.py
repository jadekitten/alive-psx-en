red=lambda s:(s[...,0]>s[...,1]+35)&(s[...,0]>s[...,2]+12)
def title(f,i,box,x,y,t,fn=('arialbd',14)):
    p=C(f).im(i); erase(p,box,red,1); p.text(x,y,t,p.near((168,16,48)),Font(*fn))
for i in (0,1): title('ID02',i,(17,2,88,17),17,14,'PEEP NECK',('arialbd',13)); title('ID304',i,(17,2,62,17),18,14,'W EDGE'); title('ID306',i,(78,2,190,17),81,14,'MICRO UZI')
title('ID305',0,(103,2,200,17),106,14,'ROCKET LAUNCHER',('arialbd',11))
p=C('ID205').im(3); wh=p.near((224,224,224))
for box,x,y,t in (((110,44,214,58),112,55,'Interdependent data'),((110,57,190,67),112,65,'check. Unanalyzable.'),((100,66,142,79),102,77,'Casing'),((110,79,190,90),112,87,'Titanium alloy'),((100,93,173,104),102,101,'Interface')):
    erase(p,box,lambda s:(s.min(2)>78)&~((s[...,0]>s[...,1]+30)),1); 
for box,x,y,t in (((110,44,214,58),112,55,'Interdependent data'),((110,57,190,67),112,65,'check. Unanalyzable.'),((100,66,142,79),102,77,'Casing'),((110,79,190,90),112,87,'Titanium alloy'),((100,93,173,104),102,101,'Interface')): p.text(x,y,t,wh,TAH10)
# death date on the ORIGINAL DATA 1 cards: January 11, as the calls, the news and the story say
for f,i,c0 in (('ID11_1',6,182),('ID201_1',1,182),('ID203_1',1,182),('ID204_1',9,181),('ID301_1',7,182)):
    p=C(f).im(i); L=p.pal[p.a].astype(int).sum(2)//3; cols=L[74:78].mean(0)
    # find the narrow gap pattern: 0 = two dark stems, then the 1
    d=[x for x in range(178,192) if (L[74:78,x]<60).sum()>=3]; a=d[0]; b=d[-1]; one=p.a[70:83,b-2:b+1].copy()
    erase(p,(a-1,71,b-2,81),None); p.a[70:83,b-6:b-3]=one; print(f,d)

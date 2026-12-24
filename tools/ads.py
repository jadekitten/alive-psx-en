# ad boxes: each fn(p) repaints the inside of one advertisement.  shared palette: 0 white 1 red 2 orange 3 amber 4 gold 5 lime 6 pale green 7 green 8 olive 9 dark green 10 mid green 12 pale cyan 13 slate 14 navy 15 black
def XF(n,s): return Font(n,s)
@ad(1,6)
def _(p):
    p.fill(4,94,260,134,15); p.fill(6,96,258,133,2)
    p.text(132,107,'Today, You Protect Yourself!',5,XF('verdanab',12),al='^',out=9)
    p.text(132,120,'From alarms to armored cars: all your defense needs',0,TAH10,al='^'); p.text(18,132,'EMPEROR TRADING',5,TAHB,out=9); p.text(246,132,'TEL. 386-WEAPON',5,TAH,al='>',out=9)
@ad(1,8)
def _(p):
    p.fill(3,103,261,136,15) ; p.text(132,113,'We support up-and-coming companies.',5,TAH,al='^'); p.text(132,123,'Pioneer in low-interest, well-informed startup loans',5,TAH10,al='^')
    p.text(8,134,'VENTURE FINANCE',12,XF('trebucbi',12),out=13); p.text(256,134,'TEL. 563-TROUBLE?',12,TAH10,al='>')
@ad(1,11)
def _(p):
    p.fill(3,101,261,136,15)
    for y in range(103,136):
        for x in range(8,46):
            d=((x-26)/18)**2+((y-119)/16.5)**2
            if d<=1: p.a[y,x]=12 if d>.86 else (11 if ((x*3+y*2)%17<8) else 8)
    p.text(30,116,'Young Power, Protect',2,XF('trebucbi',13),out=9); p.text(30,131,'Your Community!',2,XF('trebucbi',13),out=9)
    p.text(258,113,'Camera installers',1,TAH10,al='>'); p.text(258,123,'wanted! Safety Zone',1,TAH10,al='>'); p.text(258,133,'TEL. 486-SAFECITY',1,TAH10,al='>')
@ad(1,14)
def _(p):
    p.fill(6,51,258,64,15); p.fill(8,58,34,60,2); p.fill(150,58,254,60,2); p.text(92,62,'To Relieve Your Stress',2,TAH,al='^'); p.fill(6,99,258,135,15)
    p.text(132,109,'Pick from both sexes. Hidden-camera play available.',3,TAH,al='^'); p.text(132,123,'TEL. 756-LetsPINK',1,TAH12,al='^')
@ad(1,16)
def _(p):
    k=p.a[80:97].copy(); p.fill(3,55,261,133,15); p.text(132,67,'LOW-COST TREATMENT',12,XF('trebucbd',12),al='^',out=14)
    p.text(132,79,'For every illness that city life brings',2,TAH,al='^'); p.text(132,94,'General Welfare Hospital',2,XF('trebucbd',15),al='^',out=1)
    for x in (8,20,236,248): p.a[82:93,x:x+11]=k[4:15,12:23]
    p.text(132,107,'Pediatrics, Gynecology, Surgery, ENT, Eyes, Dentistry,',0,TAH10,al='^'); p.text(132,118,'Cosmetic Surgery, Psychiatry, Video Neurology',0,TAH10,al='^'); p.text(132,131,'TEL. 887-HEALTHY',1,TAH,al='^')
@ad(2,10)
def _(p):
    s=p.a[69:134].copy(); p.fill(3,69,261,134,15)
    for x in range(138,152):       # the spray can
        for y in range(72,133):
            p.a[y,x]=(3 if x in(140,141) else 2) if y<90 else (12 if y<94 else (10 if x in(140,141) else 9 if (y//4)%2 else 8))
    im=Image.new('1',(130,60)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((4,30),'Drive off gropers',font=F('trebucbd',12),fill=1,anchor='ls'); d.text((4,44),'and thugs with',font=F('trebucbd',12),fill=1,anchor='ls'); m=np.asarray(im.rotate(16,expand=False,fillcolor=0))
    p.put(m,6,70,7)
    for x in range(8,110): y=132-round((x-8)*.29); p.a[y:y+2,x]=10
    p.text(146,121,'SPRAY-HIGH',2,XF('trebucbi',22),al='^',out=[15,1]); p.text(256,86,'Small, light',12,TAH,al='>'); p.text(256,131,'TEL. 333-SPRAY',2,TAH,al='>')
@ad(2,15)
def _(p):
    p.fill(3,54,261,134,15); p.text(132,64,'The last word in vehicle protection for sudden accidents!',2,TAH10,al='^'); p.text(12,78,'The external air bag',7,XF('trebucbd',12),out=9)
    p.text(132,98,'OUTSIDE SHELL-GUARD',1,XF('trebucbi',19),al='^',out=[15,10]); p.text(256,111,'Repairing your car costs more',3,TAH,al='>'); p.text(256,121,'than repairing you!',3,TAH,al='>')
    p.text(132,132,'NATIONAL CAR STATION   TEL. 444-LOVECAR',2,TAH10,al='^')
@ad(4,9)
def _(p):
    p.fill(5,64,68,134,15); p.fill(4,64,260,83,15); p.fill(119,64,261,134,15); p.text(20,77,'HAVE YOU SEEN THIS MAN?',4,XF('verdanab',12))
    for k,t in enumerate(('Height 178 cm','Weight 75 kg','Age 34')): p.text(5,94+12*k,t,12,TAH10)
    p.text(122,92,'Went into CLUB PINK on',12,TAH); p.text(122,103,'Aug. 8, 2019. Missing since.',12,TAH); p.text(122,116,'Call 596-LOOK LOVE',3,TAHB); p.text(122,130,'Charity: BLUE BIRD',10,TAHB)
@ad(4,20)
def _(p):
    p.fill(3,83,261,134,15); p.text(132,94,'KIDNEYS, LIVERS: WE BUY ANYTHING!',3,TAHB,al='^'); p.text(132,106,'Come as you are, go home with 3 months\' pay...',12,TAH,al='^'); p.text(132,118,'Call us right now!',1,TAH12,al='^')
    p.text(8,132,'BODY CHANGE COMPANY',0,TAHB,out=1); p.text(256,132,'TEL. 568-CHANGE',1,TAH,al='>')

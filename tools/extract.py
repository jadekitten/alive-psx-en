"""extract.py: orig/disc1.bin -> orig/exe1.bin, orig/score.bin (the program and the scenario; the same on all three discs)"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from iso import Disc,R
D=Disc(1); o=os.path.dirname(R)
for p,n in ((next(x for x in D.files if x.startswith('/SLPS')),'exe1.bin'),('/SCORE.BIN','score.bin')):
    b=D.read(p)[:D.files[p][1]]; open(f'{o}/{n}','wb').write(b); print(n,len(b))

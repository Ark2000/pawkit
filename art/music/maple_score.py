# "Maple" - 32 bars, G major, 76 BPM with breathing at phrase ends. Times in beats.
BPM=76
P={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def m(s): return P[s[:-1]]+12*(int(s[-1])+1)
def line(bar,text,vel=.6):
    """'B4:1.5 C5:.5 -:1' from the start of a bar -> notes; ^ louder, _ softer"""
    t=(bar-1)*4; out=[]
    for w in text.replace('|',' ').split():
        n,d=w.split(':'); d=float(d); v=vel
        while n[-1] in '^_': v+= .1 if n[-1]=='^' else -.1; n=n[:-1]
        if n!='-': out.append((t,d,m(n),v))
        t+=d
    return out
guitar=(
 line(1,'B4:1.5 C5:.5 D5^:2 | A4:2.5 -:.5 G4_:.5 A4:.5 | B4^:1.5 A4:.5 G4:1 E4_:1 | F#4:3 -:1',.62)+
 line(5,'G4:1 B4^:1.5 A4:.5 G4:1 | D4_:1 G4:1 B4:2 | C5^:1.5 B4:.5 A4:1 E4_:1 | G4:2 F#4_:1.5 -:.5',.62)+
 # small answers while the cello sings
 line(10,'-:3 A4_:.5 D5:.5',.5)+line(12,'-:2 D5_:.5 F#5:.5 E5_:1',.5)+line(14,'-:2.5 G4:.5 B4_:.5 D5:.5',.5)+line(16,'-:2 A4:.5 D5:.5 F#5_:1',.5)+
 line(18,'-:3 A4_:.5 D5:.5',.5)+line(20,'-:1.5 B4:.5 D5:.5 G5^:1 F#5_:.5',.5)+line(22,'-:3 F#4:.5 A4_:.5',.5)+
 line(25,'B4:1.5 C5:.5 D5^:2 | A4:2 F#5_:.5 E5:.5 D5_:1 | E5^:1.5 D5:.5 B4:1 G4_:1 | A4:1 F#4_:2 -:1',.64)+
 line(29,'E4:.5 G4:.5 B4^:1.5 A4:.5 G4:1 | D4_:1 A4:.5 B4:2.5 | C5^:1 B4:1 A4:1 G4_:1 | A4:2.5 -:1.5',.58))
cello=(
 line(1,'G3__:2.5',.5)+
 line(7,'-:2 E3_:2 | D3:3.5 -:.5',.42)+
 line(9,'B3:1.5 C4:.5 D4:1 G4^:1 | F#4^:1.5 E4:.5 D4:1.5 -:.5 | E4:1 D4:.5 B3:1.5 A3_:.5 G3:.5 | A3:1 F#3_:2.5 -:.5',.6)+
 line(13,'G3:.5 A3:.5 B3:1 E4^:1.5 D4:.5 | D4:1 B3_:2.5 -:.5 | C4:1 B3:.5 A3:1.5 G3:1 | A3_:3 -:.5 D4:.5',.6)+
 line(17,'E4^:2.5 D4:.5 E4:.5 G4^:.5 | F#4^:2 E4:1 D4_:1 | D4:1.5 E4:.5 F#4^:1 A4^:1 | G4:3 -:1',.66)+
 line(21,'C4:1 E4:1 A4^:1.5 G4:.5 | F#4:2 D4_:1.5 -:.5 | E4:1.5 F#4:.5 G4^:1 B4^^:1 | A4^:2 G4:1 F#4_:1',.68)+
 line(25,'G4_:2 D4_:1.5 -:.5 | D4_:2 F#3:1.5 -:.5 | G3:2 B3^:2 | D4:3 -:1',.46)+
 line(29,'C4:2 B3_:2 | G3:3 -:1 | E3:2 C4^:2 | B3:1 A3:2 F#3_:1',.48))
A=[[43,50,57,59],[42,50,57,62],[40,50,55,59],[47,54,57,62],[48,52,55,59],[47,50,55,62],[45,52,55,60],([50,55,57,60],[50,54,57,60])]
B=[[48,55,59,62],[48,57,62,66],[47,54,57,62],[40,52,59,62],[45,52,55,59],[47,54,57,62],[48,55,59,64],([50,55,57,60],[50,57,60,62])]
chords=A+A[:7]+[([50,55,57,60],[50,57,60,66])]+B+A
patterns=[[0,1,2,3,2,1,3,2],[0,1,3,2,1,3,2,1],[0,2,1,3,2,3,1,2],[0,1,2,3,1,2,3,None]]
def arpeggio():
    out=[]
    for b,c in enumerate(chords):
        two=isinstance(c,tuple); sect=b//8; p=patterns[[0,1,0,3,0,2,1,3][b%8]]
        for k,s in enumerate(p):
            if s is None: continue
            if sect==0 and b<2 and k in(1,): continue           # open softly
            v=(c[k//4] if two else c)[s]
            vel=(.46 if s==0 else .34)+(.05 if k==4 else 0)-(.03 if k%2 else 0)+(.03 if sect==2 else 0)
            out.append((b*4+k*.5,None,v,vel))
    return out
bass=[]
for b,c in enumerate(chords):
    r=(c[0] if isinstance(c,tuple) else c)[0]-12
    if r<28: r+=12
    bass.append((b*4,2.8,r,.36 if b<8 else .5+.06*(16<=b<24)))
    if b>=8 and b%2 and b not in(15,31): bass.append((b*4+3,.9,{42:38,47:43}.get(c[0],r+7 if r+7<44 else r-5) if not isinstance(c,tuple) else r,.33))
def beat_seconds(beat):
    """Tempo breathes: a little slower into the end of each 4- and 8-bar phrase."""
    q=beat%128; s=60/BPM
    bar=q/4
    x=1+.05*max(0,(bar%4)-3)+.09*max(0,(bar%8)-7)**1.2+.07*max(0,(bar%32)-31)
    if 16<=bar<23: x*=.975                                       # B leans forward
    return s*x

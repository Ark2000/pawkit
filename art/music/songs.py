"""Six pieces for the landscapes. Every one stays in the key of the first chord in kit/tune.js,
so taps fit at any moment. Times are in beats; parts are (beat, length, midi, touch 0..1)."""
P={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(s): return P[s[0]]+s.count('#')-s[1:].count('b')+12*(int(s[-1])+1)
def line(bar,text,vel=.6,beats=4):
    """'B4:1.5 C5^:.5 -:1 | ...' from the start of a bar; ^ louder, _ softer. Bars are checked."""
    out=[]
    for k,b in enumerate(text.split('|')):
        t=(bar-1+k)*beats; end=t+beats
        for w in b.split():
            n,d=w.split(':'); d=float(d); v=vel+.1*n.count('^')-.1*n.count('_'); n=n.rstrip('^_')
            if n!='-': out.append((t,d,m(n),v))
            t+=d
        assert abs(t-end)<1e-6 or not b.strip(),(bar+k,t-end,b)
    return out
def V(s): return [m(x) for x in s.split()]
def chords(text): return [[V(h) for h in b.split('/ ')] for b in text.split('|')]
def at(c,x): return c[int(x*len(c))]                      # a bar may hold two chords
def arp(cs,pats,vel=.4,beats=4,step=.5,bars=None,ring=None,thumb=.1):
    out=[]
    for b,c in enumerate(cs):
        if bars and b+1 not in bars: continue
        p=pats[b%len(pats)]
        for k,s in enumerate(p):
            if s is None: continue
            ch=at(c,k/len(p)); t=b*beats+k*step; stop=(b+1)*beats if len(c)==1 or k>=len(p)/2 else (b+.5)*beats
            if s<len(ch): out.append((t,ring or min(beats,stop-t+.2),ch[s],vel+(thumb if s==0 else 0)-(.03 if k%2 else 0)))
    return out
def pad(cs,pick,vel=.4,beats=4,bars=None):
    """Held voices: one legato line for each index of the chord."""
    lines=[]
    for i in pick:
        l=[]
        for b,c in enumerate(cs):
            if bars and b+1 not in bars: continue
            for h,ch in enumerate(c):
                n=ch[i]; d=beats/len(c); t=b*beats+h*d
                if l and l[-1][2]==n and abs(l[-1][0]+l[-1][1]-t)<.01 and l[-1][1]<beats*1.5: l[-1]=(l[-1][0],l[-1][1]+d,n,vel)
                else: l.append((t,d,n,vel))
        lines.append(l)
    return lines
def roots(cs,vel=.5,beats=4,bars=None,second=None,low=28):
    out=[]
    for b,c in enumerate(cs):
        if bars and b+1 not in bars: continue
        r=c[0][0]
        while r>low+12: r-=12
        while r<low: r+=12
        out.append((b*beats,beats*.7,r,vel))
        if len(c)>1:
            q=c[1][0]
            while q>low+12: q-=12
            out.append((b*beats+beats/2,beats*.45,q,vel-.08))
        elif second and second(b): out.append((b*beats+beats*.75,beats*.22,r if r+12>low+14 else r+12,vel-.15))
    return out
R=lambda a,b:set(range(a,b+1))
def meadow():
    A='D3 A3 D4 F#4|C#3 A3 C#4 E4|B2 A3 D4 F#4|G2 B3 D4 G4|F#2 A3 D4 F#4|E3 G3 B3 E4|G2 B3 D4 G4|A2 A3 D4 E4/ A2 A3 C#4 E4'
    A2='D3 A3 D4 F#4|C#3 A3 C#4 E4|B2 A3 D4 F#4|F#2 A3 C#4 E4|G2 B3 D4 G4|F#2 A3 D4 F#4|E3 G3 B3 D4/ A2 G3 C#4 E4|D3 A3 D4 F#4'
    B='G2 D3 B3 D4|A2 E3 A3 C#4|F#2 C#3 A3 C#4|B2 F#3 A3 D4|G2 D3 B3 D4|F#2 D3 A3 D4|E3 G3 B3 D4|A2 E3 A3 D4/ A2 E3 A3 C#4'
    E='D3 A3 D4 F#4|C#3 A3 C#4 E4|B2 A3 D4 F#4|G2 B3 D4 G4|F#2 A3 D4 F#4|G2 B3 D4 G4|E3 G3 B3 D4|A2 G3 D4 E4'
    c=chords('|'.join([A,A2,B,E]))
    th='F#5:1 A5^:.5 F#5:.5 E5:.5 D5:1.5|E5:2 -:.5 A4:.5 D5:.5 E5:.5|F#5:1 D5:.5 F#5:.5 B5^:1.5 A5:.5|G5:1 F#5:.5 E5:1 D5_:1.5'
    flute=(line(1,th+'|F#5:1 A5^:.5 F#5:.5 E5:.5 D5:1.5|E5:1 G5:1 B5^:1.5 A5:.5|A5:.5 G5:.5 F#5:1 E5:1 D5:1|E5_:2.5 -:1.5')
      +line(9,'F#5:1 A5:.5 B5^:.5 A5:1 F#5:1|E5:1.5 F#5:.5 E5:1 C#5_:1|D5:1 F#5:1 B5^:1.5 A5:.5|A5:2 F#5:1 E5_:1|D5:.5 E5:.5 G5:1 B5^:1.5 A5:.5|A5:1 F#5:1 D5_:1.5 -:.5|E5:1 F#5:.5 G5:.5 F#5:1 E5:1|D5_:3 -:1')
      +line(18,'-:2 C#6_:.5 B5:.5 A5_:1|-:4|-:1.5 F#5:.5 A5:.5 B5_:1.5|-:4|-:2.5 D5_:.5 F#5:.5 A5:.5|B5:2 G5:2|A5_:3 -:1',.5)
      +line(25,th+'|F#5:1 A5^:.5 F#5:.5 E5:.5 D5:1.5|B4:1 D5:1 G5^:1 F#5:1|E5:1.5 D5:.5 B4:1 D5_:1|E5_:3 -:1'))
    lead=(line(17,'B4:.5 D5:.5 G5^:1 F#5:.5 E5:.5 D5:1|E5:1.5 D5:.5 C#5:1 E5:1|A4:.5 C#5:.5 F#5^:1 E5:.5 D5:.5 C#5:1|D5:2.5 -:1.5|B4:.5 D5:.5 G5:1 A5^:.5 G5:.5 F#5:1|F#5:1 E5:.5 D5:1 A4:1.5|G4:.5 B4:.5 E5:1 D5:.5 B4:1.5|D5:1 C#5_:2 -:1',.66)
      +line(16,'-:2 F#4:.5 A4:.5 D5:1',.5))
    p=[[0,1,2,3,2,1,3,2],[0,2,1,3,2,3,1,2],[0,1,3,2,3,1,2,3],[0,1,2,3,1,2,3,2]]
    return dict(bpm=86,beats=4,bars=32,breath=.8,parts=[
      ('nylon',arp(c,p,.38),dict(db=-3,pan=-.25)),('nylon',lead,dict(db=0,pan=-.1,lead=1)),
      ('flute',flute,dict(db=-1.5,pan=.15,bow=1)),('bass',roots(c,.5,second=lambda b:b%2),dict(db=-6)),
      *[('violas',l,dict(db=-13,pan=.35-.6*i,bow=1,soft=1)) for i,l in enumerate(pad(c,(1,2),.4,bars=R(17,32)))]])
def sakura():
    A='A2 E3 A3 E4|F3 C4 E4 A4|C3 G3 C4 E4|G2 D3 G3 B3|A2 E3 A3 C4|F3 C4 E4 A4|D3 A3 C4 F4|E3 B3 D4 G4'
    B='F3 A3 C4 E4|G3 B3 D4 G4|E3 G3 B3 D4|A2 E3 A3 C4|F3 A3 C4 E4|G3 B3 D4 G4|C3 G3 C4 E4|E3 G3 B3 D4'
    c=chords('|'.join([A,A,B,A]))
    th='A4:1 C5:.5 D5:.5 E5^:2|G5:.5 E5:.5 D5:1 C5:2|E5:1 G5^:.5 A5:.5 G5:1 E5:1|D5:3 -:1|A4:1 C5:.5 D5:.5 E5:1 A5^:1|G5:.5 A5:.5 G5:.5 E5:.5 C5:2|D5:1 E5:.5 D5:.5 C5:1 A4:1|B4:1.5 A4:.5 G4:1 E4_:1'
    fall='-:3 A5_:.25 G5_:.25 E5_:.25 D5_:.25'
    zither=(line(1,th,.64)+line(12,'-:2 G5_:.25 E5_:.25 D5_:.5 B4_:1',.5)+line(16,'-:3 E5_:.25 G5_:.25 A5:.5',.5)
      +line(18,fall,.55)+line(20,'-:2.5 C5_:.25 D5_:.25 E5_:.25 G5_:.25 A5:.5',.55)+line(22,fall,.55)+line(24,'-:3 D5_:.25 E5_:.25 G5:.5',.55)
      +line(25,th.replace('G4:1 E4_:1','G4_:2'),.64))
    pipe=(line(9,'E5:2.5 D5:.5 C5:1|A4:2 C5:1 D5:1|E5:1.5 G5^:.5 E5:1 D5:1|D5_:3 -:1|A5^:2 G5:.5 E5:1.5|C5:1 D5:.5 E5:1.5 C5:1|D5:1 F5:1 E5:.5 D5:.5 C5:1|B4_:3 -:1')
      +line(17,'C5:1 F5:1 A5^:1.5 G5:.5|G5:1 D5:1 B4:1.5 -:.5|E5:1 G5:1 B5^:1.5 A5:.5|A5:1 E5_:2 -:1|C5:1 F5:1 A5^:1.5 G5:.5|G5:1 A5:.5 G5:.5 D5_:1.5 -:.5|E5:1.5 D5:.5 C5:1 G4:1|B4:1 D5:1 E5_:1.5 -:.5',.66)
      +line(25,'E4_:4|A4:3 -:1|G4:3 -:1|B4_:3 -:1|E4:2 C5:2|A4:3 -:1|F4:2 A4:2|G4_:3 -:1',.48))
    p=[[0,1,None,2,3,None,2,None],[0,None,1,2,None,3,2,None],[0,1,2,None,3,2,None,1],[0,None,1,None,2,None,3,None]]
    return dict(bpm=76,beats=4,bars=32,breath=1.2,parts=[
      ('zither',zither,dict(db=0,pan=-.1,lead=1)),('harp',arp(c,p,.4,thumb=.12),dict(db=-5,pan=.25)),
      ('recorder',pipe,dict(db=-2.5,pan=.15,bow=1)),('bass',roots(c,.45,bars=R(9,32)),dict(db=-7)),
      *[('violas',l,dict(db=-12,pan=-.4+.7*i,bow=1,soft=1)) for i,l in enumerate(pad(c,(1,2),.4,bars=R(9,32)))]])
def coast():
    A='A2 G#3 C#4 E4|F#2 A3 C#4 G#4|B2 A3 D4 F#4|E2 A3 D4 F#4|C#3 G#3 B3 E4|F#2 A3 C#4 G#4|B2 A3 D4 F#4|E2 A3 D4 F#4/ E2 G#3 D4 F#4'
    A2=A.rsplit('|',2)[0]+'|B2 A3 D4 F#4/ E2 G#3 D4 F#4|A2 G#3 C#4 E4'
    B='D3 A3 C#4 F#4|E2 G#3 D4 F#4|C#3 G#3 B3 E4|F#2 A3 C#4 G#4|D3 A3 C#4 F#4|C#3 G#3 B3 E4|B2 A3 D4 F#4|E2 A3 D4 F#4/ E2 G#3 D4 F#4'
    c=chords('|'.join([A,A2,B,A]))
    comp=[]
    for b,x in enumerate(c):                               # the bossa clave over two bars
        for t in((0,1.5,3) if b%2==0 else (1,2.5)):
            ch=at(x,t/4)
            for i,n in enumerate(ch[1:]): comp.append((b*4+t+i*.014,.95 if t!=3 else .8,n,.42+(.06 if t in(0,2.5) else 0)))
    th='E5:1.5 C#5:1 B4:1.5|G#4:.5 A4:2.5 -:1|D5^:1.5 C#5:1 B4:.5 A4:1|B4_:2.5 -:1.5|E5:1.5 G#5^:1 E5:1.5|C#5:2.5 A4:.5 B4:1|D5:1.5 F#5^:1 E5:.5 D5:1|B4_:2.5 -:1.5'
    vibes=(line(1,th)+line(9,'E5:1.5 C#5:1 E5:.5 A5^:1|G#5:1.5 F#5:.5 E5:2|D5:1.5 C#5:1 D5:.5 F#5:1|E5_:3 -:1|E5:1.5 G#5:1 B5^:1.5|A5:1.5 G#5:.5 E5:2|D5:1.5 C#5:.5 B4:1 G#4:1|A4_:2.5 -:1.5')
      +line(18,'-:2.5 B4_:.5 D5:.5 E5:.5|-:4|-:2.5 E5_:.5 C#5:.5 A4:.5|-:4|-:2.5 G#4_:.5 B4:.5 C#5:.5',.5)+line(25,th))
    flute=(line(17,'F#5:2.5 A5^:1.5|G#5:2.5 F#5:.5 E5:1|E5:1.5 G#5:2 -:.5|A5^:1.5 G#5:.5 F#5:1 E5:1|F#5:2.5 E5:.5 D5:1|E5:2.5 C#5_:1 -:.5|D5:1.5 E5:.5 F#5:1 A5^:1|A5:2 G#5_:1.5 -:.5',.6)
      +line(28,'-:2 E5_:.5 F#5:.5 A5:1|G#5_:3 -:1',.45)+line(32,'-:2 G#5_:.5 F#5:.5 D5:1',.45))
    sh=[(b*4+k*.5,.4,60+(k%2),.5 if k%4==3 else .34 if k%2 else .42) for b in range(4,32) for k in range(8)]
    bs=[]
    for b,x in enumerate(c):
        r=x[0][0]-12 if x[0][0]>=40 else x[0][0]; q=x[-1][0]; r=r if r>=28 else r+12; q=q-12 if q>=40 else q; q=q if q>=28 else q+12
        bs+=[(b*4,1.4,r,.52),(b*4+1.5,.45,r,.36),(b*4+2,1.4,(r+7 if r+7<=43 else r-5) if len(x)==1 else q,.46)]
    return dict(bpm=94,beats=4,bars=32,breath=.25,parts=[
      ('nylon',comp,dict(db=-4,pan=-.3)),('vibes',vibes,dict(db=0,pan=.15,lead=1,ring=1.2)),('flute',flute,dict(db=-4,pan=-.1,bow=1)),
      ('bass',bs,dict(db=-1.5)),('shaker',sh,dict(db=-27,pan=.45,dry=1))])
def forest():
    A='Eb3 G3 Bb3 Eb4|Bb2 G3 Bb3 Eb4|Ab2 Ab3 C4 Eb4|Bb2 Ab3 D4 F4|Eb3 G3 Bb3 Eb4|C3 G3 C4 Eb4|F3 Ab3 C4 F4|Bb2 Ab3 D4 F4|Eb3 G3 Bb3 Eb4|G2 G3 Bb3 D4|Ab2 Ab3 C4 Eb4|F3 Ab3 C4 F4|G2 Bb3 D4 G4|C3 G3 C4 Eb4|Bb2 Ab3 D4 F4|Eb3 G3 Bb3 Eb4'
    B='C3 G3 C4 Eb4|G2 G3 C4 Eb4|G2 G3 Bb3 D4|D3 G3 Bb3 D4|Ab2 Ab3 C4 Eb4|G2 G3 Bb3 Eb4|F3 Ab3 C4 F4|Bb2 Ab3 D4 F4|C3 G3 C4 Eb4|G2 G3 C4 Eb4|G2 G3 Bb3 D4|D3 G3 Bb3 D4|Ab2 Ab3 C4 Eb4|F3 Ab3 C4 F4|Bb2 Bb3 Eb4 F4|Bb2 Ab3 D4 F4'
    E=A.rsplit('|',2)[0]+'|F3 Ab3 C4 Eb4|Bb2 Ab3 D4 F4'
    c=chords('|'.join([A,A,B,E]))
    a1='G4:1 Bb4^:.5 G4:.5 Eb4:1|F4:.5 G4:.5 Bb4:2|C5^:1 Ab4:1 C5:1|Bb4_:2 -:1|G4:1 Bb4:.5 G4:.5 Eb5^:1|D5:.5 C5:.5 G4:2|Ab4:.5 G4:.5 F4:1 Ab4:1|F4_:2 -:1|G4:1 Bb4^:.5 G4:.5 Eb4:1|F4:.5 G4:.5 Bb4:1 D5^:1|C5:1.5 Bb4:.5 Ab4:1|C5:1 Ab4:1 F4:1|Bb4:1 G4:.5 Bb4:.5 D5:1|Eb5^:1.5 D5:.5 C5:1|'
    a2=a1.replace('C5^:1 Ab4:1 C5:1|Bb4_:2 -:1','C5^:.5 Eb5:.5 C5:.5 Ab4:.5 C5:1|Bb4_:2 -:1').replace('C5:1.5 Bb4:.5 Ab4:1','C5:.5 Eb5:.5 C5:.5 Bb4:.5 Ab4:1')
    end='Bb4:1 Ab4:.5 F4:.5 D4:1|Eb4_:2 -:1'
    marimba=line(1,a1+end,.6,3)+line(49,a1+'C5:1 Ab4:1 G4:.5 Ab4:.5|F4_:2 -:1',.5,3)
    marimba+=arp(c,[[None,2,3,2,3,2],[None,3,2,3,2,3]],.32,3,.5,bars=R(33,48),ring=1)
    up=lambda n:{0:3,2:3,3:4,5:3,7:3,8:4,10:4}[n%12]          # a third above, in E flat
    clar=(line(17,a2+end,.6,3)+line(33,'Eb5:2 D5:1|C5:1 G4:2|Bb4:2 D5:1|Bb4:1 G4_:1.5 -:.5|C5:2 Bb4:1|G4:1 Bb4:1 Eb5^:1|C5:1.5 Ab4:.5 F4:1|Bb4_:2 -:1|Eb5:2 F5:1|G5^:1 Eb5:1 C5:1|D5:2 C5:1|Bb4:1 G4_:1.5 -:.5|C5:1 Eb5:1 Ab5^:1|G5:1 F5:1 C5:1|Eb5:2 F5:1|D5_:2 -:1',.6,3)
      +[(t,d,n+up(n),v) for t,d,n,v in line(49,a1+'Eb4:1 F4:1 Eb4:1|D4_:2 -:1',.52,3)])
    hop='-:1 {}:.5 {}:.5 {}:.5 {}:.5'
    bn=sum((line(b,hop.format(*n.split()),v,3) for b,n,v in((4,'Bb2 D3 F3 D3',.5),(8,'Bb2 D3 F3 Ab3',.5),(16,'Eb3 G3 Bb3 G3',.52),(20,'Bb2 D3 F3 D3',.5),(24,'F3 D3 Bb2 D3',.5),(32,'Eb3 G3 Bb3 C4',.55),(36,'G3 Bb3 D4 Bb3',.6),(40,'F3 D3 Bb2 D3',.6),(44,'G3 Bb3 D4 Bb3',.6),(48,'Bb2 D3 F3 Ab3',.6),(52,'Bb2 D3 F3 D3',.5),(56,'Bb2 D3 F3 Ab3',.5),(64,'F3 D3 Bb2 D3',.45))),[])
    oom=[(b*3,.9,x[0][0],.56) for b,x in enumerate(c)]
    pah=[(b*3+k+i*.01,.7,n,.4-.04*(k==2)) for b,x in enumerate(c) for k in(1,2) for i,n in enumerate(x[0][1:])]
    return dict(bpm=116,beats=3,bars=64,breath=.55,parts=[
      ('cellopizz',oom,dict(db=-3,pan=.2)),('violapizz',pah,dict(db=-7,pan=-.35)),('marimba',marimba,dict(db=.5,pan=-.15,lead=1,ring=1.2)),
      ('clarinet',clar,dict(db=-3,pan=.15,bow=1)),('bassoon',bn,dict(db=-6,pan=.35))])
def snow():
    A='C3 G3 D4 E4|B2 G3 D4 E4|A2 G3 C4 E4|F2 E3 A3 C4|E3 G3 C4 E4|F2 E3 A3 C4|D3 A3 C4 F4|G2 G3 C4 D4/ G2 F3 B3 D4'
    B='F2 E3 A3 C4|G2 F3 B3 D4|E3 G3 B3 D4|A2 G3 C4 E4|F2 E3 A3 C4|E3 G3 B3 D4|D3 F3 A3 C4|G2 G3 C4 D4/ G2 F3 B3 D4'
    E='C3 G3 D4 E4|B2 G3 D4 E4|A2 G3 C4 E4|F2 E3 A3 C4|E3 G3 C4 E4|F2 E3 A3 C4|D3 F3 A3 C4|G2 F3 C4 D4'
    c=chords('|'.join([A,B,E]))
    th='E5:1.5 D5:.5 G4_:2|G5^:1.5 D5:.5 B4_:2|C5:.5 D5:.5 E5:1 G5^:2|A5:1 G5:.5 E5:.5 C5_:2|E5:1.5 D5:.5 G4:1 C5:1|A4:1 C5:1 E5^:1.5 D5:.5|'
    piano=line(1,th+'D5:1 F5:1 A5^:1 F5:1|G5:2 D5_:1.5 -:.5')+line(17,th+'F5:1 E5:.5 D5:1.5 A4_:1|C5_:2 D5_:1.5 -:.5',.58)
    arps=arp(c,[[0,1,2,3,2,3,1,2],[0,1,2,1,3,2,1,2]],.34,thumb=.1)
    vl=line(9,'A5:3 G5:1|G5:2 D5:2|E5:2 G5:2|E5:1 C5_:2.5 -:.5|C5:1 F5:1 A5^:2|B5^:1.5 G5:.5 E5:2|F5:1.5 E5:.5 D5:1 A4:1|C5:2 B4_:1.5 -:.5',.6)
    vc=line(8,'G3_:3.5 -:.5',.4)+line(9,'A3:4|G3:3 F3:1|E3:4|A3:3 -:1|A3:2 C4:2|G3:4|A3:2 F3:2|G3_:3.5 -:.5',.46)+line(17,'G3:4|B3:4|C4:2 E4^:2|C4:3 -:1|G3:2 E3:2|A3:3 -:1|A3:2 F3:2|G3_:3.5 -:.5',.52)
    gl=sum((line(b,t,.5) for b,t in((2,'-:2 D6:.5 G6:.5 B5_:1'),(4,'-:2 E6:.5 A6:.5 C6_:1'),(6,'-:3 A5:.5 C6:.5'),(8,'-:2 G5:.5 D6:.5 G6_:1'),(12,'-:2 E6:.5 G6:.5 C7_:1'),(16,'-:2 G6:.5 D6:.5 B5_:1'),(17,'E6:1.5 D6:.5 G5_:2'),(18,'G6:1.5 D6:.5 B5_:2'),(20,'-:2 E6:.5 A6:.5 C6_:1'),(22,'-:3 A5:.5 C6:.5'),(24,'-:2 G5:.5 C6:.5 D6_:1'))),[])
    return dict(bpm=68,beats=4,bars=24,breath=1.3,parts=[
      ('piano',arps,dict(db=-4,pan=-.12)),('piano',piano,dict(db=0,pan=.08,lead=1)),('glock',gl,dict(db=-15,pan=.4,ring=2)),
      ('violins',vl,dict(db=-6,pan=-.2,bow=1,soft=1)),('cello',vc,dict(db=-6,pan=.25,bow=1)),('bass',roots(c,.4,bars=R(9,24)),dict(db=-9)),
      *[('violas',l,dict(db=-13,pan=.3-.6*i,bow=1,soft=1)) for i,l in enumerate(pad(c,(2,3),.4,bars=R(9,24)))]])
def moon():
    A='F2 C3 A3 E4|A2 G3 C4 E4|Bb2 F3 A3 D4|C3 G3 Bb3 D4|F2 C3 A3 E4|D3 A3 C4 E4|Bb2 F3 Bb3 D4|C3 G3 Bb3 F4/ C3 G3 Bb3 E4'
    B='Bb2 F3 A3 D4|C3 G3 C4 E4|A2 G3 C4 E4|F2 C3 A3 F4|Bb2 F3 A3 D4|A2 G3 C4 E4|G2 F3 Bb3 D4|C3 G3 Bb3 D4'
    c=chords('|'.join([A,B,A.rsplit('/',1)[0]]))
    th='C5:1.5 D5:.5 A4_:2|E4:1 G4:1 C5:.5 E5:1.5|D5:1.5 C5:.5 A4:1 F4:1|G4_:3 -:1|C5:1.5 E5:.5 G5^:2|G5:1 E5:1 A4_:2|Bb4:1 D5:1 F5^:1.5 D5:.5|'
    vib=line(1,th+'D5:1 C5_:2 -:1',.6)+line(17,th+'D5:1 C5_:2 -:1',.6)
    vc=line(9,'D4:2.5 F4:.5 A4^:1|G4:2.5 E4_:1.5|C5^:2 G4:1 E4:1|F4_:3 -:1|D4:1 F4:1 A4^:2|A4:1.5 G4:.5 E4:2|D4:1 F4:1 A4:1 Bb4:1|G4_:3.5 -:.5',.62)+line(17,'A3:4|C4:2 A3:2|F3:2 A3:2|Bb3:3 -:1|G3:2 C4:2|A3:3 -:1|Bb3:2 D4^:2|C4_:3 -:1',.46)
    ep=arp(c,[[0,1,2,3,None,2,3,None],[0,1,2,None,3,2,None,1]],.36,thumb=.08)
    hp=[]
    for b,x in enumerate(c):                               # slow glints on the water, two bars apart
        if b%2: n=x[-1][1:]; hp+=[(b*4+2+k*.25,2-k*.25,q,.42-.02*k) for k,q in enumerate([n[0]+12,n[1]+12,n[2]+12,n[0]+24,n[1]+24][:5])]
        elif b>=8: hp+=[(b*4+k*.5,3.2-k*.5,q+12,.34) for k,q in enumerate(x[0][1:])]
    return dict(bpm=67,beats=4,bars=24,breath=1.2,parts=[
      ('epiano',ep,dict(db=-1.5,pan=-.2)),('vibes',vib,dict(db=-.5,pan=.12,lead=1,ring=2)),('harp',hp,dict(db=-6,pan=.35,ring=2)),
      ('cello',vc,dict(db=-5,pan=.1,bow=1)),('bass',roots(c,.42),dict(db=-7)),
      *[(k,l,dict(db=-12,pan=p,bow=1,soft=1)) for (k,p),l in zip((('violas',-.35),('violins',.35)),pad(c,(2,3),.4))]])
ALL=dict(meadow=(meadow,2),sakura=(sakura,0),coast=(coast,9),forest=(forest,3),snow=(snow,0),moon=(moon,5))
if __name__=='__main__':
    N='C C# D Eb E F F# G Ab A Bb B'.split(); nm=lambda n:N[n%12]+str(n//12-1)
    for k,(f,root) in ALL.items():
        s=f(); L=s['bars']*s['beats']; major={(root+i)%12 for i in(0,2,4,5,7,9,11)}
        print(k,round(L*60/s['bpm'],1),'s',{i:len(n) for i,n,_ in s['parts']})
        al=[(i,j,*x[:3]) for j,(i,n,_) in enumerate(s['parts']) if i!='shaker' for x in n]
        for a,(i,j,t,d,n) in enumerate(al):
            if n%12 not in major: print('  outside',i,t//s['beats']+1,nm(n))
            if t+.01<0 or t>=L: print('  late',i,t)
            for I,J,T,D,M in al[a+1:]:
                if J==j: continue
                ov=min(t+d,T+D)-max(t,T)
                if ov>=1 and abs(n-M) in(1,13): print('  bar',int(max(t,T)//s['beats'])+1,i,nm(n),I,nm(M),ov)

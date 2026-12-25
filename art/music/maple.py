import numpy as np,soundfile as sf,glob,re,os,struct,subprocess,json,sys
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
import maple_score as S
SR=44100; rng=np.random.default_rng(7)
meas={r[0]:r for r in json.load(open('meas.json'))}
def load(f):
    x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); return x.astype(np.float64)
# time map: two passes, the second is kept so every tail wraps into the start
g=np.arange(0,256+16,1/32); sec=np.concatenate([[0],np.cumsum([S.beat_seconds(b)/32 for b in g[:-1]])])
T=lambda b:np.interp(b,g,sec)
L=T(128); N=int(round(L*SR)); total=2*N+SR*6
def bank(kind):
    out={}
    for f,r in meas.items():
        if kind in f: out[f]=(r[1],r[2])
    return out
G={}
for f,(n,c) in bank('guitar').items(): G.setdefault(n,{})[os.path.basename(f)[:2]]=(load(f),c)
def read(x,rate):                     # rate: per output sample
    p=np.cumsum(rate)-rate[0]; p=p[p<len(x)-2]; i=p.astype(int); a=p-i
    return x[i]*(1-a)+x[i+1]*a
def pan(sig,p): a=(p+1)*np.pi/4; return np.stack([sig*np.cos(a),sig*np.sin(a)],1)*1.2
def put(buf,s,x):
    i=int(s*SR); x=x[:max(0,len(buf)-i)]; buf[i:i+len(x)]+=x
def lp(x,f): return sosfilt(butter(1,f,fs=SR,output='sos'),x)
gt=np.zeros((total,2)); ce=np.zeros((total,2)); ba=np.zeros((total,2))
last={}
def swell(t):
    b=t/4; q=b%4                                                 # each 4-bar phrase leans in and lets go
    return .93+.13*np.sin(np.pi*min(1,q/3.6))+(.10*max(0,1-abs(b-22.5)/4))
def pluck(beat,midi,vel,end,p,melody):
    last[midi]=last.get(midi,0)+1
    k=min(G,key=lambda n:(abs(n-midi+(.6 if last[midi]%2 else -.6)),n)); L_=G[k]; x,c=L_.get('MV') or L_['HV']
    x=x[:SR*6]; r=2**((midi-k)/12-c/1200)
    s=T(beat)+rng.normal(.002,.011)+(.012 if melody else 0)
    n=int(min(len(x)/r,(end-s+.35)*SR)); y=read(x,np.full(n,r))
    y=y/np.sqrt((y[:int(.5*SR)]**2).mean())*.12
    y=lp(lp(y,1000+vel*4200),5200)          # softer touch, darker tone
    f=int(.3*SR); e=np.ones(len(y)); e[-min(f,len(y)):]*=np.linspace(1,0,min(f,len(y)))**1.5
    a=int(.002*SR); e[:a]*=np.linspace(0,1,a)
    put(gt,max(0,s),pan(y*e*(vel*1.25)**1.7*(1.5 if melody else 1.0),p))
for loop in(0,128):
    rng=np.random.default_rng(7)                                  # both passes alike, so the seam is exact
    arp=S.arpeggio(); mel={(round(t,2),n) for t,_,n,_ in S.guitar}
    for t,_,n,v in arp:
        if (round(t,2),n) in mel: continue
        bar_end=(int(t//4)+1)*4
        pluck(t+loop,n,max(.15,(v+rng.normal(0,.05))*swell(t)*((.86 if t//4<16 else .74) if 8<=t//4<24 else 1)),T(bar_end+loop)+.1,-.22+(n-52)*.008,False)
    for t,d,n,v in S.guitar: pluck(t+loop,n,(v+rng.normal(0,.03))*swell(t),T(t+d+loop)+.6,-.05,True)
# cello: one bow line, legato inside a phrase
C={}
for f,(n,c) in bank('cello').items():
    if '_mf_' in f: continue
    l=os.path.basename(f).split('_')[1]; C.setdefault((n,l),[]).append((load(f),c))
def note(beat,d,midi,v,prev,nxt,turn):
    keys=sorted({n for n,_ in C}); k=min(keys,key=lambda n:abs(n-midi+.1))
    s=T(beat)-(.05 if prev is None else .035)+.012*np.sin(beat*2.3); e=T(beat+d); n=int((e-s+(.10 if nxt else .38))*SR); t=np.arange(n)/SR
    dur=e-s
    vr=np.random.default_rng(int(beat%128*8)); on=vr.uniform(.18,.45); vib=np.clip((t-on)/vr.uniform(.4,.9),0,1)**1.3*vr.uniform(6,12)*(.8+v*.5)*(1 if dur>.55 else .2)*(1-.45*np.clip((t-dur*.75)/(dur*.25+.01),0,1))
    rate=vr.uniform(4.7,5.5)+.4*np.sin(2*np.pi*.31*t+beat); cents=vib*np.sin(2*np.pi*np.cumsum(rate)/SR)+3*np.sin(2*np.pi*.7*t+beat)
    if prev is not None: cents+=np.clip((prev-midi)*100,-120,120)*np.exp(-t/.02)*.5       # finger slides in
    out=0
    for lay,w in((('mp',1),) if v>.5 else (('p',1),)):
        src=C[(k,lay)]; x,c=src[turn%len(src)]
        r=2**((midi-k)/12-c/1200+cents/1200); x=x[int((.16 if prev is not None else .02)*SR):]
        need=int(r.sum())+4
        if need>len(x):                                            # long bow: cross into the same note
            a=int(len(x)*.35); f=int(.35*SR); w1=np.linspace(0,1,f); tail=x[a:].copy(); tail[:f]*=np.sqrt(w1); h=x.copy(); h[-f:]*=np.sqrt(1-w1)
            z=np.zeros(len(h)+len(tail)-f); z[:len(h)]+=h; z[len(h)-f:]+=tail; x=z
        y=read(x,r); y=np.pad(y,(0,n-len(y))) if len(y)<n else y[:n]
        out=out+w*y/np.sqrt((y[int(.2*SR):int(.9*SR)]**2).mean()+1e-9)
    env=np.ones(n)
    a=int((.05 if prev is not None else .17)*SR); env[:a]*=np.sin(np.linspace(0,np.pi/2,a))**1.3
    z=int((.09 if nxt else .36)*SR); env[-z:]*=np.cos(np.linspace(0,np.pi/2,z))**(1 if nxt else 1.6)
    if dur>1: u=np.clip(t/dur,0,1); env*=.66+.46*np.sin(np.pi*u**.85)                       # swell and relax
    env*=1+.03*np.sin(2*np.pi*np.cumsum(rate)/SR+1)*np.clip((t-.3)/.5,0,1)
    return s,out*env*.075*(v*1.5)**1.9*swell(beat%128)**1.6*1.5
line=sorted(S.cello); allc=[(t+o,d,n,v) for o in(0,128) for t,d,n,v in line]
mono=np.zeros(total)
for i,(t,d,n,v) in enumerate(allc):
    p=allc[i-1] if i else None; q=allc[i+1] if i+1<len(allc) else None
    prev=p[2] if p and abs(p[0]+p[1]-t)<.01 else None; nxt=bool(q and abs(t+d-q[0])<.01)
    if prev==n: prev=None
    s,y=note(t,d,n,v,prev,nxt,i%len(line)); put(mono,max(0,s),y)
mono=sosfilt(butter(2,60,'high',fs=SR,output='sos'),mono); mono=.5*lp(mono,2200)+.5*lp(mono,6000)
ce=pan(mono,.2)
D={}
for f,(n,c) in bank('bass').items():
    if '_pa' in f: D[n]=(load(f),c)
for loop in(0,128):
    rng=np.random.default_rng(9)
    for t,d,n,v in S.bass:
        k=min(D,key=lambda q:abs(q-n)); x,c=D[k]; r=2**((n-k)/12-c/1200); s=T(t+loop)+rng.normal(0,.005); e=T(t+d+loop)
        y=read(x,np.full(int((e-s+.2)*SR),r)); y=lp(y/np.sqrt((y[:SR//2]**2).mean()),1300); z=int(.2*SR); y[-z:]*=np.linspace(1,0,z)
        put(ba,max(0,s),pan(y*.075*(v*1.5)**1.3,0))
# a small wooden room
def room(rt,pre,seed):
    r=np.random.default_rng(seed); n=int(rt*1.3*SR); t=np.arange(n)/SR; out=[]
    for ch in range(2):
        w=r.normal(size=n); lo=lp(w,1800)*np.exp(-6.9*t/rt); hi=(w-lp(w,1800))*np.exp(-6.9*t/(rt*.45))*.35
        h=(lo+hi)*np.clip(t/.03,0,1); 
        for q,a in((.011,.5),(.019,.4),(.027,.33),(.041,.25)): h[int((q+ch*.0023)*SR)]+=a*8
        h/=np.sqrt((h**2).sum()); out.append(np.concatenate([np.zeros(int(pre*SR)),h]))
    return np.stack(out,1)
H=room(1.7,.016,3)
wet=lambda x:np.stack([fftconvolve(x[:,c],H[:,c])[:len(x)] for c in(0,1)],1)
cl=lambda x:sosfilt(butter(2,55,'high',fs=SR,output='sos'),x,axis=0)
def warm(x,pts):                      # smooth tone curve in dB at given frequencies
    F=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/SR); d=np.interp(np.log2(np.maximum(f,20)),np.log2([p[0] for p in pts]),[p[1] for p in pts])
    return np.fft.irfft(F*10**(d/20)[:,None],len(x),axis=0)
gt=warm(gt,[(60,5),(110,7),(200,5),(350,1),(700,-5),(1400,-7),(3000,-7),(6000,-8),(12000,-14)])
ce=warm(ce,[(60,0),(130,4),(250,3),(450,0),(900,-5),(1800,-8),(3500,-9),(8000,-14)])
stems={'guitar':gt,'cello':ce*.86,'bass':ba*3.0}
if __name__=='__main__':
    name=sys.argv[1]; mix=0
    for k,w in(('guitar',.22),('cello',.36),('bass',.10)):
        x=stems[k]; y=(cl(x) if k!='bass' else x)+w*wet(x); mix=mix+y
        c=y[N:2*N]; print(k,'rms',round(20*np.log10(np.sqrt((c**2).mean())),1))
    o=int(.07*SR); c=mix[N-o:2*N-o]                             # cut just before the first note
    # gentle levelling: slow gain ride, then a soft ceiling
    w=np.concatenate([c,c,c]); p=sosfiltfilt(butter(1,3,fs=SR,output='sos'),(w**2).mean(1)); db=10*np.log10(np.maximum(p,1e-7)); th=np.percentile(db,45)
    c=c*(10**(-np.maximum(0,db-th)*.4/20))[len(c):2*len(c),None]
    c=c*10**(-20.8/20)/np.sqrt((c**2).mean()); k=.5; h=abs(c)>k; c[h]=np.sign(c[h])*(k+(.72-k)*np.tanh((abs(c[h])-k)/(.72-k)))
    print('limited samples %',round(h.mean()*100,3))
    sf.write(name+'.wav',c,SR,subtype='PCM_24'); print('length',round(N/SR,2),'seam step',float(abs(c[0]-c[-1]).max()))
    # the same notes as a MIDI file
    def vlq(n):
        b=[n&127]; n>>=7
        while n: b.insert(0,n&127|128); n>>=7
        return bytes(b)
    def track(ch,prog,notes):
        ev=[(0,bytes([192|ch,prog]))]
        for t,d,n,v in notes: ev+=[(int(t*480),bytes([144|ch,n,int(min(1,v)*127)])),(int((t+(d or 1))*480)-1,bytes([128|ch,n,0]))]
        ev.sort(key=lambda e:(e[0],e[1][0]&240!=128)); o=b'';l=0
        for t,e in ev: o+=vlq(t-l)+e; l=t
        o+=b'\0\xff\x2f\0'; return b'MTrk'+struct.pack('>I',len(o))+o
    tb=b''
    for b in range(128): tb+=(b'\0' if b==0 else vlq(480))+b'\xff\x51\x03'+int(S.beat_seconds(b+.5)*1e6).to_bytes(3,'big')
    tb+=b'\0\xff\x2f\0'
    open(name+'.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,1,5,480)+b'MTrk'+struct.pack('>I',len(tb))+tb+track(0,25,S.guitar)+track(1,25,S.arpeggio())+track(2,42,S.cello)+track(3,32,S.bass))

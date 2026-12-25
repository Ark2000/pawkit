"""Plays songs.py with the recordings listed in index.json and writes a loop, a MIDI file and the levels."""
import sys,json,struct,numpy as np,soundfile as sf,collections
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt,welch
SR=44100
index=json.load(open('index.json')); 
def load(f):
    x,sr=sf.read(f,always_2d=True); x=x.mean(1)
    if sr!=SR: x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
    return x
def bank(kind):
    """{pitch: [(sound, cents)]}; octaves follow the majority of the names, as single guesses can miss."""
    import re
    R=[(f,r) for f,r in index.items() if r and r['kind']==kind and r['midi'] is not None]
    if kind=='cello': return old('cello','_mp_')
    if kind=='bass': return old('bass','_pa')
    sh=[r['midi']//12-int(re.search(r'-?\d',r['named'])[0]) for f,r in R if r['named']]; o=collections.Counter(sh).most_common(1)[0][0] if sh else None
    out={}
    for f,r in R:
        n=r['midi']
        if o is not None: n=n%12+12*(int(re.search(r'-?\d',r['named'])[0])+o)
        if kind=='piano' and (n-25)%4: continue
        if abs(r['cents'])>45 or r['dur']<.25: continue
        x=load(f); x=x[max(0,int(r['on']*SR)-90):]; out.setdefault(n,[]).append((x,r['cents'],f))
    return out
def old(kind,tag):
    out={}
    for r in json.load(open('meas.json')):
        if '/'+kind+'/' in r[0] and tag in r[0]: x=load(r[0]); out.setdefault(r[1],[]).append((x[int(r[6]*SR):],r[2],r[0]))
    return out
def read(x,rate):
    p=np.cumsum(rate)-rate[0]; p=p[p<len(x)-2]; i=p.astype(int); a=p-i; return x[i]*(1-a)+x[i+1]*a
def lp(x,f): return sosfilt(butter(1,min(f,20000),fs=SR,output='sos'),x)
def rms(y): return np.sqrt((y**2).mean()+1e-12)
def pan(x,p): a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)*1.2
def put(b,s,x):
    i=int(max(0,s)*SR); x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x
def room(rt,pre=.016):
    r=np.random.default_rng(3); n=int(rt*1.3*SR); t=np.arange(n)/SR; out=[]
    for ch in(0,1):
        w=r.normal(size=n); l=lp(w,1800); h=(l*np.exp(-6.9*t/rt)+(w-l)*np.exp(-6.9*t/(rt*.45))*.35)*np.clip(t/.03,0,1)
        for q,a in((.011,.5),(.019,.4),(.027,.33),(.041,.25)): h[int((q+ch*.0023)*SR)]+=a*8
        out.append(np.concatenate([np.zeros(int(pre*SR)),h/np.sqrt((h**2).sum())]))
    return np.stack(out,1)
EDGE=[40,100,200,400,800,1600,3200,6400,16000]
def bands(x):
    q,p=welch(x.mean(1),SR,nperseg=8192); return np.array([10*np.log10(p[(q>=a)&(q<b)].sum()/p.sum()+1e-9) for a,b in zip(EDGE,EDGE[1:])])
WARM=np.array([-7.9,-4.7,-5.5,-8.8,-11.6,-18.9,-27.9,-40])      # tone of the first piece, "maple"
def play(name,song,tone=.7,rt=1.8):
    per=song['beats']; total=song['bars']*per; br=song['breath']
    def sec(b):
        bar=(b%total)/per; return 60/song['bpm']*(1+br*(.05*max(0,bar%4-3)+.09*max(0,bar%8-7)**1.2))
    g=np.arange(0,2*total+4*per,1/32); G=np.concatenate([[0],np.cumsum([sec(b)/32 for b in g[:-1]])]); T=lambda b:np.interp(b,g,G)
    N=int(round(T(total)*SR)); size=2*N+SR*8; H=room(rt); mix=np.zeros((size,2)); report=[]
    lift=lambda t:.93+.13*np.sin(np.pi*min(1,(t/per%4)/3.6))    # each phrase leans in and lets go
    for pi,(inst,notes,o) in enumerate(song['parts']):
        if not notes: continue
        notes=sorted(notes); mono=np.zeros(size)
        if inst=='shaker': B={60:[(load(f),0,f) for f in sorted(index) if 'LShaker_Shake' in f and '1D' in f],61:[(load(f),0,f) for f in sorted(index) if 'LShaker_Shake' in f and '1U' in f]}
        else: B=bank(inst)
        keys=sorted(B)
        for loop in(0,total):
            rng=np.random.default_rng(17+pi); count={}         # both passes alike: the seam is exact
            for i,(t,d,n,v) in enumerate(notes):
                count[n]=count.get(n,0)+1
                k=min(keys,key=lambda q:(abs(q-n+(.3 if count[n]%2 else -.3)),q)); x,c,_=B[k][count[n]%len(B[k])]
                r=2**((n-k)/12-c/1200)
                if o.get('bow'):
                    a,b=notes[i-1],notes[(i+1)%len(notes)]; tied=i>0 and abs(a[0]+a[1]-t)<.01 and a[2]!=n; on=i+1<len(notes) and abs(t+d-b[0])<.01 and b[2]!=n
                    soft=o.get('soft'); s=T(t+loop)-(.035 if tied else .06 if soft else .03)+rng.normal(0,.006); dur=T(t+d+loop)-s
                    w=.14 if soft else .07; m_=int((dur+(w if on else .5 if soft else .28))*SR); q=np.arange(m_)/SR
                    cents=3*np.sin(2*np.pi*.6*q+t)
                    if tied and inst in('cello','violins','violas'): cents=cents+np.clip((a[2]-n)*100,-90,90)*np.exp(-q/.018)*.5
                    if inst=='cello':
                        vr=np.random.default_rng(int(t*8)); hz=vr.uniform(4.7,5.5)+.4*np.sin(2*np.pi*.31*q); cents=cents+np.clip((q-vr.uniform(.18,.4))/.7,0,1)**1.3*vr.uniform(6,12)*(1 if dur>.55 else .2)*np.sin(2*np.pi*np.cumsum(hz)/SR)
                    rate=r*2**(cents/1200); x=x[int((.11 if tied else 0)*SR):]; need=int(rate.sum())+4
                    while need>len(x)-int(.4*SR):                # long breath: cross into the same note
                        z=int(.35*SR); e=len(x)-int(.25*SR); y=x[int(.35*len(x)):e].copy(); u=np.linspace(0,1,z); h=x[:e].copy(); h[-z:]*=np.sqrt(1-u); y[:z]*=np.sqrt(u); J=np.zeros(len(h)+len(y)-z); J[:len(h)]=h; J[len(h)-z:]+=y; x=J
                    y=read(x,rate); y=np.pad(y,(0,m_-len(y))) if len(y)<m_ else y[:m_]
                    y=y/rms(y[int(.12*SR):int(.9*SR)]); env=np.ones(m_)
                    z=min(m_//2,int((.05 if tied else .32 if soft else .07)*SR)); env[:z]*=np.sin(np.linspace(0,np.pi/2,z))
                    z=min(m_//2,int((w if on else .45 if soft else .26)*SR)); env[-z:]*=np.cos(np.linspace(0,np.pi/2,z))**1.3
                    if dur>.9: env*=.76+.32*np.sin(np.pi*np.clip(q/dur,0,1)**.85)
                    y=lp(y,1500+v*7000)*env*(v*1.5)**1.6*lift(t)**1.5
                else:
                    s=T(t+loop)+rng.normal(.002,.004 if inst in('shaker','violapizz') else .009); v2=max(.12,v+rng.normal(0,.035))*lift(t)
                    e=T(t+d+loop)+o.get('ring',.3 if not o.get('lead') else .5); m_=int((e-s)*SR)
                    y=read(x,np.full(max(200,min(m_,int(len(x)/r))),r)); y=y/rms(y[:int(.4*SR)])
                    if inst!='shaker': y=lp(y,900+v2*7500)
                    z=min(len(y),int(.28*SR)); y=y*np.concatenate([np.ones(len(y)-z),np.linspace(1,0,z)**1.5]); y[:60]*=np.linspace(0,1,60)
                    y=y*(v2*1.5)**1.6
                put(mono,s,y)
        c=mono[N:2*N]; act=np.sqrt(np.convolve(c**2,np.ones(4410)/4410,'same')); lev=np.sqrt((act[act>act.max()*.08]**2).mean())
        x=pan(mono/lev*10**(o['db']/20)*.1,o.get('pan',0)); w=.05 if o.get('dry') else .10 if inst in('bass','cellopizz') else .42 if o.get('soft') else .30
        if inst not in('bass','cellopizz','shaker'): x=sosfilt(butter(2,55,'high',fs=SR,output='sos'),x,axis=0)
        mix+=x+w*np.stack([fftconvolve(x[:,q],H[:,q])[:size] for q in(0,1)],1)
        report.append((inst,o['db']))
    # tone towards the first piece, gently
    c=mix[N:2*N]; b0=bands(c); d=np.clip((WARM-b0)*tone,-9,7); d-=d[1:4].mean()*.5
    F=np.fft.rfft(mix,axis=0); f=np.fft.rfftfreq(size,1/SR); mid=[np.sqrt(a*b) for a,b in zip(EDGE,EDGE[1:])]
    mix=np.fft.irfft(F*10**(np.interp(np.log2(np.maximum(f,20)),np.log2(mid),d)/20)[:,None],size,axis=0)
    k=int(.07*SR); c=mix[N-k:2*N-k].copy(); w=np.concatenate([c]*3)
    p=sosfiltfilt(butter(1,3,fs=SR,output='sos'),(w**2).mean(1)); db=10*np.log10(np.maximum(p,1e-9)); c*=(10**(-np.maximum(0,db-np.percentile(db,45))*.4/20))[len(c):2*len(c),None]
    c*=10**(-19.8/20)/np.sqrt((c**2).mean()); k=.5; h=abs(c)>k; c[h]=np.sign(c[h])*(k+.22*np.tanh((abs(c[h])-k)/.22))
    sf.write(name+'.wav',c,SR,subtype='PCM_24'); step=abs(np.diff(c,axis=0)).max()
    print(name,'%.1f s'%(N/SR),'seam %.3f of max step %.3f'%(abs(c[0]-c[-1]).max(),step),'limited %.3f%%'%(h.mean()*100),'eq',np.round(d,1),'bands',np.round(bands(c),1),flush=True)
    midi(name+'.mid',song,sec)
GM=dict(nylon=24,flute=73,bass=32,violas=48,zither=107,harp=46,recorder=74,vibes=11,shaker=0,cellopizz=45,violapizz=45,marimba=12,clarinet=71,bassoon=70,piano=0,glock=9,violins=48,cello=42,epiano=5)
def midi(path,song,sec):
    def vlq(n):
        b=[n&127]; n>>=7
        while n: b.insert(0,n&127|128); n>>=7
        return bytes(b)
    chunk=lambda b:b'MTrk'+struct.pack('>I',len(b)+4)+b+b'\0\xff\x2f\0'
    total=song['bars']*song['beats']; tr=[b''.join((vlq(480) if b else b'\0')+b'\xff\x51\x03'+int(sec(b+.5)*1e6).to_bytes(3,'big') for b in range(total))]
    chs=[q for q in range(16) if q!=9]
    for i,(inst,notes,o) in enumerate(song['parts']):
        ch=9 if inst=='shaker' else chs[i]; ev=[(0,0,bytes([192|ch,GM[inst]]))]
        for t,d,n,v in notes: n=82 if inst=='shaker' else n; a=max(0,int(t*480)); ev+=[(a,2,bytes([144|ch,n,int(min(1,v)*127)])),(max(a+1,int((t+d)*480)-2),1,bytes([128|ch,n,0]))]
        ev.sort(key=lambda e:e[:2]); o=b''; l=0
        for t,_,e in ev: o+=vlq(t-l)+e; l=t
        tr.append(o)
    open(path,'wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(tr),480)+b''.join(map(chunk,tr)))
if __name__=='__main__':
    import songs,subprocess
    for n in sys.argv[1:]:
        play(n+'-2',songs.ALL[n][0]()); subprocess.run(['ffmpeg','-y','-v','error','-i',n+'-2.wav','-ar','48000','-b:a','128k',n+'-2.mp3'],check=True)

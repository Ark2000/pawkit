"""True pitch, start and length of every recording."""
import soundfile as sf,numpy as np,glob,os,re,json
from concurrent.futures import ProcessPoolExecutor
# cello, double bass and steel guitar have reliable names
S={'c':0,'db':1,'d':2,'eb':3,'e':4,'f':5,'gb':6,'g':7,'ab':8,'a':9,'bb':10,'b':11}
def nom(f):
    b=os.path.basename(f)[:-4]
    if 'guitar' in f: return int(b.split('_')[1])
    m=re.match(r'(?:pizz_)?([A-Ga-g]b?)(\d)',b); return S[m[1].lower()]+12*(int(m[2])+ (2 if 'cello' in f else 1))
def f0(x,sr,g):
    n=int(min(len(x),sr*.6)); w=np.fft.rfft(x[:n]*np.hanning(n),4*sr); P=abs(w); hz=sr/(4*sr)
    best=None
    c=np.arange(-1400,1401,2); fs=g*2**(c/1200)
    s=np.array([sum(np.log(P[int(round(h*f/hz))-1:int(round(h*f/hz))+2].max()+1e-4) for h in range(1,7) if h*f<sr/2) for f in fs])
    return s,c
def go(f):
    x,sr=sf.read(f); st=x.ndim; m=x.mean(1) if st>1 else x
    a=abs(m); pk=a.max(); on=np.argmax(a>pk*.03)/sr
    n=nom(f); g=440*2**((n-69)/12); e=int((on+(.5 if 'cello' in f else .12))*sr); y=m[e:]
    s,c=f0(y,sr,g); k=c[np.argmax(s)]
    lv=[round(20*np.log10(np.sqrt((m[int(t*sr):int((t+.2)*sr)]**2).mean()+1e-12))) for t in np.arange(0,min(len(m)/sr-.2,9),.8)]
    return f.replace('\\','/'),n,int(k),sr,st,round(len(m)/sr,2),round(on,3),lv
# the others may be named an octave off
PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def one(f):
    try: x,sr=sf.read(f,always_2d=True)
    except Exception as e: return f,None
    m=x.mean(1); a=abs(m); on=int(np.argmax(a>a.max()*.06)); kind=f.split('/')[1]
    b=os.path.basename(f).rsplit('.',1)[0]
    g=re.findall(r'(?:^|_)([A-Ga-g])(#|s|b)?(-?\d)(?=_|$)',b)
    y=m[on+int(.06*sr):on+int(.75*sr)]; y=y-y.mean(); n=len(y)
    if n<2000 or kind=='shaker': return f,dict(kind=kind,midi=None,on=on/sr,dur=round((len(m)-on)/sr,2),sr=sr)
    F=np.fft.rfft(y*np.hanning(n),1<<19); hz=sr/(1<<19); P=abs(F)
    ac=np.fft.irfft(abs(np.fft.rfft(y,2*n))**2)[:n]; ac/=ac[0]; w=ac/np.maximum(.3,1-np.arange(n)/n)
    if g: pc=(PC[g[-1][0].upper()]+{'#':1,'s':1,'b':-1,'':0}[g[-1][1]])%12; cand=[q for q in range(24,109) if q%12==pc]
    else: cand=list(range(24,109))
    def score(q):
        f0=440*2**((q-69)/12); k=0
        for h in range(1,9):
            c=h*f0
            if c>sr/2.2: break
            lo,hi=int(c*.985/hz),int(c*1.015/hz)+1; k+=P[lo:hi].max()/h**.35
        L=sr/f0; i0,i1=int(L*.98),int(L*1.02)+2
        r=w[i0:i1].max() if i1<n else 0
        # nothing should ring below the fundamental
        f1=P[int(f0*.985/hz):int(f0*1.015/hz)+1].max()
        return r*1.0+.5*min(1,f1/P.max()*3)+.15*k/P.max()/4
    q=max(cand,key=score); f0=440*2**((q-69)/12)
    c=np.arange(-60,61); s=np.array([sum(np.log(P[int(round(h*f0*2**(v/1200)/hz))]+1e-3)/h for h in(1,2,3) if h*f0<sr/2.3) for v in c]); s=np.convolve(s,np.ones(5)/5,'same')
    return f,dict(kind=kind,midi=q,cents=int(c[5:-5][np.argmax(s[5:-5])]),on=round(on/sr,4),dur=round((len(m)-on)/sr,2),sr=sr,named=(g[-1][0]+g[-1][1]+g[-1][2]) if g else None)
def main():
    named=('cello','bass','guitar')
    A=sorted(glob.glob('samples/cello/*.wav')+glob.glob('samples/bass/*_[pm]a.wav')+glob.glob('samples/guitar/*/samples/*.wav'))
    B=[f.replace('\\','/') for f in glob.glob('samples/*/*.wav')+glob.glob('samples/nylon/*/samples/*.flac')]
    B=[f for f in B if f.split('/')[1] not in named]
    with ProcessPoolExecutor() as p:
        json.dump(list(p.map(go,A)),open('meas.json','w')); json.dump(dict(p.map(one,B,chunksize=8)),open('index.json','w'))
if __name__=='__main__': main()

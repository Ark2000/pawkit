# Long plush cats that fill every shape of two to five squares. The light comes
# straight from the front, so a picture may be turned and mirrored.
# blender -b --python long.py -- <folder> [coat ...] [--only=shape,...] [--save]
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cats import *
UNIT=150;PAD=.2;R=.465 # pixels to a square, air around the squares, half a body
here=os.path.dirname(os.path.abspath(__file__))
shapes=json.load(open(here+'/../kit/long.json'))['shapes'] # name -> squares, the head first

def bones_of(cells):
    'Bones between neighbors, full blocks, and how far every square is from the head.'
    n=len(cells);at={c:i for i,c in enumerate(cells)};far=[0]+[99]*(n-1);order=[0];bones=[]
    for i in order:
        x,y=cells[i]
        for q in((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            j=at.get(q)
            if j is None:continue
            if far[j]>98:far[j]=far[i]+1;order.append(j)
            if far[j]>far[i]:bones.append((i,j))
    return bones,[(x,y) for x,y in at if (x+1,y) in at and (x,y+1) in at and (x+1,y+1) in at],far
def soft(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
class Body:
    def __init__(s,cells):
        s.bones,s.blocks,s.far=bones_of(cells);c=np.array(cells,float);lo,hi=c.min(0),c.max(0);mid=(lo+hi)/2
        s.cells=c-mid;s.blocks=[(x-mid[0],y-mid[1]) for x,y in s.blocks];s.w,s.h=hi-lo+1+2*PAD
        # The tail rests on the last square.
        end=int(np.argmax(s.far));i=[i for i,j in s.bones if j==end][0];v=s.cells[end]-s.cells[i];o=np.array([-v[1],v[0]])
        s.tail=spline([(*(s.cells[end]+v*a+o*q),.37+.03*k-.012*k*k) for k,(a,q) in enumerate([(.16,-.2),(.27,.0),(.17,.2),(-.06,.22),(-.2,.1),(-.17,-.05)])],70)
    def field(s,x,y):
        'Distance from the bones, the way from the head and the direction of the fur.'
        # Every bone has a say, the nearest the most, so the fur flows around corners.
        d=np.full(x.shape,9.);es=[]
        for i,j in s.bones:
            a=s.cells[i];v=s.cells[j]-a;t=np.clip((x-a[0])*v[0]+(y-a[1])*v[1],0,1);e=np.hypot(x-a[0]-v[0]*t,y-a[1]-v[1]*t)
            es.append((e,s.far[i]+np.clip(((x-a[0])*v[0]+(y-a[1])*v[1]),-.4,1.4),v));d=soft(d,e,.09)
        best=np.min([e for e,_,_ in es],0);w=[np.exp(-(e-best)/.11) for e,_,_ in es];sum_=np.sum(w,0);way=sum(a*b[1] for a,b in zip(w,es))/sum_;dx=sum(a*b[2][0] for a,b in zip(w,es))/sum_;dy=sum(a*b[2][1] for a,b in zip(w,es))/sum_
        for bx,by in s.blocks:d=np.minimum(d,np.hypot(np.maximum(np.abs(x-bx-.5)-.5,0),np.maximum(np.abs(y-by-.5)-.5,0)))
        return np.maximum(d,0),way,dx,dy
    def height(s,x,y):return .36*np.sqrt(np.clip(1-(s.field(x,y)[0]/R)**2.3,0,1))
def pattern(coat,b,x,y,d,way,rng):
    'The color of the fur along the back.'
    kind=coat['kind'];fur,stripe=rgb(coat['fur']),rgb(coat['stripe']);p=np.c_[x,y,np.zeros(len(x))];wob=noise(p,7,3)-.5;fine=noise(p,30,5)-.5
    wide=np.zeros(len(x)) # how deep inside a full block
    for bx,by in b.blocks:wide=np.maximum(wide,1-smooth(.28,.62,np.maximum(np.abs(x-bx-.5),np.abs(y-by-.5))))
    c=np.repeat(fur[None],len(x),0);side=d/R
    if kind=='tabby':
        band=np.sin((way+wob*.16)*2*np.pi*2.6+.9);thick=.18+.5*np.clip(np.maximum(side,wide*.75)-.1,0,1)
        c=mix(c,stripe,smooth(1-thick-.25,1-thick+.12,band+fine*.5)*.92*smooth(.04,.22,np.maximum(side,wide)+wob*.2));c=mix(c,stripe,(1-smooth(.05,.13,side+fine*.12+wob*.1))*.7*(1-smooth(0,.3,wide)))
    if kind=='calico':
        c=mix(c,stripe,smooth(.5,.54,noise(p,1.9,8)+fine*.1));c=mix(c,rgb(0x4a3f45),smooth(.55,.59,noise(p,1.7,23)+fine*.1))
    if kind=='points':c=mix(c,stripe,.28*smooth(.3,1,side))
    # Darker toward the rim and around the head, which makes it look round.
    hx,hy=b.cells[0];near=np.hypot(x-hx,y-hy);c=c*((1-.42*smooth(.5,1.08,side))*(1-.4*np.exp(-np.clip(near-.4,0,9)**2/.02)))[:,None]
    q=b.tail[::3];c=c*(1-.38*np.exp(-np.clip(np.min(np.hypot(x[:,None]-q[:,0],y[:,None]-q[:,1]),1)-.07,0,9)**2/.0022))[:,None]
    c=np.clip(c,0,1)**1.13 # deeper, or the light from the front washes it out
    return np.clip(c*(1+(rng.random((len(x),1))-.5)*.22),0,1)

def scene(w,h,samples):
    s=start(round(w*UNIT),round(h*UNIT),samples);s.cycles.max_bounces=6
    cam=camera((0,0,20),(0,0,0),max(w,h));cam.rotation_euler=(0,0,0)
    world((1,.96,.93),1.25);light((0,0,9),(0,0,0),1150,3.5,(1,.97,.93))
    for a in range(4):light((math.cos(a*math.pi/2)*7,math.sin(a*math.pi/2)*7,4.2),(0,0,0),150,4,(1,.95,.9))
def long(coat,name,path,samples=128):
    b=Body([(x,-y) for x,y in shapes[name]]);w,h=b.w,b.h;scene(w,h,samples);rng=np.random.default_rng(sum(map(ord,name)));fur=hairy(.5,.12)
    # The skin, a relief over the bones.
    nx,ny=int(w*70),int(h*70);x,y=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(-h/2,h/2,ny));d,way,_,_=b.field(x,y);z=b.height(x,y)
    keep=(d<R*1.02).ravel();idx=np.arange(nx*ny).reshape(ny,nx);f=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4);f=f[keep[f].all(1)]
    mesh(np.c_[x.ravel(),y.ravel(),z.ravel()],f,material(0xffffff,1,tint='tint'),pattern(coat,b,x.ravel(),y.ravel(),d.ravel(),way.ravel(),rng)*.6)
    # Hair, evenly over the relief.
    n=int(330000*w*h/1.6);x=rng.uniform(-w/2,w/2,n);y=rng.uniform(-h/2,h/2,n);ok=b.field(x,y)[0]<R*.995;x,y=x[ok],y[ok]
    e=.004;gx=(b.height(x+e,y)-b.height(x-e,y))/(2*e);gy=(b.height(x,y+e)-b.height(x,y-e))/(2*e);nrm=unit(np.c_[-gx,-gy,np.ones(len(x))]);ok=rng.random(len(x))<np.minimum(1,.24/np.maximum(nrm[:,2],.05));x,y,nrm=x[ok],y[ok],nrm[ok]
    d,way,dx,dy=b.field(x,y);r=np.c_[x,y,b.height(x,y)];along=np.c_[dx,dy,np.zeros(len(x))];along=unit(along-nrm*np.sum(along*nrm,1,keepdims=True))
    c=pattern(coat,b,x,y,d,way,rng);L=.062*(.72+.5*rng.random(len(x)))*(.8+.4*noise(r,14,5))
    hair(r,unit(nrm+along*.95+rng.normal(size=r.shape)*.2),L,c,fur,.0026,5,along*.35+np.array([0,0,-.2]))
    tail_on(coat,b,fur,rng);finish(path)
def tail_on(coat,b,fur,rng):
    p=b.tail
    s,f=tube(p,np.linspace(.082,.066,70),20);mesh(s,f,material(np.clip(rgb(coat['fur'])*.5,0,1),1))
    r,n=scatter(s,f,70000,rng);near=np.argmin(((r[:,None]-p[None,::2])**2).sum(-1),1)*2;t=near/69;along=unit(np.gradient(p,axis=0))[near];c=np.repeat(rgb(coat['fur'])[None],len(r),0);kind=coat['kind']
    if kind=='tabby':c=mix(c,rgb(coat['stripe']),((np.sin(t*24+(noise(r,30,4)-.5)*1.6)>.3)|(t>.86))*.93)
    if kind=='mask':c=mix(c,milk,smooth(.72,.8,t))
    if kind=='calico':c=mix(c,rgb(coat['stripe']),(t>.3)*1.);c=mix(c,rgb(0x4a3f45),smooth(.68,.74,t))
    if kind=='points':c=np.repeat(rgb(coat['stripe'])[None],len(r),0)
    hair(r,unit(n+along*.9+rng.normal(size=r.shape)*.22),.044*(.7+.6*rng.random(len(r))),np.clip(c*(1+(rng.random((len(r),1))-.5)*.22),0,1)**1.13,fur,.0026,5)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:];out=args[0];names=[a for a in args[1:] if a[0]!='-'];only=[a[7:].split(',') for a in args if a.startswith('--only=')]
    for c in coats+more:
        if names and c['name'] not in names:continue
        for s in only[0] if only else shapes:
            if len(shapes[s])>1:long(c,s,f"{out}/{c['name']}-{s}.png")

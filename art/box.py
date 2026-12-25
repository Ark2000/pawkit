# Boxes for the long cats: a stuffed rim around quilted squares, one look for
# each landscape.
# blender -b --python box.py -- <boxes.json> <folder> [first last] [--save]
# The file lists {rows, place}; every sign but a dot is a square of the box.
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from board import *
UNIT=112;RIM=.3;EDGE=.42;FINE=56 # pixels to a square, rim, air, points of the relief to a square
MORE=EDGE+.3 # the relief goes on outside of the picture, or gaps would seem to end at its edge
# rim, second color, floor, print of the floor, make
looks={5:(0xd8a062,0xa96f38,0x66854a,gingham,'wicker'),6:(0xf08fa6,0xfff1f3,0x96506a,repeat(bloom_,.25),'felt'),7:(0xfcfeff,0x4fb6d6,0x3b8bab,waves,'ring'),8:(0xa8764a,0x7b5030,0x5d7350,dots,'wood'),9:(0xdd944f,0xb86a30,0x80473a,check,'wicker'),10:(0x8fadea,0xf4f8ff,0x4a5b96,repeat(plus,.25),'knit'),11:(0x8b7cd8,0xffd977,0x40386f,repeat(star_,.25),'felt')}
def relief(rows):
    cells=np.array([(x+.5,-y-.5) for y,r in enumerate(rows) for x,c in enumerate(r) if c!='.']);w,h=len(rows[0]),len(rows)
    nx,ny=round((w+2*MORE)*FINE/2)+1,round((h+2*MORE)*FINE/2)+1;gx=np.linspace(-MORE,w+MORE,nx);gy=np.linspace(-h-MORE,MORE,ny);x,y=np.meshgrid(gx,gy)
    def out(x,y):return np.min([np.hypot(np.maximum(np.abs(x-a)-.5,0),np.maximum(np.abs(y-b)-.5,0)) for a,b in cells],0)
    # Narrow gaps between two rims are stuffed too.
    def away(x,y,mask,gx,gy):
        edge=mask&~(np.roll(mask,1,0)&np.roll(mask,-1,0)&np.roll(mask,1,1)&np.roll(mask,-1,1));q=np.c_[x[edge],y[edge]];p=np.c_[x.ravel(),y.ravel()];o=np.full(len(p),9.)
        for k in range(0,len(p),4000):o[k:k+4000]=np.sqrt(((p[k:k+4000,None]-q[None])**2).sum(-1).min(1)) if len(q) else 9
        return np.where(mask,0,o.reshape(x.shape))
    d=out(x,y);far=np.pad(d>RIM+.21,0);lim=away(x,y,far,gx,gy);solid=(lim>.21)|(d<RIM*.98);rest=away(x,y,~solid,gx,gy)
    # Twice as fine for the picture.
    fx,fy=np.linspace(-MORE,w+MORE,2*nx-1),np.linspace(-h-MORE,MORE,2*ny-1);X,Y=np.meshgrid(fx,fy)
    def finer(a):
        b=np.zeros((2*ny-1,2*nx-1));b[::2,::2]=a;b[1::2,::2]=(a[1:]+a[:-1])/2;b[:,1::2]=(b[:,:-1:2]+b[:,2::2])/2;return b
    return cells,w,h,X,Y,out(X,Y),finer(rest)
def make(rows,place,path,samples=96):
    rim,other,floor,figure,kind=looks[place];cells,w,h,x,y,d,rest=relief(rows);W,H=w+2*EDGE,h+2*EDGE
    s=table(round(max(W,H)*UNIT),max(W,H),samples);s.render.resolution_x=round(W*UNIT);s.render.resolution_y=round(H*UNIT);s.camera.location=(w/2,-20,-h/2)
    for o in bpy.data.objects:
        if o.type=='LIGHT':o.location=[a*max(W,H)*.9+b for a,b in zip(o.location,(w/2,0,-h/2))];o.data.energy*=(max(W,H)*.9)**2*.92;o.data.size*=max(W,H)*.55
    inside=d<=1e-6;t=np.clip(np.minimum(d,rest)/(RIM/2),0,1);up=np.sqrt(1-(1-t)**2);gy,gx=np.gradient(d);along=np.where(np.abs(gx)>np.abs(gy),y,x);n=np.c_[x.ravel(),y.ravel(),np.zeros(x.size)];grain=noise(n,5,2).reshape(x.shape)-.5
    base,two=rgb(rim),rgb(other);top=.2+.24*up;c=np.repeat(base[None],x.size,0).reshape(*x.shape,3);across=np.clip(d/RIM,0,1)
    if kind=='wicker':
        # Twisted like a rope, always the same way around.
        way=np.where(np.abs(gx)>np.abs(gy),y*np.sign(gx),-x*np.sign(gy));a=np.abs(np.sin((way*3+across*.95)*np.pi));top=top+.07*(np.sqrt(a)-.7)*np.sqrt(t);c=mix(c,two,(1-a)**1.6*.95);c=c*(1+.1*np.sin((way*3+across*.95)*np.pi*9)*a)[...,None]
    if kind=='ring':c=mix(c,two,smooth(-.12,.12,np.sin((x+y)*np.pi*1.05+.6)))
    if kind=='wood':
        g=noise(np.c_[np.where(np.abs(gx)>np.abs(gy),x,y).ravel()*22,along.ravel()*1.6,np.zeros(x.size)],1,4).reshape(x.shape);top=top-.03*g*t;c=mix(c,two,smooth(.35,.8,g)*.85)
    if kind=='knit':
        v=np.abs(((along*7+np.abs(((across*2)%1)-.5)*1.3)%1)-.5)*2;top=top+.028*(v-.5)*t;c=mix(c,two,smooth(.33,.4,across)*(1-smooth(.62,.69,across))*.9);c=c*(.72+.36*v)[...,None]
    if kind=='felt':top=top+.02*grain
    # The floor: a quilted cushion for every square.
    ex,ey=np.abs(x-np.round(x)),np.abs(y-np.round(y));e=np.minimum(ex,ey);corner=np.hypot(np.maximum(.17-ex,0),np.maximum(.17-ey,0));e=np.clip(np.where((ex<.17)&(ey<.17),.17-corner,e),0,1)
    low=-.2+.1*np.sqrt(np.clip(1-(1-np.clip(e/.2,0,1))**2,0,1))+.012*grain;f=rgb(floor);p=np.asarray(figure(x,y),float);fc=mix(np.repeat(f[None],x.size,0).reshape(*x.shape,3),np.clip(f*.72+.28,0,1),p*.34*smooth(.07,.1,e));fc=fc*(1-.5*np.exp(-(e/.028)**2))[...,None]
    z=np.where(inside,low,top);c=np.where(inside[...,None],fc,c);keep=(inside|(rest>.004)).ravel()
    ny,nx=x.shape;i=np.arange(nx*ny).reshape(ny,nx);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);q=q[keep[q].all(1)]
    m=felt(0xffffff,sheen=.45);k=material(0xffffff,.92,sheen=.5,tint='tint');v=np.stack([x,-z,y],-1).reshape(-1,3);mesh(v,q,k,np.clip(c,0,1).reshape(-1,3))
    # Loose fibers and a line of stitches on the felt.
    r=np.random.default_rng(place);pick=r.choice(np.flatnonzero(keep),min(60000,1300*len(cells)));o=v[pick]+np.c_[r.uniform(-.009,.009,(len(pick),1)),np.zeros((len(pick),1)),r.uniform(-.009,.009,(len(pick),1))]
    hair(o,unit(np.c_[r.normal(size=len(pick)),-np.full(len(pick),.8),r.normal(size=len(pick))]),.03*(.5+r.random(len(pick))),np.clip(c.reshape(-1,3)[pick]*1.12,0,1),hairy(.6,.1),.0021,4)
    finish(path)
if __name__=='__main__':
    file,out,*span=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--save'];boxes=json.load(open(file));first,last=(int(a) for a in span) if span else (1,len(boxes))
    for n in range(first,last+1):fabric.clear();make(boxes[n-1]['rows'],boxes[n-1]['place'],f'{out}/{n}.png')

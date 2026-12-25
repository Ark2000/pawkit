# Cloth for the interface: buttons, labels, the frame of the board and small
# felt things. Color comes from the stylesheet, so these pictures of cushions
# hold only light and shade.
# blender -b --python ui.py -- <folder> [samples] [name...] [--save]
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from board import *

PX=.02 # one pixel of the interface
def inside(x,z,half,r):
    'Distance to the outline of a rounded square.'
    q=np.stack([np.abs(x),np.abs(z)],-1)-(half-r);return r-np.hypot(*np.moveaxis(np.maximum(q,0),-1,0))-np.minimum(q.max(-1),0)
def puff(shape,half,r,path,samples,size):
    'A cloth surface whose height depends only on the distance to its outline.'
    table(size,2*half*PX,samples);n=700;a=np.linspace(-half,half,n);x,z=np.meshgrid(a,a);d=inside(x,z,half,r);h=shape(np.maximum(d,0))
    v=np.stack([x*PX,-h*PX,z*PX],-1).reshape(-1,3);k=np.arange(n*n).reshape(n,n);f=np.stack([k[:-1,:-1],k[:-1,1:],k[1:,1:],k[1:,:-1]],-1).reshape(-1,4);mesh(v,f[(d.ravel()[f]>-.35).all(1)],material(0xa8a8a8,.9,sheen=.25));finish(path)
bump=lambda d,at,wide:np.sqrt(np.clip(1-((d-at)/wide)**2,0,1))
def cushion_(d):
    'A rolled edge, a seam pulled down by stitches, and a stuffed middle.'
    return np.maximum(2.3*bump(d,2.3,2.3),1.2*np.clip((d-3)/2,0,1))+6.2*np.sqrt(np.clip(1-(1-np.clip((d-5.2)/17,0,1))**2.2,0,1))-.9*np.exp(-((d-6.1)/1.1)**2)
def label(d):return 2.1*np.sqrt(np.clip(1-(1-np.clip(d/3.2,0,1))**2,0,1))-.35*np.exp(-((d-4.6)/.9)**2)
def panel(d):return np.maximum(2.6*bump(d,2.6,2.6),1.3*np.clip((d-3)/2,0,1))+3.2*np.sqrt(np.clip(1-(1-np.clip((d-5.4)/13,0,1))**2.2,0,1))
def cord(d):return 5*bump(d,4.5,4.5)
def weave(path,samples,threads=12,size=144):
    'Threads that pass over and under each other. The edges fit together.'
    w=threads*.1;table(size,w,samples);m=material(0xa8a8a8,.95);r=np.random.default_rng(5);thick=1+(r.random((2,threads))-.5)*.22
    for i in range(-2,threads+2):
        for axis in(0,1):
            t=np.linspace(-w/2-.2,w/2+.2,(threads+4)*8+1);o=(i+.5)*.1-w/2;y=-.03*np.cos(np.pi*(t+w/2-.05)/.1)*(1 if (i+axis)%2 else -1)
            p=np.stack([t,y,np.full_like(t,o)] if axis==0 else [np.full_like(t,o),y,t],-1);mesh(*tube(p,.047*thick[axis,i%threads],10,False),m)
    finish(path)

def heart(path,samples,color,full):
    table(192,1.,samples);m=Model();t=np.linspace(0,2*np.pi,121)[:-1];o=np.c_[16*np.sin(t)**3,13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)+2.3]*.0272
    if full:v,f=slab(o,.17,1.7,15);m.mesh((v,f),felt(color));hem(m,o,np.clip(rgb(color)*.35+.65,0,1),.115,.8)
    else:v,f=slab(o,.05,.8,9);m.mesh((v,f),felt(color));c=o.mean(0);v,f=slab(c+(o-c)*.84,.02,.5,5);m.mesh((v-[0,.028,0],f),felt(np.clip(rgb(color)*.8,0,1)));hem(m,o,0xc2655c,.05,.93)
    m.put((0,0,0));finish(path)
def pawprint(path,samples,color):
    table(160,1.,samples);m=Model();f=felt(color)
    pad=spline([(0,.03,0),(-.13,-.04,0),(-.235,-.2,0),(-.19,-.34,0),(0,-.33,0),(.19,-.34,0),(.235,-.2,0),(.13,-.04,0)],90)[:,:2];m.mesh(slab(pad,.17,1.8,15),f);hem(m,pad,np.clip(rgb(color)*.4+.6,0,1),.115,.78)
    for x,z,a,b,t in((-.33,.06,.082,.118,.45),(-.125,.27,.092,.135,.12),(.125,.27,.092,.135,-.12),(.33,.06,.082,.118,-.45)):
        k=np.linspace(0,2*np.pi,49)[:-1];q=np.c_[np.sin(k)*a,np.cos(k)*b];c,s=math.cos(t),math.sin(t);m.mesh(slab(np.c_[q[:,0]*c-q[:,1]*s+x,q[:,0]*s+q[:,1]*c+z],.14,1.7,13),f)
    m.put((0,0,0));finish(path)
def knob(path,samples):
    'A wooden button with four holes, sewn on.'
    table(160,1.,samples);a=np.linspace(0,2*np.pi,97);r=np.linspace(0,.46,60);A,R=np.meshgrid(a,r);x,z=R*np.sin(A),R*np.cos(A);h=.06+.055*np.exp(-((R-.385)/.05)**2)-.09*np.clip((R-.42)/.04,0,1)**2
    for s in((-1,-1),(-1,1),(1,-1),(1,1)):h=h-.2*(np.hypot(x-s[0]*.09,z-s[1]*.09)<.042)
    n,k=A.shape;i=np.arange(n*k).reshape(n,k);v=np.stack([x,-h,z],-1).reshape(-1,3);f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);g=noise(np.c_[x.ravel()*2.2,z.ravel()*11,np.zeros(n*k)],1.6,4);mesh(v,f,material(0xffffff,.42,tint='tint'),mix(np.broadcast_to(rgb(0xb06a35),(n*k,3)),rgb(0xd99455),g))
    for p,q in(((-.09,-.09),(.09,.09)),((-.09,.09),(.09,-.09))):t=np.linspace(0,1,12);mesh(*tube(np.c_[p[0]+(q[0]-p[0])*t,-.075-.035*np.sin(t*np.pi),p[1]+(q[1]-p[1])*t],.021,10),felt(0xfff3da))
    finish(path)
def hand(path,samples):
    'A cat paw that shows what to do.'
    from cats import studio,coatof,coats,hairy,milk
    studio(1.1,320,samples);r=np.random.default_rng(4);fur=hairy(.5,.12);coat=next(c for c in coats if c['name']=='orange')
    arm=spline([(.05,.06,-.8),(.03,.05,-.45),(0,.03,-.1),(0,0,.06)],60);v,f=tube(arm,np.linspace(.15,.135,60),36);mesh(v,f,material(np.clip(rgb(coat['fur'])*.6,0,1),1));coatof(dict(coat,kind='points',stripe=coat['fur']),v,f,90000,.034,'arm',r,fur,.2)
    v,f=ball((0,-.03,.14),(.2,.15,.185),64);mesh(v,f,material(milk*.8,1));coatof(coat,v,f,70000,.028,'paw',r,fur,.1)
    for x in(-.075,0,.075):v,f=tube(spline([(x,-.165,.2),(x*1.05,-.15,.26),(x*1.08,-.1,.31)],12),.008,8);mesh(v,f,material(rgb(0xc99a86),.9))
    finish(path)

if __name__=='__main__':
    out,*more=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--save'];samples=int(more[0]) if more else 192;only=more[1:]
    jobs={'cushion':lambda p:puff(cushion_,26,18,p,samples,208),'pill':lambda p:puff(cushion_,21,20.98,p,samples,168),'label':lambda p:puff(label,16,12,p,samples,128),'panel':lambda p:puff(panel,32,26,p,samples,256),'cord':lambda p:puff(cord,34,30,p,samples,272),
      'weave':lambda p:weave(p,samples),'heart-1':lambda p:heart(p,samples,0xf8707f,True),'heart-0':lambda p:heart(p,samples,0xffe3dc,False),'knob':lambda p:knob(p,samples),'hand':lambda p:hand(p,samples)}
    for n,c in zip(range(5,12),(0xf08a45,0xd65885,0x2b97bb,0x4c9a78,0xd8673a,0x5f82cb,0xffcf5c)):jobs[f'paw-{n}']=lambda p,c=c:pawprint(p,samples,c)
    for name,job in jobs.items():
        if not only or any(name.startswith(o) for o in only):fabric.clear();job(f'{out}/{name}.png')

# Whole plush cats that lie, sit and curl up in a landscape. The faces are those of cats.py.
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
from cats import coats,more,paint,ear,milk,pink,dark
coats_={c['name']:dict(c) for c in coats+more}
# Sunlight deepens the colors, so these start out paler than in cats.py.
for name,fur,stripe in[('orange',0xffa347,0xe06a24),('gray',0xa6b8d2,0x667da8),('brown',0xc08a55,0x744828),('calico',0xfff0dc,0xffa040),('tuxedo',0x4a4152,0x4a4152)]:coats_[name].update(fur=fur,stripe=stripe)
awake=False
class Turn:
    'Moves points of a part into the model: roll, pitch, yaw, size and place.'
    def __init__(s,at=(0,0,0),yaw=0.,pitch=0.,roll=0.,size=1.):s.at,s.size,s.r=np.array(at,float),size,[(roll,'y'),(pitch,'x'),(yaw,'z')]
    def way(s,p):
        for a,k in s.r:p=turned(p,a,k)
        return p
    def __call__(s,p):return s.way(np.asarray(p,float)*s.size)+s.at
def coated(m,shape,tint,px,T=Turn(),long=.045,flow=None,dense=1.):
    'Fur on a shape. `tint(points)` colors it, `flow(points)` says where the hairs lie.'
    v,f=shape;v=np.asarray(v,float);rng=view.rng;skin=material(0xffffff,1,tint='tint');fog(skin);m.mesh((T(v),f),skin,tint(v)*.62)
    tri=np.array([(q[0],q[1],q[2]) for q in f]+[(q[0],q[2],q[3]) for q in f if len(q)>3]);a,b,c=(v[tri[:,k]] for k in range(3));area=np.linalg.norm(np.cross(b-a,c-a),axis=1).sum()/2*T.size**2
    wide=max(.0024,.75/px);n=int(min(260000,max(500,area*.62*dense/(wide*.022)/ (4 if saving else 1))));r,o=scatter(v,f,n,rng);c=tint(r)
    way=flow(r) if flow else np.zeros_like(r);way=way-o*np.sum(way*o,1,keepdims=True);L=(long(r) if callable(long) else long)*(.7+.55*rng.random(n))*(.82+.36*noise(r,22,5))*T.size
    d=unit(T.way(unit(o+way*.95+rng.normal(size=r.shape)*.2))+np.array([0,0,-.12]))
    m.take(hair(T(r),d,L,np.clip((c*.88+.1)*(1+(rng.random((n,1))-.5)*.2),0,1),fiber(.9,.22,'fur'),wide,5,np.array([0,0,-.25]),.25))
def side(coat):
    'The colors of a body. `s` runs along the back in body widths, `up` from the belly (-1) to the back (1).'
    fur,stripe=rgb(coat['fur']),rgb(coat['stripe'])
    def f(p,s,up,face=0.):
        n=noise(p,16,1)-.5;c=np.repeat(fur[None],len(p),0);k=coat['kind']
        if k=='tabby':c=mix(c,stripe,smooth(.25,.6,np.sin(s*13+n*1.6+.6))*smooth(-.45,.0,up+n*.3)*.93)
        if k=='calico':q=p*np.array([1,.8,1])+3;c=mix(c,stripe,smooth(.5,.53,noise(q,3.4,8)+n*.06));c=mix(c,rgb(0x4a3f45),smooth(.54,.57,noise(q,3.1,23)+n*.06))
        if k!='points':c=mix(c,milk,smooth(-.35,-.6,up+n*.25))
        return c
    return f
def face(m,coat,px,T,wide=True):
    'A head around the origin that looks along -y.'
    global awake
    rx,ry,rz=.36,.3,.305;rng=view.rng
    def round_(p):
        q=p.copy();low=np.clip(-q[:,2],0,1);q[:,0]*=1+.07*low;return q
    long=lambda p:.044-.027*np.exp(-((p[:,0]/.2)**2+((p[:,2]+.03)/.17)**2))*(p[:,1]<0)
    away=lambda p:unit(p-np.array([0,-.34,-.06]))
    coated(m,ball((0,0,-.02),(rx,ry,rz),72,round_),lambda p:paint(coat,p,'body',rng),px,T,long,away)
    front=lambda x,z:-ry*math.sqrt(max(.02,1-(x/rx/(1+.07*max(0,-z/rz)))**2-((z+.02)/rz)**2))
    def tri(p):
        q=p.copy();q[:,0]*=.62+.42*(p[:,2]+1)/2*1.25;return q
    def solid(shape,mat):m.mesh((T(shape[0]),shape[1]),mat)
    for s in(-1,1):
        def tint(p,s=s):
            c=paint(coat,p,'ear',rng);q=turned(p-np.array([s*.244,0,.25]),-s*.42,'y');taper=1-.55*np.clip((q[:,2]+.02)/.12,0,1)
            return mix(c,pink*.95+.05,(1-smooth(.75,1.05,np.hypot(q[:,0]/(.074*taper),(q[:,2]+.02)/.112)))*(p[:,1]<-.02)*.92)
        e,g=ear(s);coated(m,(e*np.array([.96,1,1])+[0,0,-.015],g),tint,px,T,.024,lambda p:np.tile([0,0,1.],(len(p),1)))
        if awake:
            y=front(s*.142,.015);b=ball((s*.142,y-.004,.015),(.05,.03,.061),32);solid(b,felt(0x1d0f0d,.16,0,coat=1));solid(ball((s*.142,y-.014,-.012),(.032,.022,.027),24),felt(0x6b3a22,.3,0))
            for x,z,a in[(-.016,.036,.0165),(.02,-.006,.007)]:solid(ball((s*.142+x,y-.035,z),(a,.004,a*1.1),16),material_glow(0xffffff,1.3))
        else:solid(tube(spline([(s*.142+x,front(s*.142+x,z)-.016,z) for x,z in[(-.058,.028),(-.032,-.002),(0,-.014),(.032,-.002),(.058,.028)]],30),.0105,10),felt(0x3b211c,.8,0))
        for a,b in[(.02,.05),(.0,-.004),(-.024,-.058)]:solid(tube(spline([(s*.23,front(.23,-.07)-.01,-.075+a*.8),(s*.34,-.24,-.07+a*.8+b*.4),(s*.44,-.2,-.078+a*.8+b*.8)],16),np.linspace(.0032,.0012,16),6),felt(0xfffaf2,.5,0))
        solid(tube(spline([(0,-.316,-.077),(s*.007,-.319,-.1),(s*.03,-.317,-.118),(s*.055,-.311,-.112),(s*.066,-.305,-.095)],24),.0068,8),felt(0x3b211c,.7,0))
    solid(ball((0,-.316,-.058),(.031,.018,.021),24,tri),felt(0xf0757a,.35,0,coat=.6))
    q=T(np.array([[0,-.3,.0]]))[0];m.mark('face',tuple(q),.42*T.size)
def limb(m,coat,px,at,r=(.092,.105,.07),toes=True):
    c=rgb(coat['stripe']) if coat['kind']=='points' else milk
    if coat['kind']=='solid':c=rgb(coat['fur'])
    coated(m,ball(at,r,28),lambda p:np.repeat(np.asarray(c)[None],len(p),0),px,long=.02)
    if toes:
        for k in(-1,0,1):m.mesh(tube(spline([(at[0]+k*.031,at[1]-r[1]*1.02,at[2]+.022),(at[0]+k*.032,at[1]-r[1]*1.1,at[2]-.004),(at[0]+k*.031,at[1]-r[1]*1.0,at[2]-.03)],10),.0048,6),felt(0xc99a86 if coat['kind']!='points' else 0x3b211c,.9,0))
def tailof(m,coat,px,points,r=.05):
    p=spline(points,70);g=unit(np.gradient(p,axis=0));near=lambda q:np.argmin(((q[:,None]-p[None,::2])**2).sum(-1),1)*2
    def tint(q):
        t=near(q)/69;c=np.repeat(rgb(coat['fur'])[None],len(q),0);k=coat['kind'];n=noise(q,30,4)-.5
        if k=='tabby':c=mix(c,rgb(coat['stripe']),((np.sin(t*24+n*1.6)>.25)|(t>.88))*.93)
        if k=='mask':c=mix(c,milk,smooth(.76,.82,t+n*.08))
        if k=='calico':c=mix(c,rgb(coat['stripe']),(noise(q,9,4)>.45)*1.)
        if k=='points':c=np.repeat(rgb(coat['stripe'])[None],len(q),0)
        return c
    coated(m,tube(p,np.linspace(r,r*.84,70),20),tint,px,long=.036,flow=lambda q:g[near(q)])
def spine(points,radius,n=60):
    'A body around a line. Returns its shape and, for points, how far along they are and how high on the side.'
    p=spline(points,n);t=np.linspace(0,1,n);w=np.interp(t,np.linspace(0,1,len(radius)),radius)*np.sqrt(np.clip(1-(2*t-1)**10,0,1));s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];g=unit(np.gradient(p,axis=0))
    def of(q):k=np.argmin(((q[:,None]-p[None])**2).sum(-1),1);return s[k],np.clip((q[:,2]-p[k,2])/np.maximum(w[k],.05),-1,1),g[k]
    return tube(p,np.maximum(w,.01),44),of
def bodied(m,coat,px,points,radius,back=1):
    shape,of=spine(points,radius);f=side(coat)
    def tint(q):s,up,_=of(q);return f(q,s,up)
    coated(m,shape,tint,px,flow=lambda q:of(q)[2]*back)
def kitty(px,coat='orange',pose='loaf',look=0.,flip=False,tilt=0.,tail=True):
    """One cat, about one unit wide, on z=0 and facing -y. `look` turns the head."""
    m=Model();c=coats_[coat]
    if pose=='loaf':
        bodied(m,c,px,[(0,.02,.26),(0,.2,.27),(0,.42,.24),(0,.56,.2)],[.27,.32,.31,.2]);face(m,c,px,Turn((0,-.02,.34),look,tilt*.3,tilt))
        for s in(-1,1):limb(m,c,px,(s*.155,-.27,.066))
        if tail:tailof(m,c,px,[(.18,.62,.08),(.42,.5,.07),(.5,.2,.06),(.42,-.06,.06),(.36,-.2,.09)])
    if pose=='sit':
        bodied(m,c,px,[(0,.2,.18),(0,.16,.32),(0,.06,.52),(0,.0,.68)],[.33,.33,.25,.19],-1)
        for s in(-1,1):
            f=side(c);coated(m,ball((s*.24,.05,.16),(.14,.22,.16),32),lambda p:f(p,p[:,2]*1.2,np.ones(len(p))*.5),px,flow=lambda p:np.tile([0,0,-1.],(len(p),1)))
            coated(m,tube(spline([(s*.1,-.08,.46),(s*.11,-.15,.26),(s*.115,-.18,.06)],20),.075,20),lambda p:np.repeat((milk if c['kind']!='points' else rgb(c['stripe']))[None],len(p),0),px,long=.03,flow=lambda p:np.tile([0,0,-1.],(len(p),1)))
            limb(m,c,px,(s*.115,-.22,.055),(.082,.1,.058));limb(m,c,px,(s*.29,-.16,.05),(.075,.11,.052),False)
        face(m,c,px,Turn((0,-.06,.86),look,tilt*.3,tilt))
        if tail:tailof(m,c,px,[(.16,.42,.07),(.42,.34,.06),(.5,.08,.06),(.36,-.16,.055),(.14,-.36,.055)])
    if pose=='lie':
        bodied(m,c,px,[(-.36,.0,.2),(-.1,.04,.24),(.24,.06,.25),(.52,.04,.2)],[.2,.235,.26,.2]);f=side(c)
        coated(m,ball((.42,-.08,.17),(.19,.15,.17),32),lambda p:f(p,p[:,0]*1.2,np.ones(len(p))*.5),px,flow=lambda p:np.tile([0,0,-1.],(len(p),1)))
        face(m,c,px,Turn((-.42,-.12,.32),-.15+look,.05,tilt or -.12))
        for x,y in((-.6,-.4),(-.36,-.43)):limb(m,c,px,(x,y,.062),(.085,.13,.06))
        limb(m,c,px,(.34,-.27,.05),(.12,.07,.05),False)
        if tail:tailof(m,c,px,[(.66,.04,.12),(.84,-.02,.07),(.86,-.2,.06),(.68,-.32,.055),(.5,-.38,.06)])
    if pose=='curl':
        a=np.linspace(-.35,1.3,7)*np.pi;bodied(m,c,px,[(math.cos(k)*.31,.05+math.sin(k)*.24,.2+.03*math.sin(k)) for k in a],[.17,.21,.235,.24,.24,.21,.15])
        face(m,c,px,Turn((-.2,-.24,.25),-.25+look,.1,tilt or -.3,.93))
        limb(m,c,px,(-.02,-.5,.055),(.1,.08,.052),False)
        if tail:tailof(m,c,px,[(.42,-.12,.12),(.36,-.32,.08),(.2,-.42,.07),(.06,-.47,.08)])
    if flip:
        for d in m.parts:
            solid=isinstance(d,bpy.types.Mesh);at=d.vertices if solid else d.position_data;key='co' if solid else 'vector';q=np.empty(len(at)*3,np.float32);at.foreach_get(key,q);q[::3]*=-1;at.foreach_set(key,q)
            if solid:d.flip_normals();d.update()
        m.marks=[(k,(-p[0],p[1],p[2]),z) for k,p,z in m.marks]
    return m
if __name__=='__main__':
    out,scale,samples=sys.argv[sys.argv.index('--')+1:][:3]
    awake='awake' in sys.argv
    s=stage(1600,1000,.05,1.8,1.9,lambda x,y:np.zeros(np.broadcast(x,y).shape),int(samples),float(scale));haze(0xfff1d2,60,95,.5);sky([(0,0xfffaf0),(1,0xb9e3fb)],(1,.97,.93),1.);sun((.62,.8,-.95),3.)
    terrain(lambda x,y,z:np.repeat(rgb(0xbfe08a)[None],len(x),0));px=.2*view.w
    for i,(c,p) in enumerate([('orange','loaf'),('gray','lie'),('calico','curl'),('tuxedo','sit'),('siamese','loaf'),('cream','lie'),('brown','curl'),('white','sit')]):
        place(kitty(px,c,p,flip=i>3),.15+.235*(i%4),.5+.42*(i//4),.2,turn=[.2,-.1,0,.25][i%4])
    render(out)

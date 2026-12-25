# The plush cats. blender -b --python cats.py -- <folder> [coat ...]
import sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from craft import *

milk=rgb(0xfff4e4);pink=rgb(0xff8f8c);dark=rgb(0x3b211c)
# fur, stripes, chest and the pattern they make.
coats=[
  dict(name='cream',fur=0xffdfae,stripe=0xe0752e,kind='tabby'),
  dict(name='orange',fur=0xfa7d14,stripe=0xb23c0c,kind='tabby'),
  dict(name='gray',fur=0x7f97ba,stripe=0x3f5480,kind='tabby'),
  dict(name='tuxedo',fur=0x352d3d,stripe=0x352d3d,kind='mask'),
  dict(name='brown',fur=0xa5642f,stripe=0x4f2a14,kind='tabby'),
  dict(name='calico',fur=0xfff0dc,stripe=0xf07a22,kind='calico'),
  dict(name='siamese',fur=0xf6dfbd,stripe=0x4d312a,kind='points')
]
# Two that only the long cats of long.py have.
more=[dict(name='white',fur=0xfffaf3,stripe=0xfffaf3,kind='solid'),dict(name='lilac',fur=0xc79cab,stripe=0xc79cab,kind='solid')]
def body(p):
    'A loaf: a round top, full cheeks and a flat bottom.'
    q=p.copy();low=np.clip(-q[:,2],0,1)
    q[:,0]*=1+.07*low;q[:,2]=np.where(q[:,2]<0,-np.abs(q[:,2])**1.12*.98,q[:,2])
    return q
def ear(s):
    # A rounded triangle, a little hollow in front.
    def shape(p):
        h=(p[:,2]+1)/2;w=np.where(h<.5,1,1-.62*((h-.5)*2)**1.5);q=p.copy()
        q[:,0]=p[:,0]*w;q[:,1]=p[:,1]*w*.55
        return q
    v,f=ball((0,0,0),(.128,.13,.158),48,shape)
    v=turned(v,s*.42,'y')+np.array([s*.238,.0,.236])
    return v,f
def paint(coat,p,part,rng):
    'The color of the fur at every root.'
    x,d,z=p[:,0],-p[:,1],p[:,2];fur,stripe=rgb(coat['fur']),rgb(coat['stripe']);kind=coat['kind']
    wob=(noise(p,16,1)-.5)*.05+(noise(p,40,2)-.5)*.025;c=np.repeat(fur[None],len(p),0)
    def oval(cx,cz,a,b,turn=0):
        u,v=x-cx,z-cz;co,si=math.cos(turn),math.sin(turn)
        return np.hypot((u*co+v*si)/a,(-u*si+v*co)/b)
    front=smooth(-.02,.06,d)
    if kind=='tabby' and part!='paw':
        s=np.zeros(len(p))
        for cx,cz,a,b,t in [(0,.262,.03,.092,0),(.083,.262,.024,.074,-.3),(-.083,.262,.024,.074,.3)]:s=np.maximum(s,1-smooth(.72,1.12,oval(cx,cz,a,b,t)+wob*5))
        for sx in (-1,1):
            for cz,b in [(.085,.021),(.005,.024),(-.08,.022)]:
                bow=cz+.25*(np.abs(x)-.4)
                s=np.maximum(s,(1-smooth(.6,1.2,np.abs(z-bow)/b+wob*6))*smooth(.262,.33,sx*x+wob))
        c=mix(c,stripe,s*.93)
    if kind=='calico' and part!='paw':
        n=noise(p*np.array([1,.6,1]),5.2,8)
        a=smooth(.5,.53,n+wob+.16*(x>0)*smooth(.02,.2,z)-.1);b=smooth(.5,.53,noise(p,4.7,23)+wob+.2*(x<0)*smooth(.05,.22,z)-.1)
        c=mix(c,stripe,a);c=mix(c,rgb(0x4a3f45),b)
    if kind=='points':
        c=mix(c,stripe,(1-smooth(.35,1.15,oval(0,-.03,.2,.2)+wob*4))*.8*front)
        if part in('ear','paw','tail'):c=np.repeat(stripe[None],len(p),0)
    if kind=='mask':m=1-smooth(.86,1.06,oval(0,-.19,.262,.255)+wob*3);m=np.maximum(m,(1-smooth(.8,1.15,oval(0,.06,.05,.17)+wob*4))*(z<.2))
    else:m=1-smooth(.82,1.1,oval(0,-.21,.235,.215)+wob*3)
    if kind!='points':c=mix(c,milk,m*front*(part!='ear'))
    if part=='paw' and kind!='points':c=np.repeat(milk[None],len(p),0)
    if part!='ear':
        for sx in (-1,1):c=mix(c,pink,(1-smooth(.3,1.2,oval(sx*.25,-.082,.07,.044)))*.86*front)
    return np.clip(c*(1+(rng.random((len(p),1))-.5)*.22),0,1)

def coatof(coat,v,f,count,long,part,rng,mat,down=.5):
    r,n=scatter(v,f,count,rng);p=r
    # Fur grows away from the nose and hangs a little.
    away=unit(p-np.array([0,-.34,-.06]));side=unit(away-n*np.sum(away*n,1,keepdims=True))
    d=unit(n*1+side*.75+rng.normal(size=r.shape)*.2+np.array([0,0,-.18]))
    c=paint(coat,p,part,rng)
    L=np.asarray(long(p) if callable(long) else long)*(.72+.5*rng.random(len(p)))*(.86+.3*noise(p,30,5))
    return hair(r,d,L,c,mat,.0021,6,np.array([0,0,-.35])*down+side*.25)

def studio(ortho=1.1,size=640,samples=256):
    s=start(size,size,samples)
    camera((0,-6,0),(0,0,0),ortho)
    world((1,.95,.92),.95)
    light((-2.2,-3.2,3.4),(0,0,0),135,1.6,(1,.965,.9))
    light((2.6,-3,-1.6),(0,0,0),46,3,(1,.88,.82))
    light((.2,-5,-.8),(0,0,-.1),46,2.4,(1,.93,.85))
    light((.6,2.4,2.6),(0,0,0),70,1.5,(1,.95,.88))
    return s

def cat(coat,path):
    rng=np.random.default_rng(7);studio();fur=hairy(.5,.12)
    skin=material(coat['fur'],.9)
    v,f=ball((0,0,-.03),(.385,.285,.325),96,body)
    # The skin has the colors of the fur, because it shows between the hairs.
    mesh(v,f,material(0xffffff,1,tint='tint'),paint(coat,v,'body',rng)*.6)
    def long(p):
        face=np.exp(-((p[:,0]/.2)**2+((p[:,2]+.03)/.17)**2))*(p[:,1]<0)
        return .046-.03*face+.012*smooth(-.1,-.3,p[:,2])
    coatof(coat,v,f,190000,long,'body',rng,fur)
    for s in (-1,1):
        e,g=ear(s);mesh(e,g,skin)
        r,n=scatter(e,g,26000,rng);c=paint(coat,r,'ear',rng)
        # The hollow of the ear is pink with longer, pale hair.
        mid=np.array([s*.244,0,.25]);q=turned(r-mid,-s*.42,'y')
        taper=1-.55*np.clip((q[:,2]+.02)/.12,0,1)
        inside=(1-smooth(.8,1.06,np.hypot(q[:,0]/(.074*taper),(q[:,2]+.02)/.112)))*(n[:,1]<-.2)
        c=mix(c,pink*.95+.05,inside*.92)
        hair(r,unit(n+rng.normal(size=r.shape)*.22+np.array([s*.15,0,.5])),(.024-.013*inside)*(.7+.6*rng.random(len(r))),c,fur,.0019,5)
        w,g=ball((s*.17,-.205,-.322),(.092,.095,.07),40);mesh(w,g,material((rgb(coat['stripe']) if coat['kind']=='points' else milk)*.8,1))
        coatof(coat,w,g,17000,.02,'paw',rng,fur,.2)
        for k in (-1,0,1):
            t,g2=tube(spline([(s*.17+k*.031,-.312,-.3),(s*.17+k*.032,-.318,-.325),(s*.17+k*.031,-.306,-.352)],12),.0045,8);mesh(t,g2,material(rgb(0xc99a86) if coat['kind']!='points' else dark,.9))
        for k,(a,b) in enumerate([(.02,.05),(.0,-.004),(-.024,-.058)]):
            t,g2=tube(spline([(s*.25,-.3,-.075+a*.8),(s*.35,-.3,-.07+a*.8+b*.4),(s*.445,-.27,-.078+a*.8+b*.8)],20),np.linspace(.0027,.0008,20),6);mesh(t,g2,material(0xfffaf2,.5))
        line,g2=tube(spline([(0,-.322,-.075),(s*.007,-.326,-.1),(s*.03,-.324,-.118),(s*.055,-.316,-.112),(s*.066,-.309,-.095)],30),.0066,10);mesh(line,g2,material(dark,.6))
    def tri(p):
        q=p.copy();q[:,0]*=.62+.42*(p[:,2]+1)/2*1.25;return q
    v,f=ball((0,-.325,-.058),(.031,.018,.021),32,tri);mesh(v,f,material(0xf0757a,.35,coat=.6,soft=.02))
    finish(path)

def tail(coat,path):
    'Drawn around its root, so it can swish.'
    rng=np.random.default_rng(3);studio();fur=hairy(.5,.12)
    p=spline([(0,0,0),(.13,0,-.012),(.225,0,.06),(.232,0,.185),(.175,0,.27)],60)
    v,f=tube(p,np.linspace(.05,.041,60),24);mesh(v,f,material(np.clip(rgb(coat['fur'])*.55,0,1),1))
    r,n=scatter(v,f,60000,rng);near=np.argmin(((r[:,None]-p[None,::2])**2).sum(-1),1)*2;t=near/59
    along=unit(np.gradient(p,axis=0))[near];c=np.repeat(rgb(coat['fur'])[None],len(r),0)
    if coat['kind']=='tabby':
        ring=(np.sin(t*21+(noise(r,30,4)-.5)*1.6)>.25)|(t>.86);c=mix(c,rgb(coat['stripe']),ring*.93)
    if coat['kind']=='mask':c=mix(c,milk,smooth(.76,.82,t+(noise(r,40,4)-.5)*.08))
    if coat['kind']=='calico':c=mix(c,rgb(coat['stripe']),(noise(r,9,4)>.45)*1.);c=mix(c,rgb(0x4a3f45),smooth(.72,.78,t)*1.)
    if coat['kind']=='points':c=np.repeat(rgb(coat['stripe'])[None],len(r),0)
    c=np.clip(c*(1+(rng.random((len(r),1))-.5)*.22),0,1)
    hair(r,unit(n+along*.9+rng.normal(size=r.shape)*.22),.036*(.7+.6*rng.random(len(r))),c,fur,.0021,5)
    finish(path)

def eye(path):
    studio(.2,320);v,f=ball((0,0,0),(.056,.036,.068),64)
    mesh(v,f,material(0x1d0f0d,.18,coat=1))
    v,f=ball((0,-.012,-.028),(.036,.026,.03),48);mesh(v,f,material(0x6b3a22,.3))
    for x,z,a in [(-.018,.025,.0175),(.021,-.018,.0075)]:
        v,f=ball((x,-.04,z),(a,.003,a*1.12),32);mesh(v,f,material(0xffffff,.5,glow=1.6))
    finish(path)
def lid(path):
    'A closed eye. Upwards it is a smile, turned over it is asleep.'
    studio(.2,320);v,f=tube(spline([(-.06,0,-.022),(-.034,0,.016),(0,0,.03),(.034,0,.016),(.06,0,-.022)],40),.0115,14)
    mesh(v,f,material(0x3b211c,.7));finish(path)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:];out,only=args[0],args[1:]
    for c in coats+more:
        if not only and c in more:continue
        if only and only!=['--save'] and c['name'] not in only:continue
        cat(c,out+'/cat-'+c['name']+'.png');tail(c,out+'/tail-'+c['name']+'.png')
    eye(out+'/eye.png');lid(out+'/lid.png')

# The quilt: stuffed patches, embroidered crosses and felt flowers, seen from above.
# blender -b --python board.py -- <folder> [samples] [name...] [--save]
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *

def table(size,wide,samples):
    s=start(size,size,samples,True,'Khronos PBR Neutral');s.cycles.max_bounces=5
    camera((0,-20,0),(0,0,0),ortho=wide);world((1,.97,.94),.62)
    light((-3.2,-4.2,4.6),(0,0,0),430,2.2,(1,.965,.9));light((3,-5,-2),(0,0,0),70,4,(1,.9,.85))
    view.w,view.h,view.f,view.eye,view.k=size,size,1,3,1.;view.ratio=1;view.rng=np.random.default_rng(11);view.things=[];view.notes=[];view.ground=lambda x,y:np.zeros(np.broadcast(x,y).shape);haze(0xffffff,900,901,0)
    return s

# Every color has a print of its own.
def dots(x,z):q=np.stack([x*5.2+(np.round(z*5.2)%2)*.5,z*5.2],-1);d=q-np.round(q);return np.hypot(d[...,0],d[...,1])<.2
def gingham(x,z):return .5*((np.floor(x*7+.5)%2)+(np.floor(z*7+.5)%2))
def stripes(x,z):return (np.abs((x*8)%1-.5)<.2)*1.
def slant(x,z):return (np.abs(((x+z)*6)%1-.5)<.2)*1.
def repeat(shape,step):
    'Little figures, every second row shifted.'
    def f(x,z):
        r=np.round(z/step);a=x-(r%2)*step/2;return shape(a-np.round(a/step)*step,z-r*step)*1.
    return f
def heart_(x,z):x,z=x/.055,(z+.008)/.055;return (x*x+z*z-.75)**3-x*x*z**3<0
def paw(x,z):
    m=((x/.042)**2+((z+.022)/.034)**2)<1
    for a,b in((-.047,.012),(-.018,.042),(.018,.042),(.047,.012)):m|=np.hypot(x-a,z-b)<.0165
    return m
def plus(x,z):return (np.minimum(np.abs(x),np.abs(z))<.014)&(np.maximum(np.abs(x),np.abs(z))<.045)
def bloom_(x,z):a=np.arctan2(x,z);r=np.hypot(x,z);return (r<.036+.02*np.abs(np.cos(2.5*a)))&(r>.013)
def star_(x,z):a=np.arctan2(x,z);t=np.abs(((a*5/(2*np.pi))%1)-.5)*2;return np.hypot(x,z)<.024+.034*t
def check(x,z):return ((np.floor(x*6+.5)+np.floor(z*6+.5))%2)*1.
def waves(x,z):return (np.abs(((z+.02*np.sin(x*24))*7)%1-.5)<.17)*1.
def rings(x,z):q=np.stack([x*4.6+(np.round(z*4.6)%2)*.5,z*4.6],-1);d=q-np.round(q);r=np.hypot(d[...,0],d[...,1]);return (r<.3)&(r>.17)
prints=[gingham,repeat(bloom_,.2),dots,stripes,repeat(heart_,.2),repeat(paw,.24),slant,check,repeat(star_,.2),waves,repeat(plus,.17)]
colors=[0xff9388,0x7bdbb2,0xffda65,0x82c9ff,0xc5a0ff,0xffabe2,0xb7df59,0xffa450,0x8093ef,0x5edbe2,0xe5c5a7]
def outline(u,half,r):
    'A rounded square, walked at an even pace.'
    side=2*(half-r);arc=r*np.pi/2;s=(np.asarray(u)%1)*4*(side+arc);k=(s//(side+arc)).astype(int);t=s-k*(side+arc);a=np.clip((t-side)/r,0,np.pi/2);x=np.where(t<side,t-side/2,side/2+np.sin(a)*r);z=np.where(t<side,half,half-r+np.cos(a)*r)
    c,q=np.cos(-k*np.pi/2),np.sin(-k*np.pi/2);return np.stack([x*c-z*q,x*q+z*c],-1)
def height(x,z,half=.485,r=.12):
    'A cushion that is pulled down along its seam.'
    q=np.maximum(np.abs(np.stack([x,z],-1))-(half-r),0);d=np.clip((r-np.hypot(q[...,0],q[...,1])-np.minimum(np.maximum(np.abs(x),np.abs(z))-(half-r),0)*0),0,None);e=np.minimum(half-np.abs(x),half-np.abs(z));d=np.where((q>0).all(-1),d,e)
    h=.15*np.sqrt(np.clip(1-(1-np.clip(d/.16,0,1))**2,0,1))+.035*np.clip(d/half,0,1);return h-.03*np.exp(-((d-.062)/.017)**2),d
def cushion(k,path,samples,size=288):
    table(size,1.06,samples);n=300;a=np.linspace(-.485,.485,n);x,z=np.meshgrid(a,a);h,d=height(x,z);wr=noise(np.c_[x.ravel()*3,z.ravel()*3,np.full(n*n,k*3.)],2.2,k).reshape(n,n);h=h+(wr-.5)*.022*np.clip(d/.2,0,1)
    base=rgb(colors[k]);p=np.asarray(prints[k](x,z),float);pale=np.clip(base*.35+.65*np.ones(3),0,1);c=mix(np.broadcast_to(base*.93,(n,n,3)),pale,p*(.5 if k not in(0,7) else .34)*np.clip((d-.075)/.012,0,1));c=c*(1-.18*np.exp(-((d-.062)/.012)**2))[...,None]
    v=np.stack([x,-h,z],-1).reshape(-1,3);inside=(d>0)|(np.hypot(np.maximum(np.abs(x)-.365,0),np.maximum(np.abs(z)-.365,0))<=.12);idx=np.arange(n*n).reshape(n,n);f=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4);f=f[inside.ravel()[f].all(1)]
    m=material(0xffffff,.95,sheen=.5,tint='tint');t=m.node_tree;b=t.nodes['Principled BSDF'];co=t.nodes.new('ShaderNodeTexCoord');bump=t.nodes.new('ShaderNodeBump');add=t.nodes.new('ShaderNodeMath');add.operation='ADD'
    # Woven threads
    for i,axis in enumerate(('X','Z')):
        w=t.nodes.new('ShaderNodeTexWave');w.bands_direction=axis;w.inputs['Scale'].default_value=17;w.inputs['Distortion'].default_value=.6;w.inputs['Detail Scale'].default_value=4;t.links.new(co.outputs['Object'],w.inputs[0]);t.links.new(w.outputs[1],add.inputs[i])
    bump.inputs['Strength'].default_value=.5;bump.inputs['Distance'].default_value=.0045;t.links.new(add.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],b.inputs['Normal']);mesh(v,f,m,np.clip(c,0,1).reshape(-1,3))
    # The binding: a rounded roll around the edge, and stitches in a pale thread.
    u=np.linspace(0,1,241)[:-1];e=outline(u,.474,.115);roll=np.c_[e[:,0],np.full(240,-.03),e[:,1]];mesh(*tube(np.vstack([roll,roll[:1]]),.0185,12,False),felt(np.clip(base*.82,0,1)))
    thread=felt(np.clip(base*.2+.8,0,1),.7);s=36
    for j in range(s):
        q=outline((j+np.linspace(.2,.8,9))/s+.004,.421,.075);w=np.linspace(0,1,9);y=-height(q[:,0],q[:,1])[0]-.004-.007*np.sin(w*np.pi);mesh(*tube(np.c_[q[:,0],y,q[:,1]],.0075,8),thread)
    finish(path)

def cross(color,path,samples,badge=None):
    'Two bars of satin stitch.'
    table(224,.76,samples);dark=rgb(color);r=np.random.default_rng(3)
    if badge is not None:Model().mesh(turnedface(ball((0,0,0),(.305,.305,.05),64),0),felt(badge)).put((0,.03,0));m=felt(np.clip(rgb(badge)*.8,0,1));[mesh(*tube(np.c_[np.sin(q)*.268,np.full(5,-.022),np.cos(q)*.268],.006,8),m) for q in (k*2*np.pi/26+np.linspace(.04,.17,5) for k in range(26))]
    for s in(1,-1):
        d=np.array([math.cos(math.pi/4),0,s*math.sin(math.pi/4)]);o=np.array([-d[2],0,d[0]]);up=-.028 if s>0 else -.058
        core=np.array([d*t+[0,up+.014,0] for t in np.linspace(-.225,.225,20)]);mesh(*tube(core,.044,16),felt(np.clip(dark*.6,0,1)))
        for k in range(52):
            t=(k-25.5)/51*.5;w=.058*math.sqrt(max(.12,1-(abs(t)/.262)**6));a=np.linspace(-1,1,13);lean=.016;p=np.array([d*(t+lean*q)+o*q*w+[0,up-.026*math.sqrt(max(0,1-q*q*.96)),0] for q in a]);mesh(*tube(p,.0066,8),felt(np.clip(dark*(.86+.3*r.random()),0,1),.55,sheen=.3))
    finish(path)
def turnedface(shape,_):v,f=shape;return np.c_[v[:,0],v[:,2],v[:,1]],[q[::-1] for q in f]

def ribs(m,points,color,wide=.007,y=-.075):m.mesh(tube(np.c_[np.asarray(points)[:,0],np.full(len(points),y),np.asarray(points)[:,1]],wide,8),felt(color))
def curve(radius,steps=120):a=np.arange(steps)/steps*2*np.pi;r=radius(a);return np.c_[np.sin(a)*r,np.cos(a)*r]
def hem(m,o,color,z=.02,grow=1.):
    'Tiny stitches just inside an outline.'
    o=np.asarray(o);c=o.mean(0);n=len(o);k=0;way=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([o,o[:1]]),axis=0).T))];q=np.vstack([o,o[:1]]);count=int(way[-1]/.05)
    for j in range(count):t=(j+np.linspace(.2,.75,5))/count*way[-1];p=np.c_[np.interp(t,way,q[:,0]),np.interp(t,way,q[:,1])];p=c+(p-c)*grow;ribs(m,p,color,.0048,-z)
def flower(n,golden,path,samples):
    table(256,.8,samples);m=Model();view.rng=np.random.default_rng(n)
    gold=(0xffc526,0xfff0a6,0xb9781c);body,detail,edge={5:(0xfffdf4,0xffb52e,0xe9d6ae),6:(0xffc6d8,0xe8688f,0xfff4f6),7:(0xff9a76,0xffe6cf,0xfffaf0),8:(0xf26a50,0xfff6e2,0xfffaf0),9:(0xf27b33,0xffc27a,0xfffaf0),10:(0xffffff,0xcfe4ff,0x8db4ea),11:(0xffe47c,0xfff8cf,0x8a76cf)}[n] if not golden else gold
    if n==5:
        for ring,(count,long,y) in enumerate(((11,.29,0),(9,.235,.03))):
            for k in range(count):v,f=petal(long,.135,.03,.45,.35,.1,32,.012);v=turned(v,2*np.pi*(k+.5*ring)/count,'z');m.mesh((np.c_[v[:,0],-v[:,2]-y,v[:,1]],[q[::-1] for q in f]),felt(np.clip(rgb(body)*(.93+.07*view.rng.random()),0,1)))
        v,f=ball((0,-.05,0),(.085,.055,.085),40);plush(m,(v,f),0xffa51e if not golden else 0xe08a1c,256/.8,5,1.2,.75,wild=.25)
    elif n==6:
        for k in range(5):
            v,f=petal(.29,.27,.03,.35,.25,.12,40,.02);e=v[:,0]/.29;v[:,0]-=np.clip(e-.78,0,1)*.9*(1-smooth(0,.05,np.abs(v[:,1])))*.29;v=turned(v+[.012,0,0],2*np.pi*k/5+np.pi/2,'z');m.mesh((np.c_[v[:,0],-v[:,2]-.012*(k%2),v[:,1]],[q[::-1] for q in f]),felt(np.clip(rgb(body)*(.95+.06*(k%2)),0,1)))
        for k in range(10):a=2*np.pi*(k+.5)/10;l=.1+.03*(k%2);p=np.outer(np.linspace(.02,l,8),[math.sin(a),math.cos(a)]);ribs(m,p,detail,.0052,-0.055);m.mesh(ball((math.sin(a)*l,-.062,math.cos(a)*l),(.014,.01,.014),14),felt(0xffd25e if not golden else 0xa8641c))
        m.mesh(ball((0,-.045,0),(.036,.026,.036),24),felt(detail))
    elif n==7:
        o=curve(lambda a:.2+.092*np.cos(5*a)+.02*np.cos(10*a));m.mesh(slab(o*1.08,.05,.7,9),felt(edge));v,f=slab(o,.1,1.6,13);m.mesh((v-[0,.03,0],f),felt(body))
        for k in range(5):
            a=k*2*np.pi/5
            for j,d in enumerate((.06,.105,.15,.19,.225)):m.mesh(ball((math.sin(a)*d,-.088+.01*j,math.cos(a)*d),(.0165-.0017*j,.012,.0165-.0017*j),16),felt(detail))
            for s in(-1,1):b=a+s*.32;m.mesh(ball((math.sin(b)*.105,-.08,math.cos(b)*.105),(.01,.008,.01),12),felt(detail))
        m.mesh(ball((0,-.09,0),(.02,.014,.02),16),felt(detail))
    elif n==8:
        t=np.linspace(0,np.pi,40);cap=np.vstack([np.c_[-np.cos(t)*.285,np.sin(t)*.27-.005],np.c_[np.cos(t[1:-1])*.285,-np.sin(t[1:-1])*.05-.005]]);stem=spline([(-.075,.0),(.075,.0),(.082,-.1),(.105,-.2),(.06,-.25),(-.06,-.25),(-.105,-.2),(-.082,-.1),(-.075,0)],60)[:-1] if 0 else spline([(-.075,0,0),(.0,.01,0),(.075,0,0),(.082,-.1,0),(.105,-.2,0),(.05,-.25,0),(-.05,-.25,0),(-.105,-.2,0),(-.082,-.1,0)],70)[:,:2]
        c=cap.mean(0);m.mesh(slab(c+(cap-c)*1.09,.045,.7,9),felt(edge));c=stem.mean(0);m.mesh(slab(c+(stem-c)*1.16,.045,.7,9),felt(edge));v,f=slab(stem,.08,1.4,11);m.mesh((v-[0,.02,0],f),felt(0xf3dfc0 if not golden else detail));v,f=slab(cap,.13,1.6,13);m.mesh((v-[0,.045,0],f),felt(body))
        for x,z,r in((-.15,.075,.045),(.025,.17,.052),(.175,.06,.038),(.02,.04,.03),(-.055,.215,.022)):m.mesh(ball((x,-.112,z),(r,.014,r*.94),24),felt(detail))
        for k in range(7):x=(k-3)*.055;ribs(m,np.c_[np.full(4,x*.75),np.linspace(-.052,-.078,4)],0xd9bf98 if not golden else edge,.004,-.075)
    elif n==9:
        o=np.asarray(mapleleaf,float)*.31+[0,-.02];k=np.vstack([o,o[:1]]);o=np.array([k[int(t)]*(1-t%1)+k[int(t)+1]*(t%1) for t in np.linspace(0,len(o)-1e-6,160)[:-1]]);c=o.mean(0);m.mesh(slab(c+(o-c)*1.1,.045,.6,9),felt(edge));m.mesh(tube(spline([(0,-.03,-.1),(.01,-.03,-.2),(.03,-.03,-.29)],20),.017,12),felt(0xb5562a if not golden else 0xb9781c));v,f=slab(o,.09,1.1,11);m.mesh((v-[0,.03,0],f),felt(body))
        for a,l in((0,.26),(.95,.25),(-.95,.25),(1.75,.12),(-1.75,.12)):ribs(m,np.array([(math.sin(a)*l*t,-.1+math.cos(a)*l*t) for t in np.linspace(0,1,12)]),detail,.0062,-.078)
    elif n==10:
        for grow,c,y in((.024,edge,0),(0,body,.03)):
            for k in range(6):
                a=k*np.pi/3;d=np.array([math.sin(a),0,math.cos(a)]);s=np.array([d[2],0,-d[0]]);g=lambda *p:np.array(p)-[0,y,0];m.mesh(tube(g(d*0,d*.15,d*.285),.024+grow,14),felt(c))
                for z in(-1,1):m.mesh(tube(g(d*.125,d*.165+s*z*.04,d*.2+s*z*.08),.018+grow,12),felt(c));m.mesh(tube(g(d*.205,d*.23+s*z*.025,d*.255+s*z*.05),.0145+grow,12),felt(c))
        m.mesh(ball((0,-.05,0),(.05,.03,.05),30),felt(detail))
        for k in range(6):a=k*np.pi/3+np.pi/6;m.mesh(ball((math.sin(a)*.075,-.045,math.cos(a)*.075),(.015,.012,.015),14),felt(detail))
    else:
        o=curve(lambda a:.29-.125*(np.abs(((a*5/(2*np.pi)+.5)%1)-.5)*2)**.9);m.mesh(slab(o*1.12,.045,.7,9),felt(edge));v,f=slab(o,.13,1.8,13);m.mesh((v-[0,.04,0],f),felt(body));hem(m,o,detail,.09,.78)
        for s in(-1,1):m.mesh(ball((s*.05,-.112,.005),(.013,.008,.017),16),felt(0x4a3338));m.mesh(ball((s*.09,-.1,-.03),(.02,.008,.012),16),felt(0xff9f94))
        m.mesh(tube(spline([(-.02,-.114,-.022),(0,-.115,-.036),(.02,-.114,-.022)],10),.005,8),felt(0x4a3338))
    m.put((0,0,0));finish(path)

if __name__=='__main__':
    out,*more=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--save'];samples=int(more[0]) if more else 192;only=more[1:];jobs={}
    for k in range(11):jobs[f'pad-{k}']=lambda p,k=k:cushion(k,p,samples)
    for name,color,badge in(('green',0x2f9a62,0xfffdf2),('brown',0x7a5238,None),('gold',0xffc93d,0x623b16),('red',0xe5483f,0xfffdf2)):jobs['cross-'+name]=lambda p,color=color,badge=badge:cross(color,p,samples,badge)
    for n in range(5,12):
        for g in(0,1):jobs[f'bloom-{n}-{g}']=lambda p,n=n,g=g:flower(n,g,p,samples)
    for name,job in jobs.items():
        if not only or any(name.startswith(o) for o in only):fabric.clear();job(f'{out}/{name}.png')

# Everything small that moves or grows in front of the landscapes: the plants of
# the garden, what floats in the air, and clouds.
# blender -b --python bits.py -- <folder> [scale] [samples] [name...] [--save]
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
import scenes

def plate(w,h,wide,samples=128,lean=26,low=.5,key=3.,warm=(1,.96,.88),fill=(.97,.97,1),strength=.95):
    'A clear picture, `wide` units across, seen from a little above. The origin is centered, `low` from the bottom.'
    s=start(w,h,samples,True,'Khronos PBR Neutral');s.cycles.max_bounces=6;s.cycles.transparent_max_bounces=16
    a=math.radians(lean);up=np.array([0,math.sin(a),math.cos(a)]);ahead=np.array([0,math.cos(a),-math.sin(a)]);c=up*wide*(.5-low)*h/w
    cam=camera(c-ahead*20,c,ortho=max(wide,wide*h/w));world(fill,strength);sun((.42,.5,-1.),key,warm)
    view.w,view.h,view.hz,view.f,view.eye,view.k=w,h,0,1,3,1.;view.ratio=h/w;view.rng=np.random.default_rng(11);view.things=[];view.ground=lambda x,y:np.zeros(np.broadcast(x,y).shape);haze(0xffffff,900,901,0);return s
def catcher():
    'Only the shadow of the ground is kept.'
    v=np.array([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],float);o=mesh(v,[(0,1,2,3)],material(0xffffff,1.));o.is_shadow_catcher=True
def turf(colors,long=.12,count=900,wide=.17,seed=1):
    'A little of the lawn, so that a plant does not stand on the edge of nothing.'
    r=np.random.default_rng(seed);a,d=r.random(count)*6.28,wide*r.random(count)**.6;p=np.c_[np.cos(a)*d,np.sin(a)*d*.75,np.full(count,-.01)]
    c=np.array([rgb(k) for k in colors])[r.integers(0,len(colors),count)]*(1+(r.random((count,1))-.5)*.3)
    n=unit(np.c_[r.normal(size=(count,2))*.4,np.ones(count)]);hair(p,n,long*(.5+.7*r.random(count))*(1.1-.6*d/wide),np.clip(c,0,1),fiber(),.0055,5,np.c_[n[:,:2]*.7,np.full(count,-.25)],.25)
def mound(color,size=(.2,.15,.05),rough=.9):Model().mesh(ball((0,0,0),size,40),felt(color,rough)).put((0,0,0))

lawns={5:(0xb5e08a,0xcbe99c,0xa3d680),6:(0xc4e3a0,0xd7ecb4,0xb0d892),8:(0xa6d683,0xbfe494,0x92c878),9:(0xd8d487,0xe9dc98,0xc8cb7a)}
def shoot(px,colors):
    'A young cherry twig in blossom.'
    m=Model();p=spline([(0,0,-.03),(.03,0,.2),(-.02,0,.42),(.04,0,.62)],40);m.mesh(tube(p,np.linspace(.022,.01,40),10),wood(0x8a6258,scale=4));r=np.random.default_rng(4)
    for i,(k,s) in enumerate([(14,-1),(20,1),(26,-1),(31,1),(39,0)]):
        q=p[k];e=q+np.array([s*.13,-.04,.07 if s else .03]);m.mesh(tube(spline([q,(q+e)/2+[0,0,.0],e],10),.007,8),wood(0x8a6258,scale=4))
        for a in range(5):m.mesh(facing(petal(.1,.085,.014,.55,.25,groove=.3),1.05-.35*(i%2),e,a*2*math.pi/5+i),felt(colors[(i+a)%2]))
        m.mesh(facing(ball((0,0,.012),(.022,.022,.014),12),1.05-.35*(i%2),e),felt(0xe2557f))
    return m
plants={
    5:[lambda q:daisy(q,tilt=.95,size=.29),lambda q:tulip(q),lambda q:daisy(q,0xffd45c,0xb9683a,16,.72,.95,.29)],
    6:[lambda q:shoot(q,(0xffb7cd,0xffd3e0)),lambda q:daisy(q,0xffa9c8,0xffe9a0,9,.66,.95,.27),lambda q:shoot(q,(0xfff0f4,0xffd9e4))],
    7:[lambda q:scallop(q,0xffb9a4),lambda q:coral(q),lambda q:pinwheel(q)],
    8:[lambda q:mushroom(q,0xee6a50),lambda q:mushroom(q,0xf3a03c,0xfff3d6,tall=.46),lambda q:mushroom(q,0x8fa8e6,0xf4f7ff,tall=.62)],
    9:[lambda q:maple(q,(0xf08a3c,0xffb04a,0xe2623c,0xffc766),9),lambda q:maple(q,(0xe25a3c,0xf07a48,0xcf4a36,0xff9a5c),9),lambda q:pumpkin(q)],
    10:[lambda q:pine(q,0x6fa598,(0x6fa598,0x86b8a8,0x5e9488),.8,5),lambda q:snowman(q),lambda q:scenes.twig(q)],
}
sizes={(6,0):1.22,(6,2):1.3,(7,0):.95,(7,1):1.,(8,0):.86,(8,1):.86,(8,2):.8,(9,0):.72,(9,1):.72,(9,2):.62,(10,0):.66,(10,1):.72,(10,2):1.1}
def garden(n,k,path,scale,samples):
    w,h=round(240*scale),round(320*scale);plate(w,h,.9,samples,low=.13);catcher()
    if n in lawns:turf(lawns[n],seed=k+3)
    elif n==7:mound(0xf6dcaa,(.24,.17,.045))
    else:mound(0xf6faff,(.26,.19,.05))
    z=sizes.get((n,k),1.);plants[n][k](w/.9*z).put((0,0,.02 if n==7 else 0),z);finish(path)

def soft_star(px,color,shine=.5):
    o=np.array([(math.sin(a)*(1 if i%2==0 else .56),math.cos(a)*(1 if i%2==0 else .56)) for i,a in enumerate(np.arange(10)*math.pi/5)]);o=spline(np.vstack([o,o[:1]]),80)[:-1]*.5
    return Model().mesh(slab(o,.22,.9,9),material(color,.8,sheen=.4,glow=shine))
def flake(px,color):
    m=Model();c=felt(color,.7)
    for a in range(6):
        t=a*math.pi/3;d=np.array([math.sin(t),0,math.cos(t)]);s=np.array([d[2],0,-d[0]]);m.mesh(tube(spline([d*0,d*.25,d*.48],10),.042,10),c)
        for z in(-1,1):m.mesh(tube(spline([d*.24,d*.31+s*z*.07,d*.37+s*z*.14],8),.03,8),c)
    return m
def heart(px,color):
    t=np.linspace(0,2*np.pi,90)[:-1];return Model().mesh(slab(np.c_[16*np.sin(t)**3,13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)]/34,.3,1.4,11),felt(color,.8))
def flat(shape):return moved(shape,turn=math.pi/2,axis='x')
def blossom(px,color,long=.94,wide=.62,notch=True):
    'One petal that faces the viewer.'
    v,f=petal(long,wide,.05,.42,.3,.12,56,.5);v=v-[long/2,0,0]
    if notch:e=v[:,0]/long+.5;v[:,0]-=np.clip(e-.8,0,1)*.9*(1-smooth(0,.16,np.abs(v[:,1])))*long
    v=np.c_[v[:,1],-v[:,2],v[:,0]];return Model().mesh((v,f),felt(color))
def autumnleaf(px,color):
    o=np.asarray(mapleleaf,float);o=o-(o.max(0)+o.min(0))/2;o/=np.abs(o).max()*2.05;k=np.vstack([o,o[:1]]);return Model().mesh(slab(np.array([k[int(t)]*(1-t%1)+k[int(t)+1]*(t%1) for t in np.linspace(0,len(o)-1e-6,120)[:-1]]),.07,.9,7),felt(color))
def greenleaf(px,color):
    t=np.linspace(-1,1,60);w=.27*np.cos(t*np.pi/2)**.8*(1-.28*t);o=np.r_[np.c_[w,t*.48],np.c_[-w,t*.48][::-1][1:-1]];m=Model().mesh(slab(o,.07,1.,9),felt(color))
    return m.mesh(tube(spline([(0,-.06,-.56),(0,-.06,-.2),(0,-.05,.4)],24),np.linspace(.024,.008,24),8),felt(np.clip(rgb(color)*.8,0,1)))
def wing(o,at,spin,size):q=np.asarray(o)*size;c,s_=math.cos(spin),math.sin(spin);return np.c_[q[:,0]*c-q[:,1]*s_+at[0],q[:,0]*s_+q[:,1]*c+at[1]]
def butterfly(px,color,rim,dot):
    'Seen from above; it flaps by getting narrower.'
    m=Model();t=np.linspace(0,2*np.pi,49)[:-1];egg=np.c_[np.sin(t)*(.5+.16*np.cos(t)),np.cos(t)*.95]
    for sx in(-1,1):
        for at,spin,z,k in(((.23,.14),-.85,.27,1),((.17,-.17),-2.2,.2,.98)):
            for size,c,y in((1.,rim,0.),(.78,color,-.03),(.26,dot,-.055)):o=wing(egg,at,spin,z*size);o[:,0]*=sx;v,f=slab(o if sx>0 else o[::-1],.05,1.,7);m.mesh((v+[0,y,0],f),felt(c))
    m.mesh(ball((0,-.06,-.02),(.032,.04,.2),24),felt(0x6a4a45));m.mesh(ball((0,-.07,.2),(.045,.045,.045),20),felt(0x6a4a45))
    for sx in(-1,1):m.mesh(tube(spline([(sx*.015,-.06,.23),(sx*.05,-.06,.33),(sx*.11,-.06,.37)],16),.009,8),felt(0x6a4a45))
    return m
def gull(px):
    m=Model();c=felt(0xffffff,sheen=.5);m.mesh(ball((0,0,-.02),(.075,.12,.065),24),c)
    for sx in(-1,1):
        p=spline([(0,0,0),(sx*.17,0,.11),(sx*.34,0,.07),(sx*.5,0,-.04)],40);v,f=tube(p,np.linspace(.052,.018,40),14);v[:,1]*=1.4;m.mesh((v,f),c);v,f=tube(p[29:],np.linspace(.029,.02,11),12);m.mesh((v+[0,-.012,0],f),felt(0x8b93a8))
    m.mesh(ball((0,-.13,.01),(.05,.05,.048),18),c);m.mesh(ball((0,-.19,0),(.017,.045,.014),12),felt(0xffb347))
    for sx in(-1,1):m.mesh(ball((sx*.024,-.172,.025),(.009,.008,.011),10),felt(0x3a2d33))
    return m
air_={
    5:('daisy',[0xfffcf0,0xffeaa0,0xffd35c],lambda q,c:blossom(q,c,.96,.46,False)),6:('petal',[0xffc3d6,0xffe1ea,0xff9fbd],blossom),7:('bubble',[0xffffff],None),8:('leaf',[0x8fcc82,0xc3e389,0xf3e3a0],greenleaf),
    9:('maple',[0xf5873d,0xffb84d,0xe0593d],autumnleaf),10:('flake',[0xffffff,0xe3efff],flake),11:('star',[0xffe08a,0xfff4cf,0xffc9a0],soft_star)}
def small(model,path,samples,size=128,**more):plate(size,size,1.16,samples,lean=0,**more);model().put((0,0,0),1.);finish(path)
def bubble(path,samples):
    plate(128,128,1.16,samples,lean=0,key=0);m=material(0xffffff,.02);t=m.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');l=t.nodes.new('ShaderNodeLayerWeight');l.inputs[0].default_value=.32
    r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;stops=[(0,(1,1,1,1)),(.55,(.8,1,1,1)),(.8,(1,.9,.97,1)),(1,(.75,.95,1,1))]
    while len(e)<4:e.new(.5)
    for i,(p,c) in enumerate(stops):e[i].position=p;e[i].color=c
    em=t.nodes.new('ShaderNodeEmission');tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.15;mr.inputs['To Min'].default_value=.1;mr.inputs['To Max'].default_value=.95
    t.links.new(l.outputs['Facing'],r.inputs[0]);t.links.new(r.outputs[0],em.inputs[0]);t.links.new(l.outputs['Facing'],mr.inputs[0]);t.links.new(mr.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(em.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0])
    Model().mesh(ball((0,0,0),(.5,.5,.5),64),m).put((0,0,0));g=material(0xffffff,.5,glow=1.5);Model().mesh(ball((-.2,-.6,.21),(.085,.01,.055),24),g).mesh(ball((-.29,-.6,.08),(.026,.01,.03),16),g).mesh(ball((.24,-.6,-.24),(.05,.01,.03),16),g).put((0,0,0));finish(path)
def cloud(path,seed,scale,samples,puff=False):
    'Cotton wool, or just a pinch of it.'
    w,h=(128,128) if puff else (round(512*scale),round(256*scale));plate(w,h,1.16 if puff else 2.,samples,lean=0,low=.5 if puff else .4,key=1.9,warm=(1,.95,.88),fill=(.93,.96,1.),strength=1.05);r=np.random.default_rng(seed);m=Model();px=w/(1.16 if puff else 2.);v=[]
    if puff:v=[ball((x,0,z),(q,q,q),40) for x,z,q in((-.13,-.05,.27),(.15,-.07,.25),(.03,.13,.26))]
    else:
        for x,y,z,q in[[(-.55,0,-.02,.17),(-.27,-.03,.1,.25),(.08,.02,.2,.31),(.4,-.03,.07,.24),(.64,0,-.03,.15),(.1,-.2,.0,.2),(-.2,-.2,-.03,.16)],[(-.6,0,-.03,.15),(-.36,0,.05,.22),(-.05,-.05,.08,.24),(.24,.02,.19,.3),(.56,0,.01,.2),(.36,-.2,-.02,.17),(-.18,-.2,-.03,.15)],[(-.5,0,.0,.2),(-.16,.02,.17,.3),(.2,-.03,.12,.25),(.47,0,.0,.18),(.0,-.22,-.02,.17)]][seed%3]:v.append(ball((x,y,z),(q*1.08,q*.85,q),40))
    s=join(*v);q=np.asarray(s[0]);q[:,2]=q[:,2] if puff else np.where(q[:,2]<-.1,-.1+(q[:,2]+.1)*.4,q[:,2]);shape=(q+unit(q-[0,0,-.4])*((noise(q,4,seed)-.5)*.07)[:,None],s[1])
    wool=fiber(1.,.75,'wool');wool.node_tree.nodes['Mix Shader'].inputs[0].default_value=.5;e=wool.node_tree.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(.86,.92,1,1);e.inputs[1].default_value=.1;a=wool.node_tree.nodes.new('ShaderNodeAddShader');t=wool.node_tree;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');src=o.inputs[0].links[0].from_socket;t.links.new(src,a.inputs[0]);t.links.new(e.outputs[0],a.inputs[1]);t.links.new(a.outputs[0],o.inputs[0]);fabric['fiber']=wool
    m.mesh(shape,material(0xffffff,1.,glow=.1));fuzz(m,shape,0xffffff,px,7,1.2,width=.8,wild=.9,much=.01,most=110000);m.put((0,0,0));finish(path)

if __name__=='__main__':
    out,*more=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--save'];scale=float(more[0]) if more else 1.;samples=int(more[1]) if len(more)>1 else 128;only=more[2:]
    jobs={}
    for n in plants:
        for k in range(3):jobs[f'plant-{n}-{k}']=lambda p,n=n,k=k:garden(n,k,p,scale,samples)
    for n,(name,colors,make) in air_.items():
        for k,c in enumerate(colors):jobs[f'air-{n}-{k}']=(lambda p,c=c,make=make:small(lambda:make(110,c),p,samples)) if make else lambda p:bubble(p,samples)
    for k,c in enumerate((0xffe08a,0xfff4cf,0xffc9a0)):jobs[f'plant-11-{k}']=lambda p,c=c:small(lambda:soft_star(200,c,.6),p,samples,round(240*scale))
    for k,c in enumerate((0xff7d8e,0xffa3b4,0xffc2a8)):jobs[f'heart-{k}']=lambda p,c=c:small(lambda:heart(110,c),p,samples)
    for k,c in enumerate(((0xffb95c,0xf0803c,0xfff3cf),(0x9cc8ff,0x5f8fe0,0xfff6e0),(0xffc3d6,0xef86aa,0xfff6ea))):jobs[f'fly-{k}']=lambda p,c=c:small(lambda:butterfly(110,*c),p,samples)
    jobs['gull']=lambda p:small(lambda:gull(110),p,samples);jobs['puff']=lambda p:cloud(p,9,1,samples,True)
    for k in range(3):jobs[f'cloud-{k}']=lambda p,k=k:cloud(p,k+2,scale,samples)
    for name,job in jobs.items():
        if not only or any(name.startswith(o) for o in only):fabric.clear();job(f'{out}/{name}.png')

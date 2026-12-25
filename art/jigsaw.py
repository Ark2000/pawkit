# The square pictures of the jigsaw puzzles, each with a few sleeping cats.
# blender -b --python jigsaw.py -- <folder> <picture such as 5a> [scale] [samples] [awake]
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scenes import *
import kitty as cats_
from kitty import kitty

def cat(coat,pose,u,v,size,turn=0.,on_=False,**more):
    'A cat on the ground, or with `on_` on top of whatever is seen there.'
    how={k:more.pop(k) for k in('lean','tip','sink','near') if k in more};m=kitty(size*view.w,coat,pose,**more)
    if on_:return rest(m,u,v,size,turn,**how)
    view.things+=[(u,v,.6*size),(u,v+.035,.6*size),(u,v+.07,.5*size)];return place(m,u,v,size,turn,**how)
def rest(model,u,v,size,turn=0.,sink=0.,near=0.,**how):
    'Put something on the thing that is seen at a picture position.'
    bpy.context.view_layer.update();o=Vector((0,0,view.eye));ok,at,*_=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),o,Vector(ray(u,v)).normalized());p=np.array(at) if ok else hit(u,v)
    k=size*depth(p)/view.f;view.things.append((u,v,.5*size));model.put(p-[0,near*k,sink*k],k,turn,**how);return p
def crest(coat,pose,u,v,size,turn=0.,sink=.05,**more):
    'A cat on the very top of the round thing that is seen at a picture position.'
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();o=Vector((0,0,view.eye));_,at,_,_,thing,_=bpy.context.scene.ray_cast(dg,o,Vector(ray(u,v)).normalized())
    q=[thing.matrix_world@Vector(c) for c in thing.bound_box];x,y=(sum(c[i] for c in q)/8 for i in(0,1));z=max(c[2] for c in q);k=size*depth((x,y,z))/view.f;y-=.1*k;top=bpy.context.scene.ray_cast(dg,Vector((x,y,z+1)),Vector((0,0,-1)))[1][2]
    kitty(size*view.w,coat,pose,**more).put((x,y-.1*k,top-sink*k),k,turn)
def glow(p,power,radius=.1,color=(1,.7,.36)):light(tuple(p),(0,0,0),power,radius,color,'POINT')
def ink(px):return max(5.,8*view.k)

skies={
 5:((0xfff1d2,16,95,.72),[0xfffaf0,0xfffaec,0xe3f4fb,0xb9e3fb],((1,.97,.93),1.),((.62,.8,-.95),3.,(1,.93,.8))),
 6:((0xffedf1,16,100,.72),[0xfffaf5,0xfff2f0,0xfde9f3,0xc4e0fb],((1,.965,.96),1.),((.6,.8,-.95),3.,(1,.93,.8))),
 7:((0xe6f8fd,30,170,.7),[0xf4fdff,0xf2fcff,0xc4ebfb,0x8fd2f7],((.98,.985,1),1.),((.6,.75,-.95),3.,(1,.93,.8))),
 8:((0xf4fcdc,8,46,.85),[0xfbffe9,0xfaffe4,0xe4f6cb,0xbfe5b4],((.97,1,.92),1.),((.55,.8,-1.05),3.1,(1,.96,.8))),
 9:((0xffeed3,16,100,.7),[0xfffaf0,0xfff6e4,0xffe9c6,0xffd3a1],((1,.965,.9),1.),((.65,.75,-.85),3.1,(1,.9,.72))),
 10:((0xeaf1fd,18,100,.7),[0xfdfbff,0xfff4ee,0xe3ecfd,0xa8c3f0],((.9,.94,1.),.95),((.62,.72,-.8),2.5,(1,.9,.8))),
 11:((0xa88fc9,26,150,.6),[0xf0b9c6,0xeeb5c6,0xb492cf,0x3a3678],((.56,.54,.92),.72),((-.55,-.35,-1.),1.7,(.8,.82,1.)))}
greens_={5:(0xb5e08a,0xcbe99c,0xa3d680,0xd9efab),6:(0xc4e3a0,0xd7ecb4,0xb0d892,0xe7f2c8),8:(0xa6d683,0xbfe494,0x92c878,0xd3eda9),9:(0xd8d487,0xe9dc98,0xc8cb7a,0xf2e6ae),11:(0x7fa8b8,0x93bcc0,0x6c94ae,0xa9cfc6)}
def world(n,hz=.3,eye=1.9,focal=1.35,hills=None,samples=100,scale=1.,path=None,wide=.3,flat=(),pondat=None,road_=0xf0dcb8,long=24):
    'Air, light and land of a place. Returns the distance to the path, or None.'
    s=stage(1400,1400,hz,focal,eye,None,samples,scale,90);a,stops,(c,k),(d,e,w)=skies[n];haze(*a);sky([(0,stops[0]),(1-hz-.02,stops[1]),(1-hz*.5,stops[2]),(1,stops[3])],c,k);sun(d,e,w,.2 if n==11 else .12)
    if n==11:sun((.5,.9,-.7),1.1,(1,.72,.86),.3)
    if n==7:return None
    view.ground=rolling(hills or [(.1,hz-.06,.8,38),(.92,hz-.05,.8,46),(.5,hz-.01,.8,62),(1.03,hz+.03,.6,18),(-.02,hz+.035,.6,14)],.05)
    if flat:terraces(*flat)
    if pondat:view.ground=basin(view.ground,*pondat)
    road=trail(path,wide) if path else None;edge=(lambda x,y:smooth(.8,1.12,road(x,y))) if road else None
    if pondat:g=view.ground;old=edge;edge=lambda x,y:smooth(.92,1.02,g.edge(x,y))*(old(x,y) if old else 1)
    rng=view.rng
    if n==10:
        terrain(lambda x,y,z:np.clip(mix(np.repeat(rgb(0xf6faff)[None],len(x),0),np.repeat(rgb(0xcbdaf4)[None],len(x),0),(noise(np.stack([x,y,z],-1)*[1,.6,0],.9,3)*.4+(.6*(1-smooth(.6,1.1,road(x,y))) if road else 0)))*(1+(rng.random((len(x),1))-.5)*.03),0,1),rough=.7)
        pt,one=strew(9000);Model().mesh(join(*[ball(a+[0,0,o*.8],(o*(.8+1.5*rng.random()),)*3,6) for a,o in zip(pt[:3600],one)]),felt(0xffffff,.3)).put((0,0,0));Model().mesh(join(*[ball(a+[0,0,o],(o*.8,)*3,6) for a,o in zip(pt[3600:5200],one[3600:])]),material_glow(0xffffff,1.6)).put((0,0,0));view.edge=edge;return road
    greens=shades(*greens_[n])
    def tint(x,y,z):
        g=meadow(np.stack([x,y,z],-1),greens)*.62;return mix(g,vary(road_,len(x),rng,.06),1-smooth(.75,1.1,road(x,y))) if road else g
    terrain(tint);lawn(True,scale,greens,edge,long,.8,5 if n==8 else 3);view.edge=edge
    if pondat:pond(view.ground)
    return road
def trees(make,list_):
    for i,(u,v,z) in enumerate(list_):place(make(z*view.w,i),u,v,z,turn=i*1.3)
def around(make,count,z,seed,low=None,patch=.45,**more):many(make,count,spread(low or view.hz+.07,view.edge,patch,seed),z,seed+20,**more)
def tufts(color,count=70,z=.06,seed=6):around(lambda px:tuft(px,color,34,.9),count,z,seed,patch=.2,spread=.3)
leafy=lambda px,i:roundtree(px,*[(0x8fcf82,(0x8fcf82,0xa8dc92,0x77bf74,0xbfe6a0)),(0xa3d67c,(0xa3d67c,0xbce394,0x8ac96c,0xd2eda8)),(0xffc9b0,(0xffc9b0,0xffd9c0,0xffb9a4,0xffe6d0))][(0,1,0,2)[i%4]],ink(px),fruit=0xf0604f if i%3==0 else None)
pinky=lambda px,i:cherry(px,ink(px))
reds=[(0xf08a3c,0xffb04a,0xe2623c,0xffc766),(0xe25a3c,0xf07a48,0xcf4a36,0xff9a5c),(0xffc24a,0xffd673,0xf0a93a,0xffe39a)]
autumn_=lambda px,i:maple(px,reds[i%3],ink(px))
snowy=lambda px,i:pine(px,0x6fa598,(0x6fa598,0x86b8a8,0x5e9488),.75,5 if px>90 else 4)
def blooms(kind,k=1.):
    if kind==5:
        for i,(m,c) in enumerate([(lambda px:daisy(px,tall=.42,size=.3,leaves=2),90),(lambda px:poppy(px,tall=.5,size=.26),34),(lambda px:daisy(px,0xffc4d6,0xffd257,9,.44,.6,.25,2),50),(lambda px:daisy(px,0xc2d9ff,0xffe07a,8,.36,.6,.2,2),45)]):around(m,int(c*k),.075,11+i,turn=False,spread=.15)
        tufts(0xb9e08c)
    if kind==6:around(lambda px:daisy(px,0xffa9c8,0xffe9a0,9,.34,.6,.24,2),int(70*k),.07,21,turn=False,spread=.15);around(lambda px:clover(px,0x9ccf88),int(50*k),.08,22,spread=.2);tufts(0xcde8a4)
    if kind==8:
        for i,(c,d) in enumerate([(0xee6a50,0xfff8ea),(0xf3a03c,0xfff3d6),(0x8fa8e6,0xf4f7ff),(0xb58fdc,0xfaf0ff)]):around(lambda px,c=c,d=d:mushroom(px,c,d,tall=.5,wide=.3),int(26*k),.08,3+i,spread=.3,lean=.16)
        around(lambda px:clover(px,0x9fd68a),int(60*k),.085,9,spread=.2);around(lambda px:fern(px,0x9ad383),int(26*k),.17,12,spread=.3);around(lambda px:daisy(px,0xffffff,0xffe07a,8,.34,.6,.2,2),int(40*k),.065,14,turn=False,spread=.2);tufts(0xc9eba0,40)
    if kind==9:
        litter(int(2400*k),mapleleaf,(0xf08a3c,0xffb04a,0xe2623c,0xffc766,0xd8563a),13*view.k)
        around(lambda px:daisy(px,0xffd27a,0xb8653a,12,.42,.6,.26,2,0x9fae62),int(44*k),.075,3,turn=False,spread=.15);around(lambda px:daisy(px,0xf59a6a,0x8a4a34,11,.42,.6,.24,2,0x9fae62),int(36*k),.075,7,turn=False,spread=.15);around(lambda px:mushroom(px,0xd98a55,0xfff3dc,tall=.45,wide=.26),int(24*k),.07,9,spread=.25);tufts(0xe9dc93)
    if kind==10:
        around(lambda px:pine(px,0x6fa598,(0x6fa598,0x86b8a8),.7,3),int(9*k),.12,3,patch=.5,spread=.3);around(lambda px:Model().mesh(ball((0,0,0),(.5,.4,.16),24),felt(0xfafdff,.9,sheen=.2)),int(36*k),.08,5,patch=.3,spread=.4,lean=0);around(lambda px:twig(px),int(16*k),.11,12,spread=.25)
    if kind==11:
        for i,c in enumerate((0xb9ccff,0xffc3e4,0xfff0b8)):around(lambda px,c=c:glowflower(px,c,1.1),int(26*k),.09,3+i,turn=False,spread=.2)
        around(lambda px:clover(px,0x86b3b0),int(40*k),.085,9,spread=.2);tufts(0x9cc4c4);around(lambda px:mushroom(px,0xb79bea,0xfaf0ff,tall=.45,wide=.26),int(16*k),.07,13,spread=.25)
def bouquet(list_):
    for i,(u,v,z,kind,c) in enumerate(list_):place((daisy if kind=='d' else tulip if kind=='t' else poppy)(z*view.w,c),u,v,z,lean=((i*37%7)/7-.5)*.25)

# Daisy Meadow
def picnic(o):
    world(5,.27,2.,**o);W=view.w
    place(cottage(.17*W),.2,.36,.2,turn=.4);place(windmill(.13*W,blades=True),.82,.33,.16,turn=-.2)
    trees(leafy,[(.03,.39,.24),(.36,.32,.09),(.45,.3,.07),(.98,.36,.22),(.63,.3,.08),(.7,.31,.06),(.55,.295,.05)])
    for u,v,t in[(.5,.36,0),(.6,.385,.6),(.42,.4,2.6)]:place(sheep(.06*W),u,v,.065,turn=t)
    cloth=drape(blanket(.62*W),.52,.7,.62,.12);on(cloth,basket(.26*W),.24,.22,.4,.1)
    cat('orange','lie',.42,.7,.32,.1);cat('gray','curl',.72,.8,.27,-.2)
    place(yarn(.12*W),.2,.83,.13,turn=.4);place(yarn(.1*W,0x7fc4c9),.32,.87,.1,turn=1.4)
    bouquet([(.06,.93,.2,'d',0xfffcf0),(.14,.97,.17,'t',0xff9d86),(.93,.95,.2,'d',0xffc4d6),(.86,.98,.16,'t',0xffc56b),(.98,.86,.16,'p',0xf2604c)]);place(ladybug(.05*W),.52,.93,.05,turn=.5);blooms(5)
def garden(o):
    world(5,.24,1.9,flat=[(.45,.5,.44,.9)],path=[(.62,1.1),(.6,.85),(.55,.7),(.5,.56)],wide=.25,**o);W=view.w
    p=place(cottage(.46*W),.4,.48,.46,turn=.25);trees(leafy,[(.95,.42,.34),(.02,.4,.26),(.78,.32,.12),(.68,.3,.09)]);pebbles(o.get('_r') or trail([(.62,1.1),(.6,.85),(.55,.7),(.5,.56)],.25),160,.13)
    fence([(-.02,.66),(.14,.69),(.34,.7)],.15);fence([(.72,.69),(.88,.67),(1.03,.63)],.15)
    place(mailbox(.16*W),.72,.76,.17,turn=-.2);place(hive(.14*W),.9,.57,.14);place(can(.14*W),.16,.62,.12,turn=.2)
    cat('calico','sit',.36,.82,.25,.15);cat('cream','loaf',.68,.88,.25,-.2);cat('tuxedo','curl',.72,.58,.17,-.1)
    bouquet([(.06,.8,.2,'t',0xff9d86),(.13,.82,.18,'t',0xffc56b),(.2,.8,.18,'t',0xffb3c4),(.05,.97,.22,'d',0xfffcf0),(.16,.98,.18,'d',0xc2d9ff),(.94,.8,.2,'t',0xffb3c4),(.88,.78,.17,'t',0xff9d86),(.95,.98,.21,'d',0xfffcf0)]);blooms(5,.8)
def yarns(o):
    world(5,.24,2.1,**o);W=view.w;trees(leafy,[(.08,.34,.22),(.24,.3,.1),(.9,.32,.2),(.76,.29,.09),(.5,.27,.05),(.6,.275,.06)]);place(windmill(.16*W),.4,.32,.17)
    field(lambda px:lavender(px),.05,(-.02,.4),(1.02,.4),(-.02,.47),4,26)
    for u,v,z,c,t in[(.2,.62,.34,0xff9a8a,.3),(.78,.6,.3,0x7fc4c9,1.2),(.86,.84,.2,0xffd36b,2.),(.12,.86,.17,0xb79bea,.8),(.62,.9,.13,0xff9a8a,2.5)]:place(yarn(z*W,c),u,v,z,turn=t)
    cat('brown','lie',.52,.68,.34,-.05);cat('white','curl',.4,.88,.27,.15);cat('orange','loaf',.21,.47,.2,.1,on_=True)
    bouquet([(.95,.99,.2,'d',0xfffcf0),(.03,.99,.2,'d',0xffc4d6),(.72,.98,.15,'p',0xf2604c)]);blooms(5)
# Cherry Lane
def teahouse(o):
    world(6,.25,1.8,flat=[(.5,.66,.5,.8)],**o);W=view.w;hang(mountain(.5*W),.34,.255,70,.5);place(pagoda(.2*W),.68,.35,.22,turn=-.3)
    trees(pinky,[(.0,.5,.4),(.96,.48,.42),(.2,.32,.13),(.3,.3,.09),(.46,.3,.08),(.86,.33,.14),(.56,.29,.06)])
    place(wagasa(.4*W),.77,.7,.42);place(teabench(.6*W),.42,.72,.62,turn=.06);cat('siamese','curl',.36,.575,.27,.05,on_=True);cat('orange','loaf',.84,.88,.26,-.25);cat('lilac','loaf',.6,.57,.2,-.1,on_=True)
    place(stonelantern(.28*W),.09,.76,.27,turn=.2);place(luckycat(.16*W),.2,.86,.16,turn=.2);litter(5200,petal_,(0xffd3e0,0xffbfd3,0xfff0f4,0xffa9c4),10*view.k);blooms(6)
def shrine(o):
    path=[(.5,1.1),(.52,.8),(.47,.6),(.5,.46),(.5,.36)];road=world(6,.24,2.,path=path,wide=.42,road_=0xe9d9cf,flat=[(.5,.36,.24,.7)],**o);W=view.w;flagstones(road,(0xe4dcd6,0xd6cdc8,0xf0e9e2,0xdbcfd0))
    place(pagoda(.26*W),.5,.35,.26);place(torii(.52*W),.5,.6,.56);trees(pinky,[(.03,.5,.4),(.98,.52,.44),(.2,.36,.18),(.82,.36,.17),(.33,.31,.1),(.68,.31,.1)])
    for u,v,z in[(.22,.73,.24),(.8,.73,.24),(.36,.46,.1),(.64,.46,.1)]:place(stonelantern(z*W),u,v,z)
    cat('gray','sit',.24,.92,.28,.25);cat('cream','sit',.78,.92,.28,-.25);cat('calico','curl',.5,.73,.22);litter(5200,petal_,(0xffd3e0,0xffbfd3,0xfff0f4,0xffa9c4),10*view.k);blooms(6)
def koi(o):
    world(6,.22,2.2,pondat=(.52,.7,.42,.17),**o);W=view.w;L=view.ground;rng=np.random.default_rng(3);leafs=[Model().mesh(ball((0,0,0),(.5,.42,.05),24),felt(c)) for c in(0x86c08a,0x9ccf88)]
    for k in range(44):a=k*2*np.pi/44+rng.random()*.1;e=1.05/(1+.08*np.sin(a*3+1)+.05*np.sin(a*5));q=np.array([L.center[0]+math.cos(a)*L.size[0]*e,L.center[1]+math.sin(a)*L.size[1]*e]);stone(.06*W,0xd2cac4,k%5).put((*q,view.ground(q[:1],q[1:])[0]-.01),L.unit*(.05+.03*rng.random()),rng.random()*6)
    for k in range(13):a=rng.random()*6.28;d=.45+.4*rng.random();leafs[k%2].put((L.center[0]+math.cos(a)*L.size[0]*d,L.center[1]+math.sin(a)*L.size[1]*d,L.level),L.unit*(.07+.03*rng.random()),rng.random()*6)
    for k in range(7):
        a=k*.93+2.9;d=.62;p=(L.center[0]+math.cos(a)*L.size[0]*d,L.center[1]+math.sin(a)*L.size[1]*d,L.level-.004*L.unit);f=Model();f.mesh(ball((0,0,0),(.5,.15,.05),24),felt([0xff8a4a,0xfff4ea][k%2],.4,coat=.4));f.mesh(ball((.55,0,0),(.2,.13,.02),14),felt(0xffc9a4));f.mesh(ball((-.1,0,.03),(.2,.1,.035),14),felt([0xfff4ea,0xff8a4a][k%2],.4));f.put(p,L.unit*.1,a+1.2)
    place(bridge(.6*W),.52,.66,.72,turn=.08,sink=.03);trees(pinky,[(.0,.44,.38),(.98,.43,.36),(.22,.31,.13),(.78,.3,.12),(.36,.28,.08),(.64,.28,.08)]);place(pagoda(.17*W),.5,.31,.18)
    cat('tuxedo','loaf',.52,.55,.25,on_=True,sink=-.36);cat('brown','lie',.28,.93,.29,.1);cat('white','curl',.83,.92,.26,-.15);place(stonelantern(.24*W),.93,.72,.23);place(stonelantern(.15*W),.1,.55,.15);litter(3800,petal_,(0xffd3e0,0xffbfd3,0xfff0f4,0xffa9c4),10*view.k,view.edge);blooms(6)
# Blue Lagoon
def beach(shore_v,o,eye=2.,hz=.27):
    s=world(7,hz,eye,**o);W=view.w;rng=view.rng;d=ray(.5,shore_v);shore=d[1]*view.eye/-d[2]
    line=lambda x:shore*(1+.05*np.sin(np.asarray(x,float)*1.3+.6)+.02*np.sin(np.asarray(x,float)*3.1))
    def ground(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));t=line(x)-y;p=np.stack([x.ravel(),y.ravel(),0*x.ravel()],-1);return np.where(t>0,.13*t/(1+.12*t),.22*t)+(noise(p,2.2,3).reshape(x.shape)-.5)*.05*np.clip(t*2,0,1)
    view.ground=ground;view.far=30;view.edge=lambda x,y:(line(x)-y>.15)*1.
    if shore_v<1:terrain(lambda x,y,z:np.clip(mix(np.repeat(rgb(0xfbe3b8)[None],len(x),0),np.repeat(rgb(0xe9c48d)[None],len(x),0),(1-smooth(.0,.35,line(x)-y))*.8)*(1+(rng.random((len(x),1))-.5)*.08),0,1),near=shore*.12);land=view.land
    view.far=160;y=np.geomspace(shore*.5,170,760);u=np.linspace(-.15,1.15,520);X=np.outer(y*1.12,(u-.5)/view.f);Y=np.repeat(y[:,None],520,1);q=np.stack([X.ravel(),Y.ravel(),0*X.ravel()],-1);out=Y.ravel()-line(X.ravel());far=out/shore
    wave=(np.sin(out*3.1+noise(q,.6,2)*5)*.5+.5)**2;Z=.02*wave*np.clip(far*3,0,1)+.012*(noise(q,1.6,6)-.5);c=np.repeat(rgb(0xd6f5ea)[None],len(q),0)
    for col,a,b in[(0x86dfdc,0,.45),(0x52c0dc,.4,2.6),(0x3fa9d6,3,14)]:c=mix(c,np.repeat(rgb(col)[None],len(q),0),smooth(a,b,far))
    c=c*(1+.12*(wave-.5)*np.clip(1.6-far*.15,.2,1))[:,None];n1,n2=noise(q,2.6,9),noise(q*[1,2.2,1],1.1,5);foam=np.zeros(len(q))
    for at,w,k in[(.03,.05,1.),(.2,.028,.8),(.46,.022,.6),(.85,.02,.45),(1.4,.02,.3)]:foam=np.maximum(foam,k*(1-smooth(.5,1.1,np.abs(far-at-(n2-.5)*.09)/w+(n1-.5)*1.1))*(1 if at<.1 else smooth(.38,.55,noise(q,.8,int(at*50)))))
    c=mix(c,np.repeat(rgb(0xffffff)[None],len(q),0),foam);c=mix(c,np.repeat(rgb(0xffffff)[None],len(q),0),(noise(q*[1,2.6,1],3.2,12)>.80)*np.clip(far*.5,0,1)*.45)
    mesh(np.c_[q[:,:2],Z+foam*.012],[x[::-1] for x in grid(760,520,False)],water(.12,1.4,.2),np.clip(c,0,1));view.far=30
    if shore_v<1:
        view.land=land;pt,one=strew(9000,view.edge,(0,shore_v,1,1));b=[ball(a,(k*(1.2+2.2*rng.random()),)*2+(k*1.2,),6) for a,k in zip(pt[:2000],one)]
        for i,col in enumerate([0xfff6e6,0xf2c9a0,0xe9b98c,0xffd9c8]):Model().mesh(join(*b[i::4]),felt(col,.6)).put((0,0,0))
def sea(u,v,size,lift=0.):p=ray(u,v);p=p*view.eye/-p[2]+[0,0,view.eye];return np.array([p[0],p[1],lift]),size*depth(p)/view.f
def islet(u,v,z,n=3,seed=1,palms=True):
    r=np.random.default_rng(seed);p,k=sea(u,v,z);px=z*view.w;m=Model();a,f=ball((0,0,-.02),(.5,.3,.15),48);a=a+[0,0,-.035];a=a+unit(a)*((noise(a,6,seed)-.5)*.05)[:,None];a[:,2]=np.maximum(a[:,2],-.02);m.mesh((a*[1.12,1.12,.5],f),felt(0xf6dfb2));plush(m,(a,f),0xa9d78c,px,5,.3);m.put(tuple(p),k)
    for i in range(n if palms else 0):a=(i+.5)/n-.5;(palm(.45*px,.25+.2*r.random()) if i%3!=2 else bush(.45*px,size=7*view.k)).put((p[0]+a*.6*k,p[1]-.02*k,.09*k),k*(.42 if i%3!=2 else .3),r.random()*6)
    return p,k
def beacon(u,v,z):
    p,k=sea(u,v,z);rng=view.rng
    for i in range(30):a=i*2.4;rr=.05+.34*math.sqrt(i/30);stone(.3*z*view.w,0xb9b2ab,i%6,0x9fc98a if i%3==0 else None).put((p[0]+math.cos(a)*rr*k,p[1]+math.sin(a)*rr*k*.6,.02*k+.1*k*(1-rr*2.4)),k*(.28+.16*rng.random()),a)
    lighthouse(z*view.w).put((p[0],p[1],.1*k),k)
def shells(list_):
    for i,(u,v,z) in enumerate(list_):place(starfish(z*view.w,[0xff9a76,0xffc56b,0xff8fa0][i%3]) if i%2 else scallop(z*view.w,[0xffb9a4,0xffd9a8,0xc9b6f0][i%3]),u,v,z*1.1,turn=(i*7%5-2)*.2)
def sunbath(o):
    beach(.5,o);W=view.w;islet(.2,.325,.3,5,2);beacon(.8,.36,.24);islet(.5,.31,.12,2,3);p,k=sea(.93,.42,.13);sailboat(.13*W).put((*p[:2],-.01),k,.4)
    place(palm(.6*W,.3),.02,.72,.5);place(beachumbrella(.62*W),.3,.76,.56);drape(blanket(.46*W,0x7fd0dc,0xfffaf0),.42,.78,.46,.12,.0);cat('orange','lie',.42,.78,.32,.05);cat('gray','curl',.8,.68,.24,-.2);place(beachball(.2*W),.77,.85,.2,turn=.5);place(crab(.13*W),.56,.93,.13,turn=.2)
    shells([(.1,.93,.1),(.24,.95,.1),(.4,.96,.09),(.9,.95,.11),(.7,.96,.08),(.95,.78,.07),(.62,.62,.06)]);place(bucket(.15*W),.94,.64,.14);many(lambda px:tuft(px,0xb9d58a,34,1.),26,lambda r:corners(r,.6,.99,.1),.1,6,spread=.3)
def castle(o):
    beach(.44,o);W=view.w;islet(.84,.315,.26,4,5);p,k=sea(.3,.36,.15);sailboat(.15*W,0x4f8fc0).put((*p[:2],-.01),k,.4);p,k=sea(.62,.33,.08);sailboat(.08*W).put((*p[:2],-.01),k,-.3)
    place(sandcastle(.6*W),.46,.68,.6,turn=.2);cat('cream','loaf',.2,.86,.29,.2);cat('tuxedo','curl',.72,.86,.29,-.1);place(bucket(.28*W),.86,.68,.3,turn=.2);crest('calico','loaf',.86,.655,.19,sink=.2,tail=False);place(crab(.14*W),.46,.92,.14,turn=-.2);place(palm(.5*W,-.1),1.0,.58,.36,turn=.4)
    place(beachball(.16*W),.1,.62,.17,turn=1.);shells([(.06,.95,.12),(.36,.97,.09),(.56,.97,.09),(.93,.95,.12),(.3,.6,.07),(.7,.6,.07),(.03,.76,.08)]);many(lambda px:tuft(px,0xb9d58a,34,1.),20,lambda r:corners(r,.52,.7,.1),.09,6,spread=.3)
def voyage(o):
    beach(1.35,o,2.2,.3);W=view.w;islet(.13,.36,.3,5,2);islet(.56,.335,.13,2,3);beacon(.86,.44,.32);p,k=sea(.46,.8,.62);sailboat(.62*W).put((*p[:2],-.03*k),k,.25)
    cat('orange','loaf',.6,.745,.22,on_=True,sink=.0,near=.32,tail=False);p,k=sea(.14,.6,.13);sailboat(.13*W,0x4f8fc0).put((*p[:2],-.01),k,.6);p,k=sea(.84,.86,.3);beachball(.3*W).put((*p[:2],-.08*k),k,.6);crest('white','curl',.84,.8,.23,sink=.09);p,k=sea(.18,.93,.56);bucket(.56*W).put((*p[:2],-.05*k),k,.2);crest('calico','loaf',.18,.88,.22,sink=.2,tail=False)
    for u,v,z,c in[(.34,.93,.13,0xfff6e0),(.45,.97,.1,0xffe08a),(.62,.94,.11,0xfff6e0),(.07,.66,.07,0xffe08a),(.71,.56,.05,0xfff6e0),(.96,.96,.1,0xffe08a)]:p,k=sea(u,v,z);duck(z*W,c).put((*p[:2],-.05*k),k,.4)
# Mushroom Grove
def forest(list_):
    for u,v,z,k in list_:place(bigtree(z*view.w,seed=k,tall=2.6 if z>.2 else 6.),u,v,z,turn=k)
    tops=[foliage(.22*view.w,size=ink(0)*1.1,seed=k) for k in range(4)]
    for k in range(24):row=k%2;hang(tops[k%4],(k+.5)/24*1.1-.05,(.0 if row else .06)+.02*math.sin(k*2.3),(15 if row else 26)+3*math.sin(k*4),.24 if row else .19)
trunks=[(.42,.36,.07,3),(.56,.35,.06,4),(.67,.37,.08,5),(.8,.38,.1,6),(.3,.37,.08,7),(.2,.39,.1,8),(.49,.34,.045,9)]
def mushroomhome(o):
    path=[(.72,1.1),(.62,.85),(.5,.7),(.46,.58)];road=world(8,.28,1.9,path=path,wide=.22,road_=0xcdbf98,flat=[(.42,.56,.5,.7)],long=15,**o);W=view.w;flagstones(road,(0xd6d0c0,0xc6c2b2,0xe2dccb),.92,1.35,0);forest(trunks+[(.0,.6,.3,1),(1.,.56,.3,2)])
    place(mushroomhouse(.33*W),.4,.56,.33,turn=.12);place(mushroomhouse(.2*W,0xf3a03c),.82,.48,.2,turn=-.2);garland([(-.03,.12),(.25,.2),(.55,.16),(.82,.21),(1.03,.13)],6,26,size=.009)
    crest('calico','curl',.4,.27,.21,sink=.06);cat('gray','lie',.3,.84,.3,.12);cat('cream','loaf',.8,.76,.24,-.2);place(lantern(.18*W),.6,.7,.15,turn=.3);place(mushroom(.24*W,0xf3a03c),.92,.94,.24);place(mushroom(.16*W),.1,.76,.18);place(snail(.1*W),.55,.95,.1,turn=-.15);blooms(8)
def loglife(o):
    world(8,.27,1.9,long=15,**o);W=view.w;forest(trunks+[(.95,.55,.32,2),(.06,.47,.2,1)]);place(mushroomhouse(.18*W,0xb58fdc),.36,.42,.17,turn=.2);place(mushroomhouse(.13*W,0x8fa8e6),.58,.4,.12)
    place(log(.82*W),.47,.72,.86,turn=.05);cat('brown','lie',.4,.6,.3,.05,on_=True,sink=.03);cat('orange','curl',.7,.61,.24,-.1,on_=True,sink=.03);cat('siamese','loaf',.8,.9,.26,-.2)
    place(hedgehog(.22*W),.2,.88,.22,turn=.1);place(squirrel(.17*W),.42,.87,.17,turn=.3);place(lantern(.2*W),.57,.92,.17,turn=.3)
    for u,v,z in[(.33,.95,.08),(.49,.95,.06),(.65,.96,.08)]:place(acorn(z*W),u,v,z*1.2,turn=u*20)
    garland([(-.03,.1),(.25,.19),(.55,.14),(.82,.2),(1.03,.12)],7,26,size=.009);place(mushroom(.2*W),.07,.72,.2,lean=-.1);place(mushroom(.15*W,0xb58fdc,0xfaf0ff),.05,.95,.17);blooms(8)
def giants(o):
    world(8,.27,2.,long=15,**o);W=view.w;forest(trunks+[(.04,.5,.22,1),(.97,.5,.22,2)]);place(mushroom(.6*W,tall=.62),.42,.72,.54,lean=.03);place(mushroom(.5*W,0xf3a03c,0xfff3d6,tall=.7),.82,.72,.44,lean=-.06);place(mushroom(.3*W,0x8fa8e6,0xf4f7ff),.09,.82,.3,lean=.06)
    crest('orange','curl',.42,.35,.27,sink=.07);crest('siamese','loaf',.82,.45,.2,sink=.07);cat('tuxedo','sit',.24,.9,.2,.2);cat('white','lie',.62,.88,.3,-.05);place(snail(.12*W),.9,.93,.13,turn=-.15);place(hedgehog(.14*W),.42,.96,.13);place(lantern(.18*W),.95,.8,.14,turn=.3);garland([(-.03,.08),(.25,.14),(.6,.09),(1.03,.13)],9,24,size=.008);blooms(8)
# Maple Valley
def leaves(o):
    world(9,.25,1.9,**o);W=view.w;place(cabin(.24*W),.76,.38,.24,turn=-.3);trees(autumn_,[(.03,.5,.42),(.97,.44,.3),(.24,.33,.15),(.36,.31,.1),(.46,.29,.07),(.57,.3,.09),(.88,.33,.14)])
    place(leafpile(.8*W),.47,.72,.74);cat('gray','loaf',.38,.59,.28,.1,on_=True,sink=.14,tail=False);cat('cream','curl',.62,.62,.25,-.1,on_=True,sink=.05);cat('brown','lie',.7,.9,.3,-.1);place(squirrel(.22*W),.16,.85,.22,turn=.2);place(pumpkin(.2*W),.93,.73,.2);place(basket(.24*W,0xd9764a),.33,.95,.2)
    for u,v,z in[(.06,.95,.08),(.24,.96,.07),(.48,.9,.07)]:place(acorn(z*W),u,v,z*1.2,turn=u*20)
    blooms(9)
def campfire_(o):
    skies[9]=((0xf3b98f,14,90,.7),[0xffe3b8,0xffdcae,0xf6a988,0x8a7ab8],((1,.86,.84),.75),((.75,.7,-.5),2.2,(1,.76,.5)));world(9,.27,1.8,flat=[(.5,.68,.4,.8)],**o);W=view.w;place(cabin(.34*W,shine=2.6),.22,.44,.34,turn=.35)
    trees(autumn_,[(.98,.5,.42),(.0,.42,.26),(.5,.32,.11),(.6,.31,.09),(.72,.33,.13),(.82,.35,.15),(.42,.31,.08)]);p=place(campfire(.36*W,1.5),.5,.7,.36);glow(p+np.array([0,-.35,.35]),26,.25,(1,.6,.28));place(log(.34*W),.82,.66,.34,turn=-.3)
    cat('orange','curl',.2,.76,.28,.2);cat('tuxedo','lie',.77,.93,.3,-.1);cat('calico','loaf',.82,.555,.2,-.3,on_=True,sink=.03);place(woodpile(.18*W),.05,.6,.17,turn=.3);place(syrup(.15*W),.36,.92,.15);place(pumpkin(.17*W),.09,.93,.18);place(lantern(.14*W),.95,.8,.14)
    garland([(-.03,.16),(.25,.21),(.55,.17),(.82,.2),(1.03,.14)],7,26,size=.009);blooms(9,.8)
def pumpkins(o):
    world(9,.24,2.1,**o);W=view.w;trees(autumn_,[(.06,.4,.3),(.93,.38,.28),(.22,.31,.12),(.34,.29,.09),(.48,.28,.07),(.62,.29,.08),(.76,.31,.12)]);place(hay(.17*W),.35,.4,.15,turn=.4);place(hay(.15*W),.68,.38,.13,turn=-.3);field(lambda px:pumpkin(px),.06,(.05,.46),(.95,.46),(.05,.52),2,13)
    for u,v,z,c,t in[(.27,.68,.42,0xf5923c,0),(.8,.64,.34,0xffb04a,1),(.09,.84,.22,0xf6e2bb,2),(.62,.95,.18,0xf5923c,1.4),(.93,.9,.2,0xe9773a,.4)]:place(pumpkin(z*W,c),u,v,z,turn=t)
    crest('siamese','loaf',.27,.6,.27,.1,sink=.04);cat('orange','lie',.62,.8,.3,-.05);cat('gray','curl',.3,.92,.27,.1);crest('white','loaf',.8,.58,.22,-.15,sink=.04);place(squirrel(.13*W),.82,.86,.13);blooms(9,.8)
# Snow Cottage
def tree_(o):
    world(10,.25,1.9,**o);W=view.w;place(cabin(.26*W,0xa8714b,snow=1),.14,.4,.27,turn=.4);trees(snowy,[(.98,.44,.26),(.86,.36,.15),(.33,.32,.1),(.42,.3,.07),(.0,.36,.16),(.74,.32,.1)])
    p=place(xmastree(.5*W),.54,.64,.5);glow(p+np.array([-.3,-1.1,.6]),10,.3)
    for u,v,z,c,r,t in[(.34,.74,.2,0xe8584f,0xfff3e2,.3),(.75,.7,.2,0x6aa58e,0xffd36b,-.3),(.9,.72,.15,0x7fb8e8,0xfff3e2,.2),(.24,.65,.13,0xffd36b,0xe8584f,-.2),(.94,.95,.17,0xe8584f,0xffd36b,.5)]:place(gift(z*W,c,r),u,v,z,turn=t)
    cat('orange','curl',.52,.84,.3);cat('gray','loaf',.2,.88,.28,.2);cat('white','loaf',.8,.85,.24,-.2)
    for u,v,t in[(.05,.8,-.12),(.09,.82,.16)]:place(candycane(.2*W),u,v,.18,lean=t)
    place(robin(.1*W),.345,.63,.09,turn=.2,sink=-1.3);blooms(10)
def sleigh(o):
    road=world(10,.25,1.9,path=[(1.12,.96),(.7,.9),(.4,.72),(.42,.55),(.55,.46)],wide=.3,flat=[(.6,.42,.36,.8)],**o);W=view.w;pawprints(road,.26,.7,0xc3d3ee);place(cabin(.36*W,0xa8714b,snow=1),.62,.42,.36,turn=.1);trees(snowy,[(.05,.46,.3),(.98,.46,.28),(.24,.35,.14),(.34,.33,.1),(.88,.35,.14),(.15,.36,.12)]);place(lamppost(.2*W),.22,.6,.2)
    place(sled(.62*W),.44,.8,.6,turn=.1,sink=-.05);cat('calico','curl',.36,.7,.25,.1,on_=True,sink=.03);cat('tuxedo','sit',.86,.86,.25,-.2);cat('cream','loaf',.14,.92,.26,.2);place(pine(.2*W,0x6fa598,(0x6fa598,0x86b8a8,0x5e9488),.75,5),.95,.68,.2);place(lantern(.15*W,0x4f5a7a),.7,.94,.15);garland([(.405,.12),(.53,.2),(.65,.13),(.78,.2),(.88,.13)],4.6,22,(0xffc861,0xff8f80,0x8fd0b0,0x8fb8ee),size=.011);blooms(10)
def snowcat(o):
    world(10,.24,1.8,**o);W=view.w;place(cabin(.22*W,0xa8714b,snow=1),.82,.37,.22,turn=-.35);trees(snowy,[(.02,.48,.36),(.98,.44,.24),(.2,.35,.15),(.3,.32,.1),(.66,.32,.1),(.56,.3,.07),(.42,.31,.08)]);place(snowman(.6*W),.46,.72,.6);place(snowman(.2*W,0x6aa58e,0xe8584f),.14,.66,.2,turn=.2)
    cat('brown','lie',.72,.84,.31,-.12);cat('siamese','loaf',.2,.88,.28,.2);cat('lilac','curl',.86,.6,.2,-.2)
    place(gift(.16*W,0x6aa58e,0xffd36b),.42,.94,.15,turn=.3);place(robin(.13*W),.42,.94,.1,turn=.2,sink=-.98);place(lamppost(.18*W),.68,.52,.17);place(sled(.2*W),.31,.6,.16,turn=.2);blooms(10)
# Moonlit Bay
def bay(o,shore_v,hz=.3,eye=2.,moon=(.74,.13,.2),path=None):
    hills=[(1.06,hz-.02,.5,34,.4),(-.08,hz-.05,.6,42,.4)];s=stage(1400,1400,hz,1.35,eye,None,o.get('samples',100),o.get('scale',1.),90);a,stops,(c,k),(d,e,w)=skies[11];haze(*a);sky([(0,stops[0]),(1-hz-.02,stops[1]),(1-hz*.55,stops[2]),(1,stops[3])],c,k);sun(d,e,w,.2);sun((.5,.9,-.7),1.1,(1,.72,.86),.3)
    W=view.w;B=rolling(hills,.05);d=ray(.5,shore_v);shore=d[1]*view.eye/-d[2]
    def ground(x,y):x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));near=1-smooth(.85,1.12,y/shore*(1+.05*np.sin(x*1.3)));return B(x,y)+.28*near-.22*(1-near)
    view.ground=ground;view.edge=lambda x,y:(ground(x,y)>.05)*1.;greens=shades(*greens_[11]);rng=view.rng
    terrain(lambda x,y,z:mix(meadow(np.stack([x,y,z],-1),greens)*.62,np.repeat(rgb(0xc9b6b0)[None],len(x),0),1-smooth(-.02,.06,z)));lawn(True,o.get('scale',1.),greens,view.edge,24,.8)
    y=np.geomspace(shore*.6,170,260);u=np.linspace(-.15,1.15,120);X=np.outer(y*1.12,(u-.5)/view.f);q=np.stack([X.ravel(),np.repeat(y,120),0*X.ravel()],-1);mesh(q,[x[::-1] for x in grid(260,120,False)],water(.14,.9,.5),mix(np.repeat(rgb(0x6a74c0)[None],len(q),0),np.repeat(rgb(0x8f86cf)[None],len(q),0),smooth(8,90,q[:,1])))
    night(hz);hang(crescent(moon[2]*W),*moon[:2],90,moon[2],lean=-.42)
def night(low,count=9):
    rng=view.rng;stars(240,low*.92)
    for k in range(count):hang(Model().mesh(slab(star4*[.5,.5],.05),material_glow(0xfff3c9,1.7)),rng.random(),low*(.08+.7*rng.random()),100,.02+.025*rng.random())
def lamp(model,u,v,z,h=.2,e=4.,on_=False,**more):p=(rest if on_ else place)(model,u,v,z,**more);k=z*depth(p)/view.f;glow(p+np.array([0,-.32*k,h*k]),e*k*k,.12*k);return p
def jetty(o):
    bay(o,.62,.3,2.1);W=view.w;p,k=sea(.55,.72,.62);pier(.62*W,2.4).put((p[0],p[1]-.1*k,.1*k),k,-.12)
    p,q=sea(.2,.46,.3);sailboat(.3*W,0xb79bea,0xfff3e2).put((*p[:2],-.01),q,.4);glow(p+np.array([-.1*q,-.25*q,.22*q]),2*q*q,.05);p,q=sea(.9,.36,.2);islet(.9,.37,.26,0,3,False);lighthouse(.2*W,0xf3e9ff,0x8f86d8,0xffd98a,5.).put((p[0],p[1],.05),q)
    cat('gray','curl',.56,.55,.24,-.05,on_=True);cat('cream','loaf',.18,.86,.29,.2);cat('tuxedo','curl',.82,.88,.28,-.15);lamp(lantern(.18*W,0x5b5490),.36,.93,.17);lamp(jar(.2*W),.66,.95,.17);blooms(11)
def stargazing(o):
    bay(o,.47,.32,1.9,(.2,.14,.22));W=view.w;place(telescope(.52*W),.76,.7,.52,turn=.2);cloth=drape(blanket(.6*W,0x8f86d8,0xf6efff),.4,.76,.58,.08,.01);on(cloth,books(.3*W),.3,.2,.42,.2)
    cat('orange','lie',.36,.74,.31,.05);cat('white','curl',.62,.88,.27,-.1);cat('calico','loaf',.9,.88,.23,-.3);lamp(jar(.24*W),.08,.82,.24);lamp(lantern(.2*W,0x5b5490),.24,.93,.18);p,q=sea(.62,.42,.14);sailboat(.14*W,0xe88fa8,0xfff3e2).put((*p[:2],-.01),q,.4)
    trees(lambda px,i:pine(px,0x5f8fa0,(0x5f8fa0,0x74a5b0,0x4f7c92),0,5),[(.0,.56,.26),(.98,.54,.24)]);blooms(11)
def moonbed(o):
    s=stage(1400,1400,.5,1.6,0.,lambda x,y:np.full(np.broadcast(x,y).shape,-50.),o.get('samples',100),o.get('scale',1.),90);haze(0x6a5cae,60,160,.3);sky([(0,0xf3b8cf),(.3,0xc79ad6),(.62,0x7467bd),(1,0x2c2a66)],(.72,.68,.98),1.);sun((-.45,.6,-.9),2.4,(.95,.9,1.),.25);sun((.8,.3,.25),1.2,(1,.66,.85),.3);W=view.w;night(1.,26)
    hang(crescent(.95*W,shine=1.05),.52,.5,5,.95,lean=-.55);rng=np.random.default_rng(6);tone=[0xfff4fb,0xf7e3f6,0xe9dcfb,0xffe6ee]
    def cloud(u,v,far,size,c):
        m=Model();r=np.random.default_rng(int(u*97+v*31));n=9
        for i in range(n):a=(i+.5)/n*2-1;q=.2*(1-a*a)+.09;plush(m,ball((a*.46,r.normal()*.05,q*.55+r.random()*.05),(q,q*.8,q*.85),28),c,size*W,9,.22,most=16000)
        hang(m,u,v,far,size)
    for i,(u,v,f,z) in enumerate([(.1,.96,4.6,.5),(.48,1.02,4.4,.6),(.9,.97,4.7,.52),(.02,.7,7,.36),(.98,.64,7,.36),(.2,.2,9,.24),(.86,.12,9,.26),(.74,.9,6,.4),(.28,.88,6,.36)]):cloud(u,v,f,z,tone[i%4])
    view.moon=True
    cat('orange','curl',.36,.7,.33,.1,on_=True,sink=.06);cat('gray','loaf',.13,.86,.25,.15,on_=True,sink=.12);cat('white','lie',.8,.88,.27,-.15,on_=True,sink=.1)
    for u,v,z,k in[(.74,.1,.1,0),(.62,.28,.075,1),(.12,.42,.08,2),(.9,.4,.085,3)]:
        p=ray(u,v)*4.6;q=z*4.6/view.f;Model().mesh(tube([(0,0,0),(0,0,4/z*.1)],.012,6),felt(0xfff3c9)).put(p,q);m=Model();m.mesh(slab(np.c_[star(5,.55)]*.5,.2,.5),felt([0xffd36b,0xffb3c4,0xb9ccff,0xfff0b8][k],.7,glow=.35));m.put(p,q)
    lamp(jar(.16*W),.62,.93,.15,on_=True,sink=.06,e=2.)

pictures={'5a':picnic,'5b':garden,'5c':yarns,'6a':teahouse,'6b':shrine,'6c':koi,'7a':sunbath,'7b':castle,'7c':voyage,'8a':mushroomhome,'8b':loglife,'8c':giants,'9a':leaves,'9b':campfire_,'9c':pumpkins,'10a':tree_,'10b':sleigh,'10c':snowcat,'11a':jetty,'11b':stargazing,'11c':moonbed}
if __name__=='__main__':
    out,name,*rest_=sys.argv[sys.argv.index('--')+1:];cats_.awake='awake' in rest_;rest_=[a for a in rest_ if a!='awake'];scale=float((rest_+['1'])[0]);samples=int(rest_[1]) if len(rest_)>1 else 200
    pictures[name](dict(scale=scale,samples=samples))
    for grow in later:grow()
    if cats_.awake:name+='-awake'
    else:json.dump([[kind,*(round(float(k),4) for k in seen(q)),round(float(k*view.f/depth(q)),4)] for kind,q,k,*_ in view.notes],open(f'{out}/{name}.json','w'))
    render(f'{out}/{name}.png')

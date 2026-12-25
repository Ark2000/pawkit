# The seven landscapes. blender -b --python scenes.py -- <folder> <size 5..11> <tall|wide> [scale] [samples]
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *

def frame(tall,scale,samples,eye=3.,far=90):
    'Tall pictures are for phones and hide their middle behind the board, wide ones keep the center calm.'
    return stage(1080,2540,.17,2.8,eye,None,samples,scale,far) if tall else stage(2400,1350,.36,1.15,eye,None,samples,scale,far)
later=[]
def many(make,count,spots,size,seed=1,turn=True,spread=.0,lean=.12,kinds=3):
    """Scatter a few variations of a model. `spots(rng)` returns a picture position or None.
    This happens last, so that nothing grows right in front of the things that were placed by hand."""
    def grow():
        rng=np.random.default_rng(seed);px=size*view.w;models=[make(px) for _ in range(kinds)];tall_=.8;solid=list(view.things)
        for k in range(count):
            at=spots(rng)
            if at is None:continue
            u,v=at[:2];z=size*(at[2] if len(at)>2 else 1)*(1+rng.normal()*spread)
            if any(abs(u-a)<w+.35*z and b-.35*z/view.ratio<v<b+tall_*z/view.ratio for a,b,w in solid):continue
            place(models[k%kinds],u,v,z,turn=rng.random()*6.28 if turn else rng.normal()*.45,lean=rng.normal()*lean)
    later.append(grow)
def field(model,size,a,b,c,rows,cols,seed=1,off=None):
    'Rows of the same plant between three picture positions: first corner, end of the first row, start of the last row.'
    rng=np.random.default_rng(seed);a,b,c=(np.array(q,float) for q in(a,b,c));m=[model(size*view.w) for _ in range(2)]
    for i in range(rows):
        for j in range(cols):
            u,v=a+(b-a)*(j+rng.random()*.5)/cols+(c-a)*i/max(1,rows-1)
            if off is None or off(u,v):place(m[(i+j)%2],u,v,size*(1+rng.normal()*.12)*(1+.5*i/rows),turn=rng.normal()*.5)
def pebbles(road,count,size,colors=(0xe9dcc6,0xd9c8b2,0xf4eadb,0xcdbca8),wide=.95,seed=4):
    'Little stones pressed into a path and along its edges.'
    rng=np.random.default_rng(seed);models=[Model().mesh(ball((0,0,.02),(.5,.4,.22),16),felt(c)) for c in colors];k,way=road.steps(.1)
    for _ in range(count):
        t=rng.random()**.6;i=int((1-t)*(len(k)-1));side=(rng.random()*2-1)*wide if rng.random()<.45 else rng.choice([-1,1])*(.82+.2*rng.random())
        d=way[i];p=k[i]+np.array([-d[1],d[0]])*side*road.wide;z=view.ground(p[:1],p[1:2])[0];models[rng.integers(len(models))].put((p[0],p[1],z),size*road.wide*(.4+rng.random()),rng.random()*6.3)
def pawprints(road,size,gap=.8,color=0xdcbf92):
    'Somebody walked here.'
    m=Model();c=felt(color)
    m.mesh(ball((0,0,0),(.36,.3,.06),18),c)
    for a in(-1.0,-.35,.35,1.0):m.mesh(ball((.56*math.cos(a)+.05,.5*math.sin(a),0),(.15,.12,.05),12),c)
    for n,(p,d) in enumerate(zip(*road.steps(gap))):
        p=p+np.array([-d[1],d[0]])*road.wide*(.24 if n%2 else -.1);z=view.ground(p[:1],p[1:2])[0];m.put((p[0],p[1],z+.004),size*road.wide,math.atan2(d[1],d[0]))
def shades(*colors):return np.array([rgb(c) for c in colors])
def meadow(p,colors,freq=.55,seed=3):
    'Blend a few greens in soft patches.'
    q=p*np.array([1,.6,0]);n=noise(q,freq,seed)*.65+noise(q,freq*2.6,seed+1)*.35;t=np.clip((n-.25)*2,0,.999)*(len(colors)-1);i=t.astype(int)
    return mix(colors[i],colors[np.minimum(i+1,len(colors)-1)],t-i)

def lawn(tall,scale,greens,off=None,long=26,much=1.,seed=3,shade=.6,width=1.5):
    'Grass over all of the land.'
    def tint(p,rng):
        c=meadow(p,greens,seed=seed);return np.clip(c*(1+(rng.random((len(p),1))-.5)*.34)+(rng.random((len(p),1))-.5)*np.array([.08,.03,-.04]),0,1)
    d=ray(.5,1.);near=d[1]*view.eye/-d[2]
    grass(int(1100000*scale*scale*much*(1. if tall else 1.35)),tint,lambda x,y:np.clip(long*(near/y)**.5,6,99)*scale,off,width*scale)
def corners(rng,low=.83,high=1.,wide=.3):
    'Mostly the left and right edges.'
    u=rng.random()**1.6*wide;return (u if rng.random()<.5 else 1-u,low+(high-low)*rng.random())

def daisy_meadow(tall,scale,samples):
    s=frame(tall,scale,samples,3. if tall else 1.6);W=view.w;q=np.random.default_rng(5)
    haze(0xfff1d2,16,95,.72)
    hills=[(.12,.128,.95,46),(.86,.118,.9,58),(.5,.142,.8,70),(1.0,.163,.85,24),(.0,.171,.95,19)] if tall else [(.08,.25,.5,40),(.9,.2,.5,52),(.5,.31,.6,62),(.99,.31,.42,20),(.0,.36,.42,13)]
    view.ground=rolling(hills);greens=shades(0xb5e08a,0xcbe99c,0xa3d680,0xd9efab)
    terraces(*([(.235,.186,.17,1.1),(.785,.167,.13,.4)] if tall else [(.155,.475,.17,.8),(.805,.375,.15,.4)]))
    sky([(0,0xfffaf0),(1-view.hz-.02,0xfffaec),(1-view.hz*.45,0xe3f4fb),(1,0xb9e3fb)],(1,.97,.93),1.);sun((.62,.8,-.95),3.)
    home=yard(.235,.186,.17,.5) if tall else yard(.155,.475,.17,.45)
    road=trail([(1.14,.88),(.8,.853),(.36,.79),(.27,.68),(.46,.5),(.6,.375),(.565,.285),(.43,.225),door(home)] if tall else [(-.08,.86),(.2,.8),(.42,.7),(.45,.6),(.35,.535),door(home)],.3 if tall else .24)
    edge=lambda x,y:smooth(.8,1.15,road(x,y))
    def ground(x,y,z):
        p=np.stack([x,y,z],-1);return mix(meadow(p,greens)*.6,vary(0xf6e2bb,len(x),view.rng,.05),1-smooth(.75,1.1,road(x,y)))
    terrain(ground);lawn(tall,scale,greens,edge,28);pebbles(road,420,.13);pawprints(road,.2)
    clear=lambda u,v,r=1.3:road(*hit(u,v)[:2])>r
    def far(low,high):
        def f(rng):
            u,v=rng.random()*1.06-.03,low+(high-low)*rng.random();return (u,v) if clear(u,v,2.2) else None
        return f
    if tall:
        place(cottage(.17*W),.235,.186,.17,turn=.5);place(windmill(.12*W,blades=False),.785,.167,.13,sink=.05);trees=[(.07,.186,.13),(.40,.176,.075),(.36,.18,.06),(.93,.18,.14),(.66,.166,.05),(.6,.165,.04),(.55,.162,.045),(.02,.165,.08),(.47,.166,.04)]
        many(sheep,5,lambda r:(.62+.3*r.random(),.187+.03*r.random()),.04,3)
        for u,v,z in[(.41,.188,.07),(.99,.2,.16),(.72,.178,.06)]:place(bush(z*W,dots=(0xffffff,0xffb0a0)),u,v,z)
    else:
        place(cottage(.17*W),.155,.475,.17,turn=.45);place(windmill(.16*W,blades=False),.805,.375,.15,sink=.05);trees=[(.0,.535,.19),(.27,.40,.08),(.31,.395,.06),(.885,.40,.09),(.97,.47,.2),(.62,.375,.04),(.57,.37,.045),(.44,.37,.04),(.39,.375,.05),(.7,.385,.06),(.0,.4,.12)]
        many(sheep,7,lambda r:(.68+.3*r.random(),.46+.08*r.random()),.035,3)
        for u,v,z in[(.045,.535,.09),(.27,.48,.075),(.93,.5,.1),(.75,.42,.06)]:place(bush(z*W,dots=(0xffffff,0xffb0a0)),u,v,z)
    kinds=[(0x8fcf82,0xa8dc92,0x77bf74,0xbfe6a0),(0xa3d67c,0xbce394,0x8ac96c,0xd2eda8),(0xffc9b0,0xffd9c0,0xffb9a4,0xffe6d0)]
    for k,(u,v,z) in enumerate(trees):c=kinds[k%2 if k!=2 else 2];place(roundtree(z*W,c[0],c,8*scale,fruit=0xf0604f if k%4==0 else None),u,v,z,turn=k)
    # Flowers all over, tiny at a distance.
    def flowers(rng):
        v=.2+.8*rng.random()**.8 if tall else .42+.58*rng.random()**.8;u=rng.random();p=hit(u,v);patch=noise(np.array([[u*7,(v-view.hz)**.6*9,0]]),1.,8)[0];return (u,v,.4+.6*(v-view.hz)/(1-view.hz)) if clear(u,v,1.15) and patch>.42+.3*rng.random() else None
    z=.07 if tall else .04
    many(lambda px:daisy(px,tall=.42,size=.3,leaves=2),300 if tall else 620,flowers,z,11,False,spread=.15);many(lambda px:poppy(px,tall=.5,size=.26),46 if tall else 120,flowers,z,12,False,spread=.15);many(lambda px:daisy(px,0xffc4d6,0xffd257,9,.44,.6,.25,2),90 if tall else 170,flowers,z,13,False,spread=.15);many(lambda px:daisy(px,0xc2d9ff,0xffe07a,8,.36,.6,.2,2),70 if tall else 150,flowers,z,15,False,spread=.15)
    many(lambda px:tuft(px,0xb9e08c,30,.9),90 if tall else 260,flowers,z*1.1,14,spread=.25)
    if tall:
        field(lambda px:lavender(px),.022,(.56,.196),(.74,.183),(.66,.206),5,16);place(hay(.05*W),.9,.19,.055,turn=.5);place(hay(.05*W),.965,.202,.06,turn=-.3)
        stand(hive(.06*W),home,.68,-.5,.36);stand(hive(.06*W),home,.98,-.4,.34);stand(bush(.09*W,dots=(0xffffff,0xffb0a0)),home,-.8,-.36,.42);fence([(-1.05,-.1),(-1.,-.72),(-.25,-.8)],.46,at=home);fence([(.24,-.8),(1.15,-.76),(1.25,-.1)],.46,at=home);stand(mailbox(.05*W),home,.36,-.98,.34,.4)
        fence([(-.14,.874),(.1,.878),(.33,.881)],.24)
        for u,v,z,k in[(.055,.914,.2,0),(.13,.907,.17,1),(.2,.916,.15,2),(-.01,.902,.18,3)]:place(daisy(z*W,tilt=.8+.05*k),u,v,z,turn=0,lean=.07*(k-1.5))
        place(tulip(.15*W,0xff9d86),.27,.906,.14,lean=.1);place(tulip(.15*W,0xffc56b),.315,.9,.125,lean=-.08);place(tulip(.15*W,0xffb3c4),.355,.905,.12,lean=.12)
        place(signpost(.24*W),.66,.872,.21,turn=-.1);place(yarn(.2*W),.83,.922,.2,turn=.4);place(basket(.2*W),.955,.917,.2);place(can(.15*W),.55,.905,.13,turn=.2)
        place(poppy(.15*W),.72,.915,.14,lean=.08);place(poppy(.13*W),.68,.908,.12,lean=-.12)
        place(snail(.12*W),.6,.94,.11,turn=-.15,sink=-.09);place(stone(.12*W),.44,.918,.12);place(ladybug(.05*W),.44,.912,.055,turn=.5,sink=-.62);place(stone(.09*W,seed=3),.5,.922,.07)
        many(lambda px:mushroom(px,0xf7a072),4,lambda r:(.03+.05*r.random(),.932+.01*r.random()),.05,5)
        many(lambda px:tuft(px,0xc3e694,40,1.),30,lambda r:corners(r,.86,.93,.35),.09,6,spread=.3)
    else:
        field(lambda px:lavender(px),.018,(.72,.46),(.97,.43),(.78,.5),6,22);place(hay(.05*W),.63,.43,.035,turn=.5);place(hay(.05*W),.665,.44,.04,turn=-.3)
        for u,v in[(.07,.545),(.1,.55),(.13,.547)]:place(hive(.04*W),u,v,.04)
        fence([(-.01,.6),(.07,.607),(.15,.59)],.075);fence([(.245,.565),(.3,.56),(.345,.545)],.07)
        place(mailbox(.05*W),.285,.575,.05);cloth=drape(blanket(.15*W),.85,.8,.15,-.22);on(cloth,basket(.08*W),.18,.08,.5);place(yarn(.07*W),.775,.835,.065,turn=.4);place(duck(.03*W),.7,.6,.03)
        for u,v,z,k in[(.045,.93,.11,0),(.085,.915,.1,1),(.125,.93,.085,2),(.01,.905,.1,3),(.165,.915,.08,4)]:place(daisy(z*W,tilt=.7+.05*k),u,v,z,lean=.06*(k-2))
        for u,v,c in[(.2,.92,0xff9d86),(.225,.91,0xffc56b),(.25,.925,0xffb3c4),(.77,.93,0xffb3c4),(.745,.92,0xff9d86)]:place(tulip(.08*W,c),u,v,.075,lean=(u*37%1-.5)*.3)
        for u,v in[(.95,.915),(.975,.93),(.925,.93)]:place(poppy(.09*W),u,v,.085,lean=(u*61%1-.5)*.3)
        place(signpost(.12*W),.2,.76,.12);place(can(.08*W),.28,.905,.07);place(ladybug(.03*W),.305,.935,.026,turn=.5);place(snail(.04*W),.72,.935,.04);place(stone(.05*W),.9,.93,.045);place(stone(.05*W,seed=3),.88,.935,.03)
        many(lambda px:mushroom(px,0xf7a072),5,lambda r:(.965+.03*r.random(),.86+.02*r.random()),.03,5)
        many(lambda px:tuft(px,0xc3e694,40,1.),70,lambda r:corners(r,.8,.95,.33),.05,6,spread=.3)
    return s

def flagstones(road,colors,size=.5,gap=.8,across=.62,seed=8):
    'Flat stones laid into a path, two and three abreast or one by one.'
    rng=np.random.default_rng(seed);flag=[Model().mesh(ball((0,0,0),(.5,.42,.1),20),felt(c)) for c in colors]
    for i,(p,d) in enumerate(zip(*road.steps(gap))):
        side=np.array([-d[1],d[0]])
        for j in ((-1,0,1) if i%2 else (-.5,.5)) if across else (0,):
            q=p+(d*rng.normal()*.07+side*(j*across+rng.normal()*.05))*road.wide;flag[rng.integers(len(flag))].put((q[0],q[1],view.ground(q[:1],q[1:2])[0]),road.wide*(size+.12*rng.random()),rng.random()*6.3)
def garland(points,far,count,colors=(0xffc861,),size=.007,shine=1.5,cord=0x8a7a5a):
    'A string of lights through picture positions.'
    k=spline([ray(u,v)*far+[0,0,view.eye] for u,v in points],count*6);m=Model();one=far/view.f;m.mesh(tube(k,.0012*one,6),felt(cord))
    for i in range(count):q=k[i*6+3]-[0,0,size*one*1.3];m.mesh(ball(q,(size*one,size*one,size*one*1.25),14),material_glow(colors[i%len(colors)],shine)).mark('bulb',q,size*one);m.mesh(ball(q+[0,0,size*one*1.15],(size*one*.5,)*3,8),felt(cord))
    m.put((0,0,0))
def stars(count,low,far=110,seed=2,colors=(0xfff6d8,0xffffff,0xffe7b0)):
    rng=np.random.default_rng(seed);groups=[[] for _ in colors]
    for k in range(count):
        u,v=rng.random()*1.04-.02,low*rng.random()**1.1;q=ray(u,v)*far+[0,0,view.eye];r=far/view.f*(.0007+.0016*rng.random()**4)*(1 if view.ratio>1 else .6);groups[k%len(colors)].append(ball(q,(r,)*3,8))
    for c,g in zip(colors,groups):Model().mesh(join(*g),material_glow(c,1.6+0*len(g))).put((0,0,0))
petal_=np.array([(0,-1),(.55,-.35),(.6,.25),(.28,.95),(0,.72),(-.28,.95),(-.6,.25),(-.55,-.35)])
def litter(count,outline,colors,size,where=None,box_=(0,0,1,1),flat=.35,lift=.0):
    'Petals or leaves lying about. `size` is in pixels at the front.'
    p,one=strew(count,where,box_);d=ray(.5,1.);front=depth([0,d[1]*view.eye/-d[2],0])/view.f/view.w;rng=view.rng;k=len(p);m=Model()
    big=one*size*np.minimum(1,(front/one))**.35*(.7+.6*rng.random(k));flecks(m,p+np.c_[np.zeros((k,2)),big*.5+lift*one],np.tile([0,-.25,1.],(k,1)),outline,big,np.clip(shades(*colors)[rng.integers(0,len(colors),k)]*(.88+.24*rng.random((k,1))),0,1),rng,.25,flat);return m.put((0,0,0))
def cherry_lane(tall,scale,samples):
    s=frame(tall,scale,samples,3. if tall else 1.6);W=view.w
    haze(0xffedf1,16,100,.72)
    hills=[(.1,.135,.9,40),(.9,.128,.9,52),(.5,.152,.8,66),(1.04,.166,.85,22),(-.04,.169,.95,18)] if tall else [(.05,.27,.5,38),(.93,.25,.55,46),(.5,.325,.6,62),(1.03,.33,.4,18),(-.02,.36,.42,13)]
    view.ground=rolling(hills);greens=shades(0xc4e3a0,0xd7ecb4,0xb0d892,0xe7f2c8);terraces(*([(.2,.168,.15,.5),(.545,.212,.12,.5)] if tall else [(.785,.395,.12,.5)]))
    sky([(0,0xfffaf5),(1-view.hz-.02,0xfff2f0),(1-view.hz*.5,0xfde9f3),(1,0xc4e0fb)],(1,.965,.96),1.);sun((.6,.8,-.95),3.)
    if not tall:view.ground=basin(view.ground,.83,.72,.13,.085)
    road=trail([(-.14,.872),(.2,.85),(.6,.79),(.72,.68),(.55,.5),(.42,.37),(.46,.27),(.55,.21),(.5,.178)] if tall else [(.34,1.05),(.36,.86),(.45,.64),(.6,.5),(.52,.4),(.5,.36)],.3 if tall else .25)
    edge=lambda x,y:smooth(.85,1.1,road(x,y))*(1 if tall else smooth(.92,1.02,view.ground.edge(x,y)))
    terrain(lambda x,y,z:mix(meadow(np.stack([x,y,z],-1),greens)*.62,vary(0xe9d9cf,len(x),view.rng,.06),1-smooth(.8,1.05,road(x,y))))
    lawn(tall,scale,greens,edge,22,1.,5)
    flagstones(road,(0xe4dcd6,0xd6cdc8,0xf0e9e2,0xdbcfd0))
    if tall:
        hang(mountain(.6*W),.66,.171,84,.46);place(pagoda(.15*W),.2,.168,.15,turn=.35)
        trees=[(1.0,.232,.36),(.045,.215,.24),(.37,.176,.1),(.45,.172,.07),(.565,.174,.075),(.63,.18,.11),(.73,.19,.15),(.32,.19,.14),(.85,.176,.1),(.08,.168,.09),(.93,.166,.07),(.28,.163,.06),(.78,.163,.055),(.51,.165,.05)]
        for u,v in[(.42,.193),(.68,.207),(.36,.215)]:place(stonelantern(.06*W),u,v,.055)
        place(torii(.12*W),.545,.212,.12,turn=.12)
    else:
        hang(mountain(.4*W),.4,.385,60,.32);place(pagoda(.16*W),.785,.395,.12,turn=-.3)
        trees=[(.055,.76,.42),(.2,.5,.17),(.985,.62,.3),(.3,.44,.1),(.37,.41,.07),(.62,.42,.08),(.66,.45,.1),(.88,.42,.12),(.44,.385,.045),(.56,.385,.045),(.98,.4,.13),(.12,.44,.12),(.75,.375,.05),(.25,.39,.07)]
        for u,v in[(.395,.5),(.61,.56),(.36,.6)]:place(stonelantern(.07*W),u,v,.065)
    for i,(u,v,z) in enumerate(trees):place(cherry(z*W,max(5.5,8*scale)),u,v,z,turn=i*1.3)
    litter(int((9000 if tall else 15000)),petal_,(0xffd3e0,0xffbfd3,0xfff0f4,0xffa9c4),9*scale)
    q=lambda r:(r.random(),(.22+.75*r.random()**.8) if tall else (.45+.55*r.random()))
    def soft(r):
        u,v=q(r);p=hit(u,v);return (u,v,.4+.6*(v-view.hz)/(1-view.hz)) if edge(p[:1],p[1:2])[0]>.9 and noise(np.array([[u*6,v*9,0]]),1.,3)[0]>.5 and (v<.9 or not tall) else None
    z=.06 if tall else .036;many(lambda px:daisy(px,0xffa9c8,0xffe9a0,9,.34,.6,.24,2),120 if tall else 260,soft,z,21,False,spread=.15);many(lambda px:clover(px,0x9ccf88),70 if tall else 160,soft,z*1.1,22,spread=.2);many(lambda px:tuft(px,0xcde8a4,30,.8),80 if tall else 220,soft,z*1.1,23,spread=.25)
    if tall:
        place(bush(.3*W,0xe98bb0,(0x7fb877,0x92c786,0x6ea86d),8*scale,(0xff9dbf,0xffc0d6,0xfff0f5)),.985,.885,.3);place(stonelantern(.27*W),.1,.918,.27,turn=.2);place(bush(.2*W,shades=(0x7fb877,0x92c786,0x6ea86d),size=8*scale,dots=(0xff9dbf,0xffc0d6)),-.02,.905,.24)
        place(teabench(.32*W),.42,.893,.32,turn=.06);place(luckycat(.13*W),.655,.905,.135,turn=.1);place(wagasa(.36*W),.86,.917,.32);place(stone(.1*W),.24,.917,.08);place(stone(.1*W,seed=4),.285,.921,.05)
        many(lambda px:tuft(px,0xcde8a4,36,.9),24,lambda r:corners(r,.875,.93,.35),.08,6,spread=.3)
    else:
        pond(view.ground);rng=np.random.default_rng(3);L=view.ground;leafs=[Model().mesh(ball((0,0,0),(.5,.42,.05),24),felt(c)) for c in(0x86c08a,0x9ccf88)]
        for k in range(34):
            a=k*2*np.pi/34+rng.random()*.1;e=1.05/(1+.08*np.sin(a*3+1)+.05*np.sin(a*5));place_=np.array([L.center[0]+math.cos(a)*L.size[0]*e,L.center[1]+math.sin(a)*L.size[1]*e]);stone(.03*W,0xd2cac4,k%5).put((*place_,view.ground(place_[:1],place_[1:])[0]-.01),L.unit*(.022+.02*rng.random()),rng.random()*6)
        for k in range(9):a=rng.random()*6.28;d=.25+.55*rng.random();leafs[k%2].put((L.center[0]+math.cos(a)*L.size[0]*d,L.center[1]+math.sin(a)*L.size[1]*d,L.level),L.unit*(.026+.012*rng.random()),rng.random()*6)
        for k in range(5):
            a=k*1.4+.5;d=.45;p=(L.center[0]+math.cos(a)*L.size[0]*d,L.center[1]+math.sin(a)*L.size[1]*d,L.level-.004*L.unit);f=Model();f.mesh(ball((0,0,0),(.5,.15,.05),24),felt([0xff8a4a,0xfff4ea][k%2],.4,coat=.4));f.mesh(ball((.55,0,0),(.2,.13,.02),14),felt(0xffc9a4));f.mesh(ball((-.1,0,.03),(.2,.1,.035),14),felt([0xfff4ea,0xff8a4a][k%2],.4));f.put(p,L.unit*.03,a+1.2)
        place(bridge(.2*W),.83,.715,.27,turn=.12,sink=.03)
        place(teabench(.17*W),.165,.83,.17,turn=.1);place(luckycat(.075*W),.27,.845,.075,turn=.15);place(wagasa(.17*W),.075,.9,.17);place(stonelantern(.15*W),.965,.86,.15);place(stonelantern(.12*W),.31,.72,.1)
        for u,v,z in[(.02,.93,.14),(.985,.94,.16),(.7,.6,.06),(.28,.93,.07)]:place(bush(z*W,0xe98bb0,(0x7fb877,0x92c786,0x6ea86d),8*scale,(0xff9dbf,0xffc0d6,0xfff0f5)),u,v,z)
        many(lambda px:tuft(px,0xcde8a4,36,.9),60,lambda r:corners(r,.8,.96,.33),.045,6,spread=.3)
    return s

def lagoon(tall,scale,samples):
    s=frame(tall,scale,samples,3. if tall else 1.7,160);W=view.w;rng=view.rng
    haze(0xe6f8fd,40 if tall else 30,170,.62 if tall else .7)
    sky([(0,0xf4fdff),(1-view.hz-.02,0xf2fcff),(1-view.hz*.55,0xc4ebfb),(1,0x8fd2f7)],(.98,.985,1),1.);sun((.6,.75,-.95),3.)
    d=ray(.5,.82 if tall else .8);shore=d[1]*view.eye/-d[2]
    def line(x):x=np.asarray(x,float);return shore*(1+(.035*np.sin(x*2.3+.6)+.02*np.sin(x*5.1)) if tall else 1+.0*x+.16*np.sin(x*.42+2.4)+.03*np.sin(x*2.1))-(0 if tall else 0)
    def ground(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));t=line(x)-y;p=np.stack([x.ravel(),y.ravel(),0*x.ravel()],-1)
        return np.where(t>0,.13*t/(1+.12*t),.22*t)+(noise(p,2.2,3).reshape(x.shape)-.5)*.05*np.clip(t*2,0,1)
    view.ground=ground;view.far=30
    sand=lambda x,y,z:np.clip(mix(np.repeat(rgb(0xfbe3b8)[None],len(x),0),np.repeat(rgb(0xe9c48d)[None],len(x),0),(1-smooth(.0,.35,line(x)-y))*.8)*(1+(rng.random((len(x),1))-.5)*.08),0,1)
    v,f=terrain(sand);land=view.land;view.far=160
    # The sea: pale over the sand, deeper outside, with lines of foam rolling in.
    y=np.geomspace(shore*.7,170,760);u=np.linspace(-.15,1.15,520);X=np.outer(y*1.12,(u-.5)/view.f);Y=np.repeat(y[:,None],520,1);q=np.stack([X.ravel(),Y.ravel(),0*X.ravel()],-1);out=Y.ravel()-line(X.ravel());far=out/shore
    wave=(np.sin(out*3.1+noise(q,.6,2)*5)*.5+.5)**2;Z=.02*wave*np.clip(far*3,0,1)+.012*(noise(q,1.6,6)-.5);c=mix(np.repeat(rgb(0xd6f5ea)[None],len(q),0),np.repeat(rgb(0x86dfdc)[None],len(q),0),smooth(0,.45,far));c=mix(c,np.repeat(rgb(0x52c0dc)[None],len(q),0),smooth(.4,2.6,far));c=mix(c,np.repeat(rgb(0x3fa9d6)[None],len(q),0),smooth(3,14,far)*.8)
    c=c*(1+.12*(wave-.5)*np.clip(1.6-far*.15,.2,1))[:,None];n1,n2=noise(q,2.6,9),noise(q*[1,2.2,1],1.1,5);foam=np.zeros(len(q))
    for at,w,k in[(.03,.05,1.),(.2,.028,.8),(.46,.022,.6),(.85,.02,.45),(1.4,.02,.3)]:foam=np.maximum(foam,k*(1-smooth(.5,1.1,np.abs(out/shore*1-at-(n2-.5)*.09)/w+(n1-.5)*1.1))*(1 if at<.1 else smooth(.38,.55,noise(q,.8,int(at*50)))))
    c=mix(c,np.repeat(rgb(0xffffff)[None],len(q),0),foam);spark=(noise(q*[1,2.6,1],3.2,12)>.80)*np.clip(far*.5,0,1)*.45;c=mix(c,np.repeat(rgb(0xffffff)[None],len(q),0),spark)
    m=water(.12,1.4,.2);mesh(np.c_[q[:,:2],Z+foam*.012],grid(760,520,False)[:0] or [x[::-1] for x in grid(760,520,False)],m,np.clip(c,0,1))
    # Bubbles in the foam.
    k=np.flatnonzero(foam>.6);k=k[rng.permutation(len(k))[:5200]];one=depth(q[k])/view.f/W;b=[ball(q[i]+[rng.normal()*o*3,rng.normal()*o*3,.012],(o*(1.3+2*rng.random()),)*3,6) for i,o in zip(k,one) if o<.02];Model().mesh(join(*b),felt(0xffffff,.4)).put((0,0,0)) if b else None
    def islet(u,v,z,trees=3,color=0xa9d78c,seed=1):
        'A round island standing in the sea.'
        r=np.random.default_rng(seed);p=ray(u,v);p=p*view.eye/-p[2]+[0,0,view.eye] if p[2]<0 else ray(u,view.hz+.004)*150+[0,0,view.eye];k=z*depth(p)/view.f;px=z*W;m=Model();v_,f_=ball((0,0,-.02),(.5,.3,.15),48);v_=v_*[1,1,1]+[0,0,-.035];v_=v_+unit(v_)*((noise(v_,6,seed)-.5)*.05)[:,None];v_[:,2]=np.maximum(v_[:,2],-.02);m.mesh((v_*[1.12,1.12,.5],f_),felt(0xf6dfb2));plush(m,(v_,f_),color,px,5,.3)
        m.put((p[0],p[1],0),k)
        for i in range(trees):
            a=(i+.5)/trees-.5;kk=[lambda q:palm(q,.25+.2*r.random()),lambda q:bush(q,size=7*scale)][i%3==2];t=kk(.45*px);t.put((p[0]+a*.6*k,p[1]-.02*k,.09*k),k*(.42 if i%3!=2 else .3),r.random()*6)
        return p,k
    if tall:
        islet(.84,.196,.42,4,seed=2);islet(.5,.193,.16,2,seed=3);islet(.1,.194,.2,2,seed=4)
        p=ray(.235,.196);p=p*view.eye/-p[2]+[0,0,view.eye];k=.2*depth(p)/view.f
        for i in range(26):a=i*2.4;rr=.05+.3*math.sqrt(i/26);stone(.05*W,0xb9b2ab,i%6,0x9fc98a if i%3==0 else None).put((p[0]+math.cos(a)*rr*k,p[1]+math.sin(a)*rr*k*.6,.02*k+.1*k*(1-rr*2.6)),k*(.28+.16*rng.random()),a)
        lighthouse(.2*W).put((p[0],p[1],.1*k),k*.98)
        sb=ray(.6,.2);sb=sb*view.eye/-sb[2];sailboat(.07*W).put((sb[0],sb[1],-.01),.07*depth(sb+[0,0,view.eye])/view.f,.4)
        for i,(u,v) in enumerate([(.02,.24),(.97,.3),(.985,.42),(.02,.55),(.97,.66)]):q_=ray(u,v);q_=q_*view.eye/-q_[2];stone(.1*W,0xb9b2ab,i,0x9fc98a).put((q_[0],q_[1],-.03),.1*q_[1]/view.f,i)
    else:
        islet(.14,.385,.3,5,seed=2);islet(.44,.383,.12,2,seed=3);islet(.63,.382,.09,1,seed=5);islet(.985,.4,.2,3,seed=6)
        p=ray(.82,.43);p=p*view.eye/-p[2]+[0,0,view.eye];k=.2*depth(p)/view.f
        for i in range(34):a=i*2.4;rr=.05+.36*math.sqrt(i/34);stone(.05*W,0xb9b2ab,i%6,0x9fc98a if i%3==0 else None).put((p[0]+math.cos(a)*rr*k,p[1]+math.sin(a)*rr*k*.6,.02*k+.1*k*(1-rr*2.4)),k*(.28+.16*rng.random()),a)
        lighthouse(.2*W).put((p[0],p[1],.1*k),k*.76)
        for u,v,z in[(.3,.45,.06),(.7,.415,.035)]:sb=ray(u,v);sb=sb*view.eye/-sb[2];sailboat(z*W,[0xee6a55,0x4f8fc0][z<.05]).put((sb[0],sb[1],-.01),z*depth(sb+[0,0,view.eye])/view.f,.4)
        for i,(u,v) in enumerate([(.72,.6),(.95,.55),(.98,.58),(.04,.52)]):q_=ray(u,v);q_=q_*view.eye/-q_[2];stone(.05*W,0xb9b2ab,i,0x9fc98a).put((q_[0],q_[1],-.03),.07*q_[1]/view.f,i)
    view.far=30;view.land=land
    dry=lambda x,y:(line(x)-y>.12)*1.
    # Sand: grains, pebbles and bits of shell.
    pt,one=strew(16000,dry,(0,.75,1,1));b=[ball(a,(o*(1.2+2.2*rng.random()),)*2+(o*1.2,),6) for a,o in zip(pt[:2600],one)];cols=[0xfff6e6,0xf2c9a0,0xe9b98c,0xffd9c8]
    for i in range(4):Model().mesh(join(*b[i::4]),felt(cols[i],.6)).put((0,0,0))
    grass_=lambda px:tuft(px,0xb9d58a,34,1.)
    if tall:
        many(grass_,16,lambda r:corners(r,.87,.99,.06),.13,6,spread=.3)
        place(beachumbrella(.42*W),.13,.915,.36,turn=.0);cloth=blanket(.3*W,0x7fd0dc,0xfffaf0);drape(cloth,.2,.925,.26,.2,.0);place(beachball(.16*W),.36,.905,.17,turn=.5);place(sandcastle(.24*W),.58,.898,.24,turn=.25);place(bucket(.22*W),.8,.912,.23,turn=.2);place(crab(.13*W),.42,.955,.12,turn=.2)
        for u,v,z,t in[(.6,.945,.1,.3),(.74,.94,.09,-.4),(.1,.965,.1,.2)]:place(starfish(z*W,[0xff9a76,0xffc56b,0xff8fa0][int(u*10)%3]),u,v,z*1.1,turn=t)
        for u,v,z,c in[(.52,.96,.09,0xffb9a4),(.86,.965,.1,0xffd9a8),(.37,.975,.075,0xc9b6f0)]:place(scallop(z*W,c),u,v,z*1.1,turn=(u*7%1-.5))
    else:
        many(grass_,34,lambda r:corners(r,.86,.99,.12),.07,6,spread=.3)
        place(palm(.5*W,.3),.02,.86,.44);place(palm(.4*W,-.1),.105,.93,.3,turn=.4);place(beachumbrella(.24*W),.235,.885,.24);drape(blanket(.17*W,0x7fd0dc,0xfffaf0),.265,.905,.17,.2,.0);place(beachball(.08*W),.365,.9,.085,turn=.5)
        place(sandcastle(.15*W),.86,.87,.16,turn=.25);place(bucket(.13*W),.965,.885,.13,turn=.2);place(crab(.075*W),.75,.93,.075,turn=-.2)
        for u,v,z,t in[(.13,.955,.055,.3),(.8,.955,.055,-.4),(.4,.965,.045,.2),(.92,.95,.05,1)]:place(starfish(z*W,[0xff9a76,0xffc56b,0xff8fa0][int(u*10)%3]),u,v,z*1.1,turn=t)
        for u,v,z,c in[(.26,.965,.045,0xffb9a4),(.7,.965,.05,0xffd9a8),(.045,.965,.05,0xc9b6f0),(.895,.965,.04,0xffb9a4)]:place(scallop(z*W,c),u,v,z*1.1,turn=(u*7%1-.5))
    return s

def spread(view_low,edge=None,patch=.5,seed=3,power=.8,keep=1.):
    'Random places on the land for small plants, thinner in patches.'
    def f(r):
        u,v=r.random(),view_low+(1-view_low)*r.random()**power;p=hit(u,v)
        if edge is not None and edge(p[:1],p[1:2])[0]<.9:return None
        if noise(np.array([[u*6,v*9,0]]),1.,seed)[0]<patch or r.random()>keep:return None
        return u,v,.4+.6*(v-view.hz)/(1-view.hz)
    return f
def grove(tall,scale,samples):
    s=frame(tall,scale,samples,3. if tall else 1.6);W=view.w
    haze(0xf4fcdc,9 if tall else 8,62 if tall else 46,.9)
    hills=[(.1,.15,.8,30),(.9,.145,.8,34),(.5,.165,.8,44),(1.06,.18,.9,16),(-.08,.185,.9,13)] if tall else [(.05,.33,.5,26),(.93,.32,.5,28),(.5,.35,.6,38),(1.03,.4,.35,13),(-.03,.42,.35,11)]
    view.ground=rolling(hills,.09);greens=shades(0xa6d683,0xbfe494,0x92c878,0xd3eda9);terraces(*([(.225,.203,.2,.6),(.72,.19,.12,.6),(.5,.18,.05,.6)] if tall else [(.205,.545,.19,.6),(.8,.5,.11,.6),(.7,.45,.055,.6),(.36,.44,.045,.6)]))
    sky([(0,0xfbffe9),(1-view.hz-.02,0xfaffe4),(1-view.hz*.4,0xe4f6cb),(1,0xbfe5b4)],(.97,1,.92),1.);sun((.55,.8,-1.05),3.1,(1,.96,.8))
    home=yard(.225,.203,.2,.12) if tall else yard(.205,.545,.19,.15)
    road=trail([(1.14,.866),(.8,.853),(.38,.79),(.29,.68),(.46,.5),(.58,.38),(.52,.29),(.36,.235),door(home,0,-.4)] if tall else [(.36,1.06),(.37,.86),(.47,.7),(.42,.6),(.3,.565),door(home,0,-.4)],.26 if tall else .22)
    edge=lambda x,y:smooth(.55,1.,road(x,y));terrain(lambda x,y,z:mix(meadow(np.stack([x,y,z],-1),greens)*.6,vary(0xcdbf98,len(x),view.rng,.06),(1-smooth(.6,1.05,road(x,y)))*.75))
    lawn(tall,scale,greens,edge,15,1.05,5,width=1.6);flagstones(road,(0xd6d0c0,0xc6c2b2,0xe2dccb),.92,1.45,0)
    caps=[(0xee6a50,0xfff8ea),(0xf3a03c,0xfff3d6),(0x8fa8e6,0xf4f7ff),(0xb58fdc,0xfaf0ff),(0xf6c9a8,0xffffff)]
    if tall:
        for u,v,z,k in[(.5,.178,.07,3),(.4,.181,.09,4),(.6,.18,.085,5),(.86,.186,.13,6),(.94,.18,.09,7),(.06,.186,.12,8),(.3,.176,.06,9),(.68,.175,.05,10),(.455,.174,.04,11),(.76,.176,.06,12)]:place(bigtree(z*W,seed=k,tall=2.6 if z>.2 else 6.),u,v,z,turn=k)
        tops=[foliage(.24*W,size=9*scale,seed=k) for k in range(4)]
        for k in range(26):row=k%2;u=(k+.5)/26*1.1-.05;hang(tops[k%4],u,(.012 if row else .045)+.012*math.sin(k*2.3),(22 if row else 36)+3*math.sin(k*4),.24 if row else .19)
        place(mushroomhouse(.2*W),.225,.203,.2,turn=.12);place(mushroomhouse(.12*W,0xf3a03c),.72,.19,.12,turn=-.2);place(mushroomhouse(.06*W,0x8fa8e6),.5,.18,.05)
        garland([(-.03,.1),(.2,.128),(.5,.108),(.78,.13),(1.03,.098)],11,30)
        for u,v,z in[(.07,.212,.12),(.36,.205,.08),(.9,.21,.14),(.6,.192,.05),(.83,.195,.07)]:place(fern(z*W),u,v,z*1.3,turn=u*9)
    else:
        for u,v,z,k in[(-.01,.7,.3,1),(1.,.72,.33,2),(.3,.44,.07,3),(.42,.4,.045,4),(.56,.395,.04,5),(.68,.42,.06,6),(.76,.45,.09,7),(.09,.5,.12,8),(.92,.5,.12,9),(.37,.41,.045,10),(.63,.405,.045,11),(.48,.39,.03,12),(.24,.42,.05,13),(.85,.43,.07,14)]:place(bigtree(z*W,seed=k,tall=2.6 if z>.2 else 6.),u,v,z,turn=k)
        tops=[foliage(.15*W,size=9*scale,seed=k) for k in range(4)]
        for k in range(34):row=k%2;u=(k+.5)/34*1.1-.05;hang(tops[k%4],u,(.02 if row else .085)+.025*math.sin(k*2.3),(15 if row else 26)+3*math.sin(k*4),.15 if row else .12)
        place(mushroomhouse(.19*W),.205,.545,.19,turn=.15);place(mushroomhouse(.11*W,0xf3a03c),.8,.5,.11,turn=-.2);place(mushroomhouse(.06*W,0x8fa8e6),.7,.45,.055);place(mushroomhouse(.05*W,0xb58fdc),.36,.44,.045)
        garland([(-.03,.16),(.17,.235),(.4,.2),(.62,.232),(.82,.2),(1.03,.15)],9,44,size=.0045)
    low=.2 if tall else .42;z=.075 if tall else .042
    for i,(cap,dot) in enumerate(caps):many(lambda px,cap=cap,dot=dot:mushroom(px,cap,dot,tall=.5,wide=.3),44 if tall else 100,spread(low,edge,.46,i+3),z*(1 if i<2 else .75),30+i,spread=.3,lean=.16)
    many(lambda px:clover(px,0x9fd68a),110 if tall else 260,spread(low,edge,.4,9),z*1.1,41,spread=.2);many(lambda px:fern(px,0x9ad383),40 if tall else 90,spread(low,edge,.42,12),z*2,42,spread=.3);many(lambda px:daisy(px,0xffffff,0xffe07a,8,.34,.6,.2,2),60 if tall else 150,spread(low,edge,.5,14),z*.8,43,False,spread=.2)
    many(lambda px:stone(px,0xbfbcae,3,0xa6d683),14 if tall else 30,spread(low,edge,.3,16),z*1.6,44,spread=.4)
    if tall:
        place(log(.4*W),.16,.902,.4,turn=.12);
        for u,v,z,c in[(.05,.868,.1,0),(.13,.866,.13,0),(.21,.868,.09,1)]:place(mushroom(z*W,*caps[c]),u,v+.012,z)
        place(hedgehog(.18*W),.47,.918,.18,turn=-.1);place(lantern(.17*W),.62,.908,.18,turn=.3);place(mushroom(.3*W),.86,.91,.3,lean=.05);place(mushroom(.2*W,0xf3a03c),.735,.918,.19,lean=-.08);place(mushroom(.15*W),.97,.925,.17,lean=.1)
        for u,v,z in[(.3,.925,.075),(.36,.92,.06),(.56,.93,.06)]:place(acorn(z*W),u,v,z*1.2,turn=u*20)
        place(snail(.09*W),.27,.88,.08) if 0 else None;place(fern(.2*W),-.03,.93,.2);place(fern(.26*W),1.0,.9,.26,turn=1.)
        many(lambda px:tuft(px,0xc9eba0,30,.8),18,lambda r:corners(r,.88,.935,.4),.07,6,spread=.3)
    else:
        place(log(.2*W),.1,.86,.2,turn=.12)
        for u,v,z,c in[(.05,.84,.05,0),(.1,.838,.065,0),(.145,.84,.045,1)]:place(mushroom(z*W,*caps[c]),u,v+.012,z)
        place(hedgehog(.09*W),.24,.9,.09,turn=-.1);place(lantern(.09*W),.3,.86,.09,turn=.3);place(mushroom(.16*W),.9,.88,.17,lean=.05);place(mushroom(.11*W,0xf3a03c),.82,.9,.11,lean=-.08);place(mushroom(.09*W,0x8fa8e6,0xf4f7ff),.965,.92,.1,lean=.1);place(squirrel(.08*W),.745,.88,.08,turn=.2)
        for u,v,z in[(.19,.935,.035),(.7,.93,.035),(.275,.93,.03)]:place(acorn(z*W),u,v,z*1.2,turn=u*20)
        for u,v,z in[(.01,.94,.16),(.99,.95,.15),(.33,.76,.07),(.67,.72,.07),(.045,.66,.1),(.95,.66,.1)]:place(fern(z*W),u,v,z,turn=u*9)
        many(lambda px:tuft(px,0xc9eba0,30,.8),50,lambda r:corners(r,.8,.96,.33),.04,6,spread=.3)
    return s

def maple_valley(tall,scale,samples):
    s=frame(tall,scale,samples,3. if tall else 1.6);W=view.w
    haze(0xffeed3,16,100,.7)
    hills=[(.1,.122,.95,44),(.88,.112,.9,56),(.5,.14,.8,70),(1.0,.16,.85,24),(.0,.17,.95,19)] if tall else [(.06,.24,.5,40),(.92,.19,.55,50),(.5,.31,.6,62),(1.0,.32,.42,20),(.0,.36,.42,13)]
    view.ground=rolling(hills);greens=shades(0xd8d487,0xe9dc98,0xc8cb7a,0xf2e6ae);terraces(*([(.24,.192,.18,1.1)] if tall else [(.155,.485,.19,.8)]))
    sky([(0,0xfffaf0),(1-view.hz-.02,0xfff6e4),(1-view.hz*.5,0xffe9c6),(1,0xffd3a1)],(1,.965,.9),1.);sun((.65,.75,-.85),3.1,(1,.9,.72))
    home=yard(.24,.192,.18,.42) if tall else yard(.155,.485,.19,.42)
    road=trail([(1.14,.88),(.8,.853),(.36,.79),(.27,.68),(.46,.5),(.6,.375),(.565,.285),(.43,.23),door(home)] if tall else [(-.08,.88),(.2,.82),(.42,.71),(.45,.61),(.36,.545),door(home)],.3 if tall else .24)
    edge=lambda x,y:smooth(.8,1.12,road(x,y))
    terrain(lambda x,y,z:mix(meadow(np.stack([x,y,z],-1),greens)*.62,vary(0xe9cfa4,len(x),view.rng,.06),1-smooth(.75,1.1,road(x,y))));lawn(tall,scale,greens,edge,24);pebbles(road,420,.13,(0xd9c2a4,0xc8ad8d,0xe9d6bb))
    rng=np.random.default_rng(4);sets=[(0xf08a3c,0xffb04a,0xe2623c,0xffc766),(0xe25a3c,0xf07a48,0xcf4a36,0xff9a5c),(0xffc24a,0xffd673,0xf0a93a,0xffe39a)]
    if tall:
        place(cabin(.18*W),.24,.192,.18,turn=.42);trees=[(.055,.2,.17,0),(.4,.183,.1,2),(.35,.178,.075,1),(.95,.193,.2,1),(.47,.175,.06,0),(.535,.174,.055,2),(.6,.173,.06,1),(.66,.172,.07,0),(.73,.168,.08,2),(.8,.166,.09,1),(.87,.169,.1,0),(.14,.168,.09,2),(.09,.166,.075,1),(.3,.17,.07,0),(.76,.176,.07,0),(.0,.176,.1,1),(.56,.178,.045,1),(.68,.181,.06,2),(1.02,.18,.14,2),(.43,.17,.05,1)]
        field(lambda px:pumpkin(px),.022,(.56,.2),(.8,.19),(.63,.216),5,10);stand(woodpile(.07*W),home,.92,-.28,.42,.42);place(hay(.06*W),.88,.2,.06,turn=.5);place(hay(.06*W),.82,.206,.055,turn=-.3)
        fence([(-1.05,-.1),(-1.,-.72),(-.25,-.8)],.46,0xc99a6b,pointed=False,at=home)
    else:
        place(cabin(.19*W),.155,.485,.19,turn=.42);trees=[(-.02,.55,.22,0),(.29,.42,.1,2),(.33,.405,.075,1),(.985,.5,.27,1),(.38,.39,.055,0),(.43,.385,.05,2),(.62,.385,.05,1),(.67,.39,.065,0),(.72,.385,.07,2),(.78,.38,.08,1),(.85,.375,.09,0),(.91,.38,.1,2),(.05,.42,.13,1),(.26,.4,.07,0),(.9,.43,.12,0),(.0,.44,.14,2),(.57,.38,.04,1),(.48,.38,.04,1),(.75,.41,.075,2),(.24,.43,.08,1),(.81,.41,.07,0)]
        field(lambda px:pumpkin(px),.022,(.62,.5),(.78,.47),(.66,.545),4,9);place(woodpile(.07*W),.315,.492,.07,turn=.2);place(hay(.06*W),.88,.52,.055,turn=.5);place(hay(.06*W),.93,.55,.06,turn=-.3)
        fence([(-.01,.61),(.07,.618),(.16,.6)],.08,0xc99a6b,pointed=False)
    for i,(u,v,z,c) in enumerate(trees):place(maple(z*W,sets[c],max(5.5,9*scale)),u,v,z,turn=i*1.3)
    litter(int(3600 if tall else 7000),mapleleaf,(0xf08a3c,0xffb04a,0xe2623c,0xffc766,0xd8563a),13*scale,edge if 0 else None)
    low=.2 if tall else .42;z=.07 if tall else .04
    many(lambda px:daisy(px,0xffd27a,0xb8653a,12,.42,.6,.26,2,0x9fae62),90 if tall else 220,spread(low,edge,.5,3),z,51,False,spread=.15);many(lambda px:daisy(px,0xf59a6a,0x8a4a34,11,.42,.6,.24,2,0x9fae62),70 if tall else 170,spread(low,edge,.5,7),z,52,False,spread=.15);many(lambda px:mushroom(px,0xd98a55,0xfff3dc,tall=.45,wide=.26),46 if tall else 110,spread(low,edge,.48,9),z*.8,53,spread=.25);many(lambda px:tuft(px,0xe9dc93,30,.9),90 if tall else 240,spread(low,edge,.35,11),z*1.1,54,spread=.25)
    if tall:
        place(pumpkin(.3*W),.09,.915,.3);place(pumpkin(.19*W,0xffb04a),.235,.922,.19,turn=1.);place(pumpkin(.12*W,0xf6e2bb),.325,.925,.115,turn=2.)
        place(leafpile(.3*W),.56,.908,.26);place(squirrel(.19*W),.42,.918,.19,turn=.15);place(syrup(.2*W),.72,.922,.2,turn=.15);place(basket(.24*W,0xd9764a),.9,.918,.235)
        for u,v,z in[(.34,.945,.06),(.64,.94,.055),(.79,.94,.06)]:place(acorn(z*W),u,v,z*1.2,turn=u*20)
        many(lambda px:mushroom(px,0xd98a55,0xfff3dc),5,lambda r:(.01+.05*r.random(),.932+.012*r.random()),.06,5);many(lambda px:tuft(px,0xe9dc93,36,.95),24,lambda r:corners(r,.87,.935,.35),.08,6,spread=.3)
    else:
        place(pumpkin(.16*W),.055,.915,.16);place(pumpkin(.1*W,0xffb04a),.14,.925,.1,turn=1.);place(pumpkin(.065*W,0xf6e2bb),.19,.935,.06,turn=2.);place(leafpile(.17*W),.275,.87,.14);place(squirrel(.1*W),.215,.885,.1,turn=.15)
        place(campfire(.14*W),.83,.86,.14);place(log(.13*W),.945,.86,.13,turn=.5);place(basket(.12*W,0xd9764a),.965,.94,.12);place(syrup(.09*W),.735,.925,.09,turn=.15)
        light(tuple(hit(.83,.86)+np.array([0,-.2,.5])),(0,20,0),14,.3,(1,.62,.28),'POINT')
        for u,v,z in[(.32,.945,.03),(.7,.945,.03),(.89,.945,.03)]:place(acorn(z*W),u,v,z*1.2,turn=u*20)
        many(lambda px:tuft(px,0xe9dc93,36,.95),60,lambda r:corners(r,.8,.96,.33),.045,6,spread=.3)
    return s

def snow_cottage(tall,scale,samples):
    s=frame(tall,scale,samples,3. if tall else 1.6);W=view.w;rng=view.rng
    haze(0xeaf1fd,18,100,.7)
    hills=[(.12,.125,.95,44),(.86,.112,.9,56),(.5,.142,.8,70),(1.0,.162,.85,24),(.0,.171,.95,19)] if tall else [(.07,.24,.5,40),(.9,.19,.55,50),(.5,.31,.6,62),(1.0,.32,.42,20),(.0,.36,.42,13)]
    view.ground=rolling(hills,.13);terraces(*([(.24,.195,.19,1.1),(.85,.205,.2,.4)] if tall else [(.155,.49,.19,.8)]))
    sky([(0,0xfdfbff),(1-view.hz-.02,0xfff4ee),(1-view.hz*.55,0xe3ecfd),(1,0xa8c3f0)],(.9,.94,1.),.95);sun((.62,.72,-.8),2.5,(1,.9,.8))
    home=yard(.24,.195,.19,.42) if tall else yard(.155,.49,.19,.42)
    road=trail([(1.14,.88),(.8,.853),(.36,.79),(.27,.68),(.46,.5),(.6,.375),(.565,.285),(.43,.232),door(home)] if tall else [(-.08,.88),(.2,.82),(.42,.71),(.45,.61),(.36,.55),door(home)],.28 if tall else .23)
    edge=lambda x,y:smooth(.8,1.1,road(x,y));base=view.ground
    # The path is trodden a little deeper.
    def trod(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));return base(x,y)-.045*(1-smooth(.5,1.05,road(x,y)))
    view.ground=trod
    terrain(lambda x,y,z:np.clip(mix(np.repeat(rgb(0xf6faff)[None],len(x),0),np.repeat(rgb(0xcbdaf4)[None],len(x),0),(noise(np.stack([x,y,z],-1)*[1,.6,0],.9,3)*.4+.6*(1-smooth(.6,1.1,road(x,y)))))*(1+(rng.random((len(x),1))-.5)*.03),0,1),rough=.7)
    pt,one=strew(9000);k=rng.random(len(pt))<.5;Model().mesh(join(*[ball(a+[0,0,o*.8],(o*(.8+1.5*rng.random()),)*3,6) for a,o in zip(pt[:3600],one)]),felt(0xffffff,.3)).put((0,0,0));Model().mesh(join(*[ball(a+[0,0,o],(o*.8,)*3,6) for a,o in zip(pt[3600:5200],one[3600:])]),material_glow(0xffffff,1.6)).put((0,0,0))
    pawprints(road,.24,.7,0xc3d3ee)
    if tall:
        place(cabin(.19*W,0xa8714b,snow=1),.24,.195,.19,turn=.42);place(xmastree(.2*W),.85,.205,.2)
        trees=[(.05,.205,.19),(.4,.186,.1),(.36,.179,.075),(.99,.2,.2),(.47,.176,.06),(.53,.175,.05),(.6,.174,.06),(.66,.173,.07),(.73,.172,.085),(.79,.169,.09),(.94,.174,.1),(.12,.169,.09),(.08,.167,.075),(.31,.171,.07),(.7,.181,.08),(.01,.178,.11),(.57,.18,.05),(1.02,.178,.12),(.44,.17,.05),(.63,.182,.06)]
        stand(lamppost(.11*W),home,.42,-.85,.62);place(lamppost(.14*W),.475,.213,.12);place(snowman(.07*W),.64,.206,.075,turn=-.2)
        fence([(-1.05,-.1),(-1.,-.72),(-.25,-.8)],.44,0xb98a63,pointed=False,snow=True,at=home)
    else:
        place(cabin(.19*W,0xa8714b,snow=1),.155,.49,.19,turn=.42);place(xmastree(.23*W),.915,.6,.23)
        trees=[(-.035,.56,.24),(.29,.43,.1),(.33,.41,.075),(.99,.5,.22),(.38,.395,.055),(.43,.388,.05),(.62,.388,.05),(.67,.395,.065),(.72,.39,.07),(.78,.385,.08),(.84,.39,.1),(.05,.43,.13),(.26,.405,.07),(.96,.44,.14),(.0,.45,.14),(.57,.383,.04),(.48,.383,.04),(.75,.42,.08),(.24,.435,.08),(.81,.43,.085)]
        place(lamppost(.1*W),.3,.6,.1);place(lamppost(.08*W),.44,.5,.06);place(lamppost(.1*W),.67,.62,.09)
        fence([(-.01,.612),(.07,.62),(.16,.604)],.08,0xb98a63,pointed=False,snow=True)
    for i,(u,v,z) in enumerate(trees):place(pine(z*W,0x6fa598,(0x6fa598,0x86b8a8,0x5e9488),.75,5 if z>.08 else 4),u,v,z*1.15,turn=i*1.3)
    low=.21 if tall else .43;z=.08 if tall else .045
    many(lambda px:pine(px,0x6fa598,(0x6fa598,0x86b8a8),.7,3),16 if tall else 34,spread(low,edge,.55,3),z*1.3,61,spread=.3);many(lambda px:Model().mesh(ball((0,0,0),(.5,.4,.16),24),felt(0xfafdff,.9,sheen=.2)),60 if tall else 150,spread(low,edge,.3,5),z,62,spread=.4,lean=0);many(lambda px:stone(px,0xc3cbdb,2),12 if tall else 26,spread(low,edge,.4,8),z,63,spread=.3)
    berry=lambda px:twig(px);many(berry,18 if tall else 30,spread(low,edge,.42,12),z*1.2,64,spread=.25)
    if tall:
        place(snowman(.3*W),.115,.918,.29,turn=.12);place(gift(.2*W,0x6aa58e,0xffd36b),.29,.92,.17,turn=.3);place(robin(.1*W),.29,.92,.11,turn=.2,sink=-.45);place(sled(.4*W),.78,.915,.36,turn=-.1,sink=-.05);place(gift(.14*W,0xe8584f,0xfff3e2),.47,.925,.13,turn=-.3)
        for u,v,t in[(.375,.918,-.12),(.41,.921,.16)]:place(candycane(.16*W),u,v,.15,lean=t)
        place(pine(.22*W,0x6fa598,(0x6fa598,0x86b8a8,0x5e9488),.75,5),1.0,.89,.27);place(lantern(.14*W,0x4f5a7a),.56,.918,.13)
    else:
        place(snowman(.17*W),.075,.92,.17,turn=.12);place(gift(.09*W,0x6aa58e,0xffd36b),.155,.93,.085,turn=.3);place(robin(.05*W),.155,.93,.055,turn=.2,sink=-.45);place(sled(.2*W),.815,.925,.19,turn=-.1,sink=-.05);place(gift(.07*W,0xe8584f,0xfff3e2),.24,.94,.065,turn=-.3)
        for u,v,t in[(.195,.925,-.12),(.212,.93,.16)]:place(candycane(.09*W),u,v,.085,lean=t)
        for u,v,z in[(.985,.93,.2),(-.005,.8,.16),(.3,.78,.07),(.7,.86,.07)]:place(pine(z*W,0x6fa598,(0x6fa598,0x86b8a8,0x5e9488),.75,5),u,v,z)
        place(lantern(.07*W,0x4f5a7a),.29,.935,.07)
        for u,v,c in[(.862,.622,0xe8584f),(.955,.63,0xffd36b),(.925,.642,0x7fb8e8),(.888,.636,0x6aa58e)]:place(gift(.05*W,c),u,v,.045,turn=u*20)
    return s
def twig(px):
    'Winter berries on a bare twig.'
    m=Model();rng=view.rng
    for a in(-.45,.05,.5):
        p=spline([(0,0,-.02),(a*.25,0,.25),(a*.6,-.02,.5)],16);m.mesh(tube(p,np.linspace(.014,.007,16),8),wood(0x8a5f45,scale=4))
        for k in range(5):q=p[7+k*2]+rng.normal(size=3)*[.05,.03,.03];m.mesh(ball(q,(.04,.04,.04),12),felt(0xe8584f,.35,coat=.6));m.mesh(ball(q+[0,0,.028],(.03,.03,.016),10),felt(0xfafdff))
    return m

def moonlit_bay(tall,scale,samples):
    s=frame(tall,scale,samples,3. if tall else 1.7,150);W=view.w;rng=view.rng
    haze(0xa88fc9,26,150,.6)
    sky([(0,0xf0b9c6),(1-view.hz-.02,0xeeb5c6),(1-view.hz*.72,0xb492cf),(1-view.hz*.35,0x5f55a4),(1,0x2f2c66)],(.52,.5,.92),.62);sun((-.55,-.35,-1.),1.5,(.75,.78,1.),.2);sun((.5,.9,-.7),.9,(1,.72,.86),.3)
    hills=[(1.05,.158,.5,30,.4)] if tall else [(.95,.27,.3,30,.35)]
    B=rolling(hills,.05);d=ray(.5,.262 if tall else .56);shore=d[1]*view.eye/-d[2]
    mid,span,start_,low_,rise=((-4.6,25.),(4.4,9.),20.,2.1,.22) if tall else ((-9.,20.5),(7.5,9.),15.,.9,.25)
    def ground(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));near=1-smooth(.8,1.12,y/shore*(1+.05*np.sin(x*1.3)+(.03 if tall else .008)*np.sin(x*3.1)));b=B(x,y)
        t=np.clip(y-start_,-9,16);b=b+np.maximum(low_+rise*t-.006*t*t+.05*np.sin(x*2.1+y*.7),0)*(1-smooth(.6,1.,np.hypot((x-mid[0])/span[0],(y-mid[1])/span[1])*(1+.05*np.sin(x*1.7+y))));return b+.28*near-.22*(1-near)
    view.ground=ground
    pink,blue,lilac=0xe88fa8,0x7a8fd6,0xb79bea
    homes=[(.03,.1985,.082,.45,blue),(.14,.1985,.078,.3,pink),(.085,.1735,.068,.35,lilac),(.185,.1735,.068,.15,blue),(.02,.156,.058,.4,pink),(.13,.156,.058,.25,blue)] if tall else [(.035,.438,.09,.5,blue),(.15,.438,.085,.3,pink),(.093,.366,.075,.4,lilac),(.2,.366,.072,.1,blue),(.03,.315,.062,.45,pink),(.15,.313,.06,.25,blue)]
    terraces(*[(u_,v_,z,.62) for u_,v_,z,*_ in homes],*([(.9,.176,.13,.4)] if tall else [(.9,.392,.1,.4)]));ground=view.ground;greens=shades(0x7fa8b8,0x93bcc0,0x6c94ae,0xa9cfc6)
    road=trail([(1.12,.89),(.78,.85),(.38,.68),(.42,.5),(.5,.37),(.53,.3),(.55,.272)] if tall else [(.36,1.06),(.4,.86),(.49,.72),(.57,.62),(.595,.58)],.28 if tall else .22)
    edge=lambda x,y:smooth(.8,1.12,road(x,y))*(ground(x,y)>.03);terrain(lambda x,y,z:mix(mix(meadow(np.stack([x,y,z],-1),greens)*.62,np.repeat(rgb(0xc9b6b0)[None],len(x),0),1-smooth(-.02,.06,z)),vary(0xa8978f,len(x),rng,.05),1-smooth(.75,1.1,road(x,y))))
    lawn(tall,scale,greens,edge,24);pebbles(road,300,.13,(0xcfc3d9,0xb9aecb,0xe3d9ea))
    # Still water that mirrors the moon and the lamps.
    y=np.geomspace(shore*.6,170,260);u=np.linspace(-.15,1.15,120);X=np.outer(y*1.12,(u-.5)/view.f);q=np.stack([X.ravel(),np.repeat(y,120),0*X.ravel()+.0],-1);mesh(q,[x[::-1] for x in grid(260,120,False)],water(.14,.9,.5),mix(np.repeat(rgb(0x6a74c0)[None],len(q),0),np.repeat(rgb(0x8f86cf)[None],len(q),0),smooth(8,90,q[:,1])))
    stars(260 if tall else 420,view.hz*.92)
    for k in range(9 if tall else 14):
        u_,v_=rng.random()*(.62 if tall else .7),view.hz*(.1+.6*rng.random());hang(Model().mesh(slab(star4*[.5,.5],.05),material_glow(0xfff3c9,1.7)).mark('star',(0,0,0),.5),u_,v_,100,(.012+.016*rng.random())*(1 if tall else .6))
    hang(crescent(.2*W),.77 if tall else .8,.122 if tall else .155,90,.17 if tall else .105,lean=-.42)
    warm=lambda p,e,r=.1:light(tuple(p),(0,0,0),e,r,(1,.7,.36),'POINT')
    for u_,v_,z,t,c in homes:p=place(cottage(z*W,0xf3e3e0,c,0x5f6fb8,glow=0xffc25e,shine=2.6,flowers=z>.08),u_,v_,z,turn=t);k=z*depth(p)/view.f;warm(p+np.array([0,-.62*k,.25*k]),6*k*k,.1*k)
    for u_,v_,z in([(.075,.146,.055),(.19,.147,.05),(.245,.16,.05),(.28,.18,.055),(.3,.196,.045),(-.02,.165,.07),(.98,.175,.09),(.93,.18,.06)] if tall else [(.09,.295,.055),(.2,.296,.05),(.245,.33,.055),(.265,.39,.06),(.29,.42,.045),(-.015,.36,.08),(.98,.42,.09),(.93,.4,.06)]):place(pine(z*W,0x5f8fa0,(0x5f8fa0,0x74a5b0,0x4f7c92),0,4),u_,v_,z*1.2)
    p=hit(.9 if tall else .9,.176 if tall else .392);k=(.13 if tall else .1)*depth(p)/view.f;lighthouse(.13*W,0xf3e9ff,0x8f86d8,0xffd98a,5.).put(p,k)
    p=hit(.56,.268) if tall else hit(.6,.575);k=(.2 if tall else .15)*depth(p)/view.f;up=p[2]-.11*k;pier(.2*W,2.4).put((p[0],p[1],up),k,-.18)
    for i,(j,sd) in enumerate(((0,1),(2,-1),(4,1))):q=np.array([sd*.2,j*.6,.56]);c,sn=math.cos(-.18),math.sin(-.18);warm(np.array([p[0]+(q[0]*c-q[1]*sn)*k,p[1]+(q[0]*sn+q[1]*c)*k,up+.62*k]),1.2*k*k,.05)
    sb=ray(.7,.215) if tall else ray(.42,.46);sb=sb*view.eye/-sb[2];kk=(.1 if tall else .06)*depth(sb+[0,0,view.eye])/view.f;sailboat(.1*W,0xb79bea,0xfff3e2).put((sb[0],sb[1],-.01),kk,.4);warm(np.array([sb[0]-.1*kk,sb[1]-.2*kk,.2*kk]),1.5*kk*kk,.05)
    low=.32 if tall else .6;z=.08 if tall else .045
    for i,c in enumerate((0xb9ccff,0xffc3e4,0xfff0b8)):many(lambda px,c=c:glowflower(px,c,1.1),44 if tall else 80,spread(low,edge,.46,3+i),z,71+i,False,spread=.2)
    many(lambda px:clover(px,0x86b3b0),70 if tall else 130,spread(low,edge,.4,9),z*1.1,75,spread=.2);many(lambda px:tuft(px,0x9cc4c4,30,.9),90 if tall else 180,spread(low,edge,.35,11),z*1.2,76,spread=.25);many(lambda px:mushroom(px,0xb79bea,0xfaf0ff,tall=.45,wide=.26),24 if tall else 50,spread(low,edge,.48,13),z*.8,77,spread=.25)
    def lit(model,u_,v_,z,h=.2,e=3.,cloth=None,**more):
        p=on(cloth[0],model,*cloth[1:],z) if cloth else place(model,u_,v_,z,**more);k=z*(cloth[0][1] if cloth else depth(p)/view.f);warm(p+np.array([0,-.32*k,h*k]),e*k*k,.12*k)
    if tall:
        cloth=drape(blanket(.4*W,0x8f86d8,0xf6efff),.48,.914,.32,.08,.012);on(cloth,books(.2*W),.12,.05,.55,.2);lit(jar(.24*W),.13,.918,.24);lit(lantern(.16*W,0x5b5490),0,0,.46,cloth=(cloth,-.32,.14));place(telescope(.34*W),.83,.915,.33,turn=.2)
        for u_,v_,z,c in[(.03,.905,.17,0xb9ccff),(.065,.925,.13,0xffc3e4),(.23,.925,.11,0xb9ccff),(.965,.92,.16,0xffc3e4),(.93,.93,.12,0xb9ccff),(.67,.922,.12,0xfff0b8)]:place(glowflower(z*W,c),u_,v_,z,lean=(u_*37%1-.5)*.3)
        many(lambda px:tuft(px,0x9cc4c4,36,.95),26,lambda r:corners(r,.87,.935,.35),.08,6,spread=.3)
    else:
        cloth=drape(blanket(.2*W,0x8f86d8,0xf6efff),.225,.88,.19,.2);on(cloth,books(.1*W),.1,.05,.52,.2);lit(jar(.12*W),.06,.92,.13);lit(lantern(.09*W,0x5b5490),.36,.875,.08);place(telescope(.2*W),.88,.89,.2,turn=.2);lit(lantern(.09*W,0x5b5490),.775,.9,.08)
        for u_,v_,z,c in[(.015,.9,.1,0xb9ccff),(.03,.94,.075,0xffc3e4),(.085,.968,.06,0xb9ccff),(.98,.93,.09,0xffc3e4),(.96,.94,.07,0xb9ccff),(.33,.965,.07,0xfff0b8),(.7,.93,.07,0xb9ccff),(.945,.9,.08,0xfff0b8)]:place(glowflower(z*W,c),u_,v_,z,lean=(u_*37%1-.5)*.3)
        many(lambda px:tuft(px,0x9cc4c4,36,.95),60,lambda r:corners(r,.8,.96,.33),.045,6,spread=.3)
    return s
def wings(name):
    'The sails of the windmill turn, so they get a picture of their own.'
    s=bpy.context.scene
    for kind,q,_,k,turn in view.notes:
        if kind!='sails':continue
        bpy.data.batch_remove([o for o in bpy.data.objects if o.type in('MESH','CURVES')])
        u,v=seen(q);r=.55*k*view.f/depth(q);sails(200,(0,0,0)).put(q,k,turn);s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
        s.render.use_border=s.render.use_crop_to_border=True;s.render.border_min_x,s.render.border_max_x=u-r,u+r;s.render.border_min_y,s.render.border_max_y=1-v-r/view.ratio,1-v+r/view.ratio;render(name+'-sails.png');return
star4=np.array([(0,1),(.17,.17),(1,0),(.17,-.17),(0,-1),(-.17,-.17),(-1,0),(-.17,.17)])

scenes={5:daisy_meadow,6:cherry_lane,7:lagoon,8:grove,9:maple_valley,10:snow_cottage,11:moonlit_bay}
if __name__=='__main__':
    out,size,shape,*more=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--save'];more=more or ['1'];scale=float(more[0]);samples=int(more[1]) if len(more)>1 else 200
    scenes[int(size)](shape=='tall',scale,samples)
    for grow in later:grow()
    name=f'{out}/{size}-{shape}';spots(name+'.json')
    if '--dry' in more:sys.exit()
    if saving:save(os.path.abspath(name+'.blend'));sys.exit()
    render(name+'.png');wings(name)

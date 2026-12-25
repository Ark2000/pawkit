# Everything that stands around in the landscapes. Each function returns a model
# that stands on the origin. `px` is how many pixels one unit will cover.
from land import *

green=0x6fae5e;soil=0x9a7152
def petal(long,wide,thick=.02,base=.4,cup=0.,curl=0.,seg=18,groove=0.):
    'Lies along +x from the origin and faces +z.'
    def bend(p):
        t=(p[:,0]+1)/2;q=p.copy();y=p[:,1]*(base+(1-base)*t)
        q[:,0]=t*long;q[:,1]=y*wide/2;q[:,2]=p[:,2]*thick/2+cup*y*y*wide+curl*t*t*long-groove*np.exp(-(p[:,1]/.16)**2)*(p[:,2]>0)*np.sin(np.pi*t)
        return q
    return ball((0,0,0),(1,1,1),seg,bend)
def leaf(long,wide,rise=.6,arch=.6,thick=.016,seg=18):
    'A pointed leaf growing from the origin along +x, bending down at the end.'
    def bend(p):
        t=(p[:,0]+1)/2;q=p.copy();w=np.sin(np.pi*np.clip(t,.0,1)**.8)**.9/np.sqrt(np.maximum(1-p[:,0]**2,1e-3))
        y=p[:,1]*np.clip(w,0,1.4);q[:,0]=long*(t*math.cos(rise)+arch*t*t*.25);q[:,1]=y*wide/2;q[:,2]=long*(t*math.sin(rise)-arch*t*t*.55)+p[:,2]*thick/2+.9*y*y*wide
        return q
    return ball((0,0,0),(1,1,1),seg,bend)
def facing(shape,tilt,at=(0,0,0),spin=0):
    'Turn something that faces up so that it looks at the viewer.'
    v,f=shape;return turned(turned(v,spin,'z'),tilt,'x')+np.array(at),f
def flecks(m,roots,normals,outline,size,tint,rng,cup=.25,flat=.5):
    'Many small leaves or blossoms in one mesh.'
    size=np.broadcast_to(size,(len(roots),))
    if saving and len(roots)>400:few=np.arange(0,len(roots),14);roots,normals,tint,size=roots[few],normals[few],np.asarray(tint)[few],size[few]*2.6
    o=np.asarray(outline,float);k=len(o);n=len(roots)
    d=unit(normals+rng.normal(size=(n,3))*flat);a=unit(np.cross(d,rng.normal(size=(n,3))));b=np.cross(d,a)
    r=np.hypot(o[:,0],o[:,1]);ring=roots[:,None]+size[:,None,None]*(a[:,None]*o[None,:,:1]+b[:,None]*o[None,:,1:]+d[:,None]*(cup*r*r)[None,:,None])
    v=np.concatenate([roots[:,None],ring],1).reshape(-1,3);base=np.arange(n)[:,None]*(k+1);j=np.arange(k)
    f=np.stack([np.broadcast_to(base,(n,k)),base+1+j,base+1+(j+1)%k],-1).reshape(-1,3)
    key='flecks'
    if key not in fabric:
        mat=bpy.data.materials.new(key);mat.use_nodes=True;t=mat.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='tint'
        di=t.nodes.new('ShaderNodeBsdfDiffuse');tr=t.nodes.new('ShaderNodeBsdfTranslucent');mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.38
        for q in(di,tr):t.links.new(at.outputs['Color'],q.inputs[0])
        t.links.new(di.outputs[0],mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0]);fog(mat);fabric[key]=mat
    return m.take(mesh(v,f,fabric[key],np.repeat(tint,k+1,0)))
def star(count,inner,steps=1):
    a=np.arange(count*2)*np.pi/count;r=np.where(np.arange(count*2)%2,inner,1.);return np.c_[np.sin(a)*r,np.cos(a)*r]
oval=np.array([(0,-1),(.42,-.45),(.5,.1),(.3,.7),(0,1),(-.3,.7),(-.5,.1),(-.42,-.45)])
blossom=np.array([(math.sin(a)*(.62+.38*abs(math.cos(a*2.5))),math.cos(a)*(.62+.38*abs(math.cos(a*2.5)))) for a in np.arange(20)*np.pi/10])
_half=[(0,1),(.15,.68),(.33,.78),(.25,.36),(.6,.55),(.62,.4),(.95,.42),(.8,.16),(.88,.02),(.42,-.2),(.45,-.42),(.05,-.36)]
mapleleaf=np.array(_half+[(-x,y) for x,y in _half[:0:-1]])

# Flowers
def stalk(m,tall,color=green,wide=.022,bow=.05):
    p=spline([(0,0,0),(bow,0,tall*.4),(bow*.4,-.01,tall*.8),(0,-.02,tall)],24);m.mesh(tube(p,np.linspace(wide,wide*.7,24),10),felt(color));return p
def daisy(px,white=0xfffcf0,heart=0xffc02e,count=14,tall=.72,tilt=.75,size=.27,leaves=3,color=green):
    m=Model();rng=view.rng;stalk(m,tall,color);at=(0,-.02,tall)
    for k in range(leaves):
        a=k*2.4+.4;v,f=leaf(.36,.13,.9-.1*k,.9);m.mesh((turned(v,a,'z')+[0,0,.02+.1*k],f),felt(np.clip(rgb(color)*(.9+.2*rng.random()),0,1)))
    for ring,(n,r,z) in enumerate([(count,1.,0),(count-3,.8,.018)]):
        for k in range(n):
            a=2*np.pi*(k+.5*ring)/n+rng.normal()*.04;v,f=petal(size*r*(1+rng.normal()*.05),size*.46,.024,.45,.5,-.08+rng.normal()*.05,groove=.007)
            m.mesh(facing((turned(v,a,'z')+[0,0,z],f),tilt,at),felt(np.clip(rgb(white)*(.93+.07*rng.random()),0,1)))
    plush(m,facing(ball((0,0,.028),(size*.36,size*.36,size*.23),28),tilt,at),heart,px,min(4.5,.07*px*size/.27/view.k),.8,.75,wild=.2)
    return m
def tulip(px,color=0xff8a7d,tall=.68,leafc=green):
    m=Model();stalk(m,tall,leafc,.024,.03)
    for a in (.5,2.7,4.4):v,f=leaf(.62,.17,1.25,.42);m.mesh((turned(v,a,'z')+[0,0,.01],f),felt(np.clip(rgb(leafc)*(.9+.05*a),0,1)))
    def cup(p):
        q=p.copy();h=(p[:,2]+1)/2;q[:,0]*=1-.25*h**3;return q
    for k in range(6):
        a=k*np.pi/3;v,f=ball((0,0,0),(.095,.045,.17),22,cup);v=turned(v,-.12 if k%2 else -.02,'x')+[0,-.066-.012*(k%2),.15]
        m.mesh((turned(v,a,'z')+[0,-.02,tall-.01],f),felt(np.clip(rgb(color)*(1.0 if k%2 else .84),0,1),sheen=.6))
    return m
def poppy(px,color=0xf2604c,tall=.7,tilt=.55,size=.24):
    m=Model();rng=view.rng;stalk(m,tall,0x7fa862,.015,.07);at=(0,-.02,tall)
    for a in(.6,2.9):v,f=leaf(.34,.1,.7,.8);m.mesh((turned(v,a,'z')+[0,0,.02],f),felt(0x86b368))
    for k in range(5):
        v,f=petal(size,size*1.25,.016,.35,1.2,.3);m.mesh(facing((turned(v,k*2*np.pi/5+rng.normal()*.1,'z')+[0,0,.006*(k%2)],f),tilt,at),felt(np.clip(rgb(color)*(1-.12*(k%2)),0,1)))
    plush(m,facing(ball((0,0,.05),(.05,.05,.045),20),tilt,at),0x4a3040,px,4,.6);return m
def lavender(px,color=0xa98be6,tall=.9):
    m=Model();rng=view.rng
    for s in range(5):
        a=s*2.4;bow=(math.cos(a)*.2,math.sin(a)*.12);t=tall*(1-.09*s);p=spline([(0,0,0),(bow[0]*.3,bow[1]*.3,t*.5),(bow[0],bow[1],t)],24);m.mesh(tube(p,.011,8),felt(0x7aa36b))
        for k in range(26):
            q=p[13+int(k*11/26)];b=k*2.4;r=.036*(1-.5*k/26);m.mesh(ball(q+[math.cos(b)*r,math.sin(b)*r,0],(.026,.026,.034),10),felt(np.clip(rgb(color)*(.8+.4*rng.random()),0,1)))
    return m
def clover(px,color=0x79bd72):
    m=Model();rng=view.rng
    for s in range(6):
        a=s*1.05+.3;at=np.array([math.cos(a)*.2,math.sin(a)*.2,.3+.12*(s%3)]);m.mesh(tube(spline([(0,0,0),at*[.6,.6,.6],at],14),.012,8),felt(color))
        for k in range(3+(s==1)):
            v,f=petal(.16,.18,.016,.3,.6,.05,groove=.006);m.mesh(facing((turned(v,k*2*np.pi/(3+(s==1)),'z'),f),.5,at),felt(np.clip(rgb(color)*(.88+.24*rng.random()),0,1)))
    return m
def tuft(px,color=0x7fc070,count=46,long=1.,spread=.16,wide=2.6,bend=.55):
    m=Model();rng=view.rng;a=rng.random(count)*2*np.pi;r=np.sqrt(rng.random(count))*spread;root=np.c_[np.cos(a)*r,np.sin(a)*r*.7,np.zeros(count)-.02]
    d=unit(np.c_[np.cos(a)*r*2.4+rng.normal(size=count)*.12,np.sin(a)*r*2+rng.normal(size=count)*.12,np.ones(count)])
    m.take(hair(root,d,long*(.5+.6*rng.random(count)),vary(color,count,rng,.22,.04),fiber(),wide/px*(.7+.6*rng.random(count)),8,np.c_[d[:,0]*bend*2,d[:,1]*bend,np.full(count,-bend*.5)],.12));return m

# Trees and bushes
def crown(m,balls,px,color,shades=None,size=9.,dense=.05,outline=oval,under=.55,cup=.25):
    'Leaves all over a few round shapes. `size` is the length of a leaf in pixels.'
    rng=view.rng;shades=shades or [color];base=np.clip(rgb(color)*under,0,1)
    for at,r in balls:
        s=ball(at,(r,r*.92,r*.86) if np.isscalar(r) else r,40);v,f=s;v=v+(noise(v,5/max(np.ptp(v[:,0]),1e-3)*1.4,4)[:,None]-.5)*unit(v-np.array(at))*np.ptp(v[:,0])*.16;m.mesh((v,f),felt(base))
        area=4*np.pi*(np.ptp(v[:,0])/2)**2;n=int(min(26000,max(200,area*px*px*dense*60/size/size*1.2)));p,q=scatter(v,f,n,rng)
        p=p+q*rng.random((n,1))*size/px*.9;hue=rng.integers(0,len(shades),n);c=np.array([rgb(x) for x in shades])[hue]
        lit=.72+.5*smooth(-1,1,q[:,2:3])+.0;c=np.clip(c*lit*(1+(rng.random((n,1))-.5)*.3),0,1)
        flecks(m,p,q+[0,-.15,.35],outline,size/px*.62*(.7+.6*rng.random(n)),c,rng,cup)
    return m
def trunk(m,tall,wide,color=0x9b6b4b,dark=0x6d4630,bow=.05,arms=()):
    p=spline([(0,0,-.03),(bow*.4,0,tall*.35),(bow,0,tall*.7),(bow*.6,0,tall)],30);r=wide*(1.0+.75*np.exp(-np.linspace(0,1,30)*9))*np.linspace(1,.7,30);m.mesh(tube(p,r,16,False),wood(color,dark,scale=3))
    for z,to,w in arms:q=p[int(z*29)];m.mesh(tube(spline([q,(q+np.array(to))/2+[0,0,.02],to],16),np.linspace(w,w*.5,16),10),wood(color,dark,scale=3))
    return m
def roundtree(px,color=0x7cc077,shades=(0x7cc077,0x92cf83,0x66ab6b,0xa8da8b),size=9.,fruit=None,trunkc=0x9b6b4b,outline=oval):
    m=Model();rng=view.rng;trunk(m,.5,.045,trunkc,arms=[(.7,(-.15,-.02,.56),.022),(.75,(.17,0,.6),.022)])
    crown(m,[((0,0,.78),.27),((-.2,-.02,.64),.19),((.21,-.03,.66),.2),((.03,-.1,.6),.19),((-.09,.03,.93),.17),((.12,.0,.92),.16)],px,color,list(shades),size,outline=outline)
    if fruit:
        for k in range(16):
            at,r=[((0,0,.78),.27),((-.2,-.02,.64),.19),((.21,-.03,.66),.2),((.03,-.1,.6),.19),((-.09,.03,.93),.17)][k%5];d=unit(np.array([rng.normal()*.7,-1,rng.normal()*.6]));m.mesh(ball(np.array(at)+d*r*[1.02,.96,.9],(.026,.026,.026),14),felt(fruit,.6,coat=.3))
    return m
def bush(px,color=0x74b870,shades=(0x74b870,0x8dcb7f,0x5fa268),size=9.,dots=None,outline=oval):
    m=Model();m.lies=True;rng=view.rng;balls=[((-.27,0,.17),.22),((0,-.04,.24),.27),((.27,.02,.18),.22),((.1,-.13,.13),.18),((-.13,-.13,.12),.17)];crown(m,balls,px,color,list(shades),size,outline=outline)
    if dots:
        for k in range(34):
            at,r=balls[k%5];a=rng.random()*np.pi;b=rng.random()*.9;p=np.array(at)+r*1.03*np.array([math.cos(a)*math.cos(b),-math.sin(a)*math.cos(b),math.sin(b)*.9]);c=dots[k%len(dots)]
            n=unit(p-np.array(at)+[0,-.05,.05])
            flecks(m,p[None],n[None],blossom,.05,rgb(c)[None],rng,.4,.2);m.mesh(ball(p+n*.008,(.011,.011,.011),8),felt(0xffc94d))
    return m
def pine(px,color=0x5e9a7c,shades=(0x5e9a7c,0x74b08c,0x4c856e),snow=0,tiers=5,trunkc=0x8a5f47):
    'Layers of drooping needles.'
    m=Model();rng=view.rng;trunk(m,.3,.045,trunkc)
    for k in range(tiers):
        t=k/(tiers-1);r=.34*(1-.72*t);z=.2+.62*t;h=.3*(1-.35*t);seg=60
        wav=lambda a:1+.09*np.cos(a*7+k*1.7)
        prof=[(.02,h),(r*.35,h*.62),(r*.75,h*.22),(r,-.02),(r*.9,-.05),(r*.4,.0),(.02,.03)];v,f=lathe(prof,seg,34);a=np.arctan2(v[:,1],v[:,0]);w=wav(a);v[:,0]*=w;v[:,1]*=w;out_=np.clip(np.hypot(v[:,0],v[:,1])/r,0,1.2)**2;v[:,2]+=(.022*np.sin(a*9+k*2)+.014*np.sin(a*17+k))*out_-.02*out_;v=v+[0,0,z]
        m.mesh((v,f),felt(np.clip(rgb(color)*.5,0,1)));n=int(min(30000,max(300,r*r*px*px*1.6)));p,q=scatter(v,f,n,rng);keep=q[:,2]>-.2;p,q=p[keep],q[keep];out=unit(np.c_[p[:,:2],np.zeros(len(p))])
        c=np.array([rgb(x) for x in shades])[rng.integers(0,len(shades),len(p))]*(1+(rng.random((len(p),1))-.5)*.4)
        if snow:
            top=smooth(.50-.35*snow,.75,noise(p,9,5)+.35*(q[:,2]-.45));c=mix(c,np.repeat(rgb(0xf7fbff)[None],len(p),0),top)
        m.take(hair(p,unit(out*.9+q*.5+rng.normal(size=p.shape)*.25),.05*(.6+.7*rng.random(len(p)))*(1+.5*(p[:,2]-z<.0)),np.clip(c,0,1),fiber(),max(1.2/px,.0022),4,np.array([0,0,-.35]),.3))
    return m

# Buildings
def window(m,at,w,h,frame=0xfff6e6,glow=0xffe2a0,shine=1.2,cross=True,round_=False,side=1):
    x,y,z=at;m.mesh(box(w,.012,h,.006,(x,y,z)),material_glow(glow,shine));t=.018
    if round_:
        a=np.linspace(0,2*np.pi,50);m.mesh(tube(np.c_[x+np.cos(a)*w*.56,np.full(50,y-.008),z+h/2+np.sin(a)*h*.56],t*.8,8,False),felt(frame))
    else:
        for dx in(-1,1):m.mesh(box(t,.03,h+t*1.6,.007,(x+dx*(w/2+t*.2),y-.004,z-t*.8)),felt(frame))
        for dz in(0,1):m.mesh(box(w+t*2.4,.034,t,.007,(x,y-.005,z-t+dz*(h+t))),felt(frame))
    if cross:m.mesh(box(t*.6,.022,h,.004,(x,y-.004,z)),felt(frame));m.mesh(box(w,.022,t*.6,.004,(x,y-.004,z+h/2-t*.3)),felt(frame))
    return m
def material_glow(color,shine):
    key=('glow',color,shine)
    if key not in fabric:m=material(color,.4,glow=shine);fog(m);fabric[key]=m
    return fabric[key]
def shingles(m,a,b,c,color,rows,cols,px,snow=0,much=.13):
    'Round tiles on a slope. `a` is the lower left corner, `b` the lower right, `c` the upper left.'
    rng=view.rng;a,b,c=(np.array(q,float) for q in(a,b,c));w=(b-a)/cols;h=(c-a)/rows;n=unit(np.cross(b-a,c-a));n=n*(1 if n[2]>0 else -1);sv=[];tint=[]
    unitb,fa=ball((0,0,0),(1,1,1),16);wl,hl=np.linalg.norm(w),np.linalg.norm(h);wd,hd=w/wl,h/hl;fs=[];k=0
    for j in range(rows):
        for i in range(-(j%2),cols):
            o=a+w*(i+.5+.5*(j%2))+h*(j+.35)+n*.012;s=(o-a)@wd/np.linalg.norm(b-a)
            if s<-.02 or s>1.02:continue
            q=unitb*np.array([wl*.56,hl*.86,.02]);u=q[:,0:1]*wd+q[:,1:2]*hd+q[:,2:3]*n+n*(.016-.022*(q[:,1:2]/hl))
            sv.append(u+o);fs+=[tuple(x+k for x in f) for f in fa];k+=len(u);tint.append(np.repeat(vary(color,1,rng,much,.03),len(u),0))
    key=('tiles',)
    if key not in fabric:mt=material(0xffffff,1,sheen=.35,tint='tint');bumpy(mt,120,.3);fog(mt);fabric[key]=mt
    return m.mesh((np.vstack(sv),fs),fabric[key],np.vstack(tint))
def arch(w,h,steps=14):
    a=np.linspace(0,np.pi,steps);return np.r_[[(-w/2,0),(w/2,0)],np.c_[np.cos(a)*w/2,h-w/2+np.sin(a)*w/2]]
def cottage(px,wall=0xfff0d8,roof=0xef7f63,door=0x6aa58e,frame=0xfffaf0,glow=0xffd98a,shine=1.1,stone=0xc9b8a6,snow=0,chimney=True,flowers=True):
    m=Model();rng=view.rng;w,d,h=.9,.62,.42;m.mesh(box(w,d,h,.03),felt(wall))
    # Gable ends and beams.
    for s in(-1,1):m.mesh((np.array([(s*w/2-s*.02,-d/2,h-.02),(s*w/2-s*.02,d/2,h-.02),(s*w/2-s*.02,0,h+.34),(s*w/2-s*.06,-d/2,h-.02),(s*w/2-s*.06,d/2,h-.02),(s*w/2-s*.06,0,h+.34)]),[(0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2)]),felt(wall),smooth=False)
    for x in(-w/2+.01,w/2-.01):
        for y in(-d/2+.01,d/2-.01):m.mesh(box(.05,.05,h,.014,(x,y,0)),wood(0xb67f56,0x8a5a3c,scale=3))
    m.mesh(box(w+.03,.045,.045,.012,(0,-d/2,h-.045)),wood(0xb67f56,0x8a5a3c,along='x',scale=3))
    over=.1;low=h-.075;top=h+.37
    for s in(-1,1):
        a=(-w/2-over,s*(d/2+over),low);b=(w/2+over,s*(d/2+over),low);c=(-w/2-over,0,top)
        q=np.array([a,b,(w/2+over,0,top),c]);n=unit(np.cross(q[1]-q[0],q[3]-q[0]))*(-s);n=n*np.sign(n[2]);m.mesh((np.vstack([q-n*.004,q+n*.02]),[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),felt(np.clip(rgb(roof)*.55,0,1)),smooth=False)
        shingles(m,a,b,c,roof,9,15,px)
    m.mesh(tube([(x,0,top+.018) for x in np.linspace(-w/2-over,w/2+over,20)],.034,12),felt(np.clip(rgb(roof)*.9,0,1)))
    if chimney:
        m.mesh(box(.13,.13,.36,.02,(.24,.08,h+.12)),felt(0xd9a184))
        for k in range(5):
            for j in range(2):m.mesh(box(.056,.02,.045,.01,(.21+j*.06+(k%2)*.012,.012,h+.16+k*.058)),felt(np.clip(rgb(0xd28a6c)*(.85+.3*rng.random()),0,1)))
        m.mesh(box(.17,.17,.045,.018,(.24,.08,h+.47)),felt(0xb9775c))
    fy=-d/2
    v,f=slab(arch(.19,.31),.05);m.mesh((v+[-.02,fy-.012,0],f),felt(np.clip(rgb(door)*1.0,0,1)));a=arch(.215,.325);a=np.vstack([a[1:],a[:1]])
    m.mesh(tube(np.c_[a[:,0]-.02,np.full(len(a),fy-.025),a[:,1]],.014,8,False),felt(frame));m.mesh(ball((.045,fy-.05,.15),(.012,.012,.012),12),felt(0xffd36b,.3,coat=.6))
    v,f=slab(np.c_[np.cos(np.linspace(0,2*np.pi,20,endpoint=False))*.035,np.sin(np.linspace(0,2*np.pi,20,endpoint=False))*.035],.02);m.mesh((v+[-.02,fy-.036,.235],f),material_glow(glow,shine))
    for x in(-.29,.27):
        window(m,(x,fy-.006,.15),.15,.17,frame,glow,shine)
        if flowers:
            m.mesh(box(.2,.06,.045,.014,(x,fy-.045,.085)),wood(0xb67f56,0x8a5a3c,along='x',scale=3))
            for k in range(11):
                p=np.array([[x-.09+k*.018,fy-.05-.02*rng.random(),.135+.03*rng.random()]]);flecks(m,p+[[0,.01,-.012]],np.array([[0,-.4,.9]]),oval,.03,vary(green,1,rng),rng);flecks(m,p,np.array([[0,-.7,.6]]),blossom,.02,rgb([0xff8f86,0xfff2d8,0xffc24d][k%3])[None],rng,.4,.2)
    window(m,(w/2+.002,0,.16),.0001,.0001) if 0 else None
    for k in range(9):m.mesh(ball((-.42+k*.105,fy-.02,.022),(.055,.04,.036),16),felt(np.clip(rgb(stone)*(.85+.3*rng.random()),0,1)))
    m.mesh(box(.26,.13,.03,.014,(-.02,fy-.08,-.005)),felt(stone))
    return m.mark('smoke',(.24,.08,h+.52),1.) if chimney else m
def windmill(px,wall=0xfff3dd,cap=0xe9765c,blades=True,frame=0xb67f56):
    m=Model();rng=view.rng;m.mesh(lathe([(.2,0),(.185,.2),(.155,.55),(.135,.8)],48),felt(wall))
    for k in range(20):a=k*2*np.pi/20;m.mesh(ball((math.cos(a)*.198,math.sin(a)*.198,.03+.045*(k%2)),(.04,.04,.03),12),felt(np.clip(rgb(0xc9b8a6)*(.85+.3*rng.random()),0,1)))
    m.mesh(tube([(math.cos(a)*.142,math.sin(a)*.142,.79) for a in np.linspace(0,2*np.pi,40)],.016,8,False),felt(cap));plush(m,lathe([(.15,.8),(.145,.86),(.1,.95),(.03,1.),(.0,1.005)],40),cap,px,1.2,.02)
    v,f=slab(arch(.1,.19),.03);m.mesh((v+[0,-.2,0],f),felt(0x6aa58e));window(m,(0,-.176,.32),.06,.07);window(m,(0,-.157,.55),.05,.06)
    if blades:m.parts+=sails(px).parts
    return m.mark('sails',(0,-.2,.84),.5) if not blades else m
def sails(px,at=(0,-.2,.84),long=.5,cloth=0xfff8ea,frame=0xb67f56):
    m=Model();x,y,z=at
    for k in range(4):
        a=k*np.pi/2+.35;parts=[(box(.02,.02,long,.006),wood(frame,scale=3))]
        parts.append((box(.13,.008,long*.72,.02,(.072,0,long*.24)),felt(cloth)));parts+=[(box(.14,.02,.012,.004,(.072,-.006,long*(.24+.18*j))),wood(frame,scale=3)) for j in range(5)];parts.append((box(.012,.02,long*.72,.004,(.138,-.006,long*.24)),wood(frame,scale=3)))
        for (v,f),mt in parts:m.mesh((turned(v,a,'y')+[x,y,z],f),mt)
    m.mesh(ball((x,y-.01,z),(.035,.03,.035),18),felt(0xe9765c));return m
def fence(points,size,color=0xfff6e6,gap=.2,tall=.42,pointed=True,snow=False,at=None):
    'A fence through picture positions, or through the yard `at`. Every picket stands on the land and the rails follow the slope.'
    rng=view.rng;k=spline([at(*q) if at else hit(*q)[:2] for q in points],240);L=np.r_[0,np.cumsum(np.hypot(*np.diff(k,axis=0).T))];one=size*(at.unit if at else depth(hit(*points[len(points)//2]))/view.f);n=max(1,round(L[-1]/(gap*one)));at=np.linspace(0,L[-1],n+1)
    q=np.stack([np.interp(at,L,k[:,i]) for i in(0,1)],-1);z=view.ground(q[:,0],q[:,1]);d=unit(np.gradient(q,axis=0)) if n>1 else unit(np.repeat((q[-1:]-q[:1]),2,0));side=np.c_[-d[:,1],d[:,0]];m=Model()
    for h in(.13,.29):
        c=np.c_[q+side*.022*one,z+h*one];ends=np.vstack([c[:1]-(c[1:2]-c[:1])*.2,c,c[-1:]+(c[-1:]-c[-2:-1])*.2]);v,f=tube(spline(ends,n*4+8),.021*one,10);m.mesh((v,f),felt(np.clip(rgb(color)*.95,0,1)) if pointed else wood(color,0x7d5a40,scale=2))
    for i in range(n+1):
        v,f=box(.078,.032,tall+.06,.014,(0,0,-.06));top=v[:,2]>tall*.8
        if pointed:v[top,2]+=.06*(1-np.abs(v[top,0])/.039)
        v=turned(turned(v,rng.normal()*.03,'y')*one,math.atan2(d[i,1],d[i,0]),'z')+[q[i,0],q[i,1],z[i]];m.mesh((v,f),felt(np.clip(rgb(color)*(.93+.1*rng.random()),0,1)) if pointed else wood(color,0x7d5a40,scale=4))
        if snow:m.mesh(ball((q[i,0],q[i,1],z[i]+(tall+.015)*one),(.052*one,.036*one,.03*one),14),felt(0xfafdff))
    return m.put((0,0,0))
def signpost(px,color=0xc48d5f):
    m=Model();m.mesh(box(.05,.05,.7,.016),wood(color,scale=3));v,f=slab([(-.2,-.09),(.2,-.09),(.29,0),(.2,.09),(-.2,.09)],.04);m.mesh((turned(v,-.05,'y')+[.04,-.04,.55],f),wood(0xd9a36f,0xb98354,along='x',scale=3))
    for x,z,r in[(-.06,.545,.034)]+[(-.06+.045*math.sin(a),.555+.055*math.cos(a),.0145) for a in(-1.05,-.36,.36,1.05)]:m.mesh(ball((x+.04,-.066,z),(r,.008,r*.86),16),felt(0x7a4d33))
    return m

# Small things
def stone(px,color=0xc3bbb2,seed=0,moss=None):
    v,f=ball((0,0,.16),(.3,.24,.2),40);v=v+unit(v-[0,0,.16])*((noise(v+seed,5,seed)-.5)*.09)[:,None];m=Model();m.lies=True;n=len(v)
    m.mesh((v,f),felt(np.clip(rgb(color)*.85,0,1)));fuzz(m,(v,f),lambda r,q:np.clip(vary(color,len(r),view.rng,.12),0,1),px,1.4,.22)
    if moss:
        # Moss grows on top only.
        up=noise(v,9,seed+2);top=[q for q in f if v[list(q),2].mean()+.16*(up[list(q)].mean()-.5)>.25];fuzz(m,(v,top),moss,px,min(5,.05*px/view.k),.9,wild=.6)
    return m
def ladybug(px,color=0xea4b3c):
    m=Model();m.lies=True;m.mesh(ball((0,0,.16),(.3,.24,.19),32),felt(color,.5,coat=.35));m.mesh(ball((-.27,0,.13),(.12,.13,.11),24),felt(0x352a30,.6))
    m.mesh(tube([(math.cos(a)*.302,0,.16+math.sin(a)*.192) for a in np.linspace(.12,2.75,30)],.007,6),felt(0x352a30))
    for x,y,z,r in[(.1,-.16,.27,.055),(-.1,-.14,.29,.05),(.2,-.1,.24,.04),(0,-.2,.18,.05),(.1,.16,.27,.05),(-.1,.14,.29,.05)]:m.mesh(ball((x,y,z),(r,r*.75,r*.5),14),felt(0x352a30))
    for s in(-1,1):
        m.mesh(tube(spline([(-.33,s*.05,.2),(-.4,s*.08,.29),(-.45,s*.09,.3)],12),.011,8),felt(0x352a30));m.mesh(ball((-.35,s*.055,.165),(.03,.03,.036),12),felt(0xffffff,.3,coat=.6));m.mesh(ball((-.375,s*.055,.165),(.014,.014,.018),10),felt(0x201a1c,.3))
    return m
def snail(px,shell=0xf2a65a,skin=0xe8b88a):
    m=Model();m.lies=True;p=spline([(-.42,0,.05),(-.1,0,.05),(.2,0,.06),(.36,0,.16),(.42,0,.3)],40);m.mesh(tube(p,np.r_[np.linspace(.02,.075,20),np.linspace(.075,.07,20)],16),felt(skin,sheen=.6))
    a=np.linspace(0,4.6*np.pi,170);r=.235*np.exp(-a*.115);sp=np.c_[-.04+np.cos(a+3.6)*r,-.02-(.235-r)*.32,.29+np.sin(a+3.6)*r];m.mesh(tube(sp,np.linspace(.085,.02,170),14),felt(shell,.55,coat=.2));m.mesh(ball((-.04,.03,.29),(.2,.08,.2),28),felt(np.clip(rgb(shell)*.7,0,1)))
    for s in(-1,1):m.mesh(tube(spline([(.43,s*.03,.34),(.46,s*.06,.43),(.47,s*.075,.49)],10),.012,8),felt(skin));m.mesh(ball((.47,s*.078,.505),(.026,.026,.026),12),felt(0x33262a,.3,coat=.7))
    return m
def yarn(px,color=0xff9a8a,loose=True):
    'A ball of wool: one full layer, then bands wound over it in other directions.'
    m=Model();m.lies=True;rng=view.rng;m.mesh(ball((0,0,.3),(.285,.285,.285),40),felt(np.clip(rgb(color)*.7,0,1)));a=np.linspace(0,2*np.pi,80)
    def wind(n,off,big):
        n=unit(np.array(n,float));x=unit(np.cross(n,[.3,.5,.8]));y=np.cross(n,x);r=math.sqrt(max(big**2-off**2,.0004));w=.002*np.sin(a*3+rng.random()*6)
        m.mesh(tube(np.outer(np.cos(a),x)*r+np.outer(np.sin(a),y)*r+n*(off+w)[:,None]+[0,0,.3],.0215,10,False),felt(np.clip(rgb(color)*(.9+.2*rng.random()),0,1)))
    for k in range(15):wind((.55,-.35,.75),(k-7)*.0405,.293)
    for layer,(n,count,shift) in enumerate([((-.8,-.2,.55),7,.0),((.15,-.5,-.85),5,.1),((.95,.25,.1),5,-.12),((-.3,-.75,.6),4,.17)]):
        for k in range(count):wind(np.array(n)+rng.normal(size=3)*.015,shift+(k-(count-1)/2)*.041,.302+layer*.004)
    if loose:
        t=np.linspace(0,1,60);p=np.c_[.2+t*.75,-.2-.1*np.sin(t*7)*t,.02+0*t+.12*np.exp(-t*14)];m.mesh(tube(p,.0205,8),felt(color))
    return m
def basket(px,cloth=0xf2705e,apples=True):
    m=Model();m.lies=True;rng=view.rng
    for k in range(10):
        z=.03+k*.032;r=.265+.03*k/10;a=np.linspace(0,2*np.pi,90);w=.012*np.sin(a*14+(k%2)*np.pi);m.mesh(tube(np.c_[np.cos(a)*(r+w),np.sin(a)*(r+w)*.72,np.full(90,z)],.02,8,False),felt(np.clip(rgb(0xd79a5c)*(.88+.2*rng.random()),0,1)))
    m.mesh(moved(lathe([(.02,.02),(.235,.03),(.285,.38)],40),scale=(1,.72,1)),felt(0x9a6a3c));a=np.linspace(0,np.pi,40);m.mesh(tube(np.c_[np.cos(a)*.31,0*a,.38+np.sin(a)*.32],.022,10),felt(0xc98a4e))
    b=np.linspace(0,2*np.pi,60,endpoint=False);v=[];top=[(.2,.41),(.3,.415),(.35,.37),(.362,.25)]
    for r,z in top:v.append(np.c_[np.cos(b)*(r+.02*np.sin(b*6)),np.sin(b)*(r+.02*np.sin(b*6))*.74,z+.03*np.sin(b*6+1)*(z<.3)])
    v=np.vstack(v);check=((np.floor((v[:,0]+3)*14)+np.floor((v[:,1]+3)*14))%2>0);key=('check',cloth)
    if key not in fabric:
        mt=material(cloth,1,sheen=.35);t=mt.node_tree;ch=t.nodes.new('ShaderNodeTexChecker');ch.inputs['Scale'].default_value=22;ch.inputs[1].default_value=(*rgb(cloth),1);ch.inputs[2].default_value=(*rgb(0xfff8ec),1);co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],ch.inputs[0]);t.links.new(ch.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']);fog(mt);fabric[key]=mt
    m.mesh((v,[q[::-1] for q in grid(4,60)]),fabric[key])
    if apples:
        for x,y,z,c in[(-.12,-.06,.44,0xe8503f),(.1,-.08,.45,0xf0b13e),(0,.05,.49,0xe8503f),(.15,.06,.44,0x9cc65a),(-.14,.07,.44,0xf0b13e)]:m.mesh(ball((x,y,z),(.095,.09,.085),24),felt(c,.45,coat=.4));m.mesh(tube([(x,y,z+.07),(x+.01,y,z+.1),(x+.02,y,z+.12)],.007,6),felt(0x70492f))
    return m
def mushroom(px,cap=0xee6a50,dot=0xfff8ea,stem=0xfff0d9,tall=.55,wide=.36,gills=True,glow=0):
    m=Model();rng=view.rng;bow=.03;m.mesh(lathe([(.11,0),(.1,.06),(.072,tall*.5),(.075,tall*.86)],32),felt(stem,sheen=.6))
    top=[(wide*.98,tall*.78),(wide*1.0,tall*.84),(wide*.86,tall*1.08),(wide*.55,tall*1.3),(wide*.2,tall*1.41),(.001,tall*1.43)];cap_=lathe(top,56);m.mesh(cap_,felt(cap,sheen=.7))
    m.mesh(lathe([(.001,tall*.84),(wide*.5,tall*.82),(wide*.97,tall*.785)],56,30),felt(np.clip(rgb(stem)*.86,0,1)))
    if gills:
        for k in range(40):a=k*2*np.pi/40;m.mesh((turned(np.array([(.07,-.002,tall*.835),(wide*.95,-.003,tall*.783),(wide*.95,.003,tall*.783),(.07,.002,tall*.835),(wide*.6,0,tall*.77)]),a,'z'),[(0,1,4),(3,4,2)]),felt(np.clip(rgb(stem)*.75,0,1)),smooth=False)
    m.mesh(tube([(math.cos(a)*.085,math.sin(a)*.085,tall*.62) for a in np.linspace(0,2*np.pi,30)],.014,8,False),felt(stem))
    for k in range(19):
        # Evenly spread over the dome, smaller towards the brim.
        a=k*2.39996;t=(k+.35)/19;row=int(59-t*47)*56;q=cap_[0][row+int(a/(2*np.pi)*56)%56];r=wide*(.085+.075*((k*.37)%1))*(1.15-.4*t);n=unit(q-np.array([0,0,tall*.75]))
        v,f=ball((0,0,0),(r,r,r*.35),18);z=n;x=unit(np.cross(z,[0,1,.1]));y=np.cross(z,x);m.mesh((v@np.array([x,y,z])+q,f),felt(dot))
    return m

def sheep(px,wool=0xfffaf0,skin=0x6d5a58):
    m=Model();rng=view.rng;body=ball((0,0,.36),(.31,.23,.23),40);v,f=body;m.mesh(body,felt(np.clip(rgb(wool)*.85,0,1)))
    p,n=scatter(v,f,150,rng);w=[ball(q+k*.0,(.062,.062,.062),10) for q,k in zip(p,n)];m.mesh(join(*w),felt(wool,sheen=.6))
    m.mesh(ball((-.31,-.05,.42),(.12,.1,.13),24),felt(skin))
    for q in rng.normal(size=(14,3))*[.05,.05,.02]:m.mesh(ball(np.array([-.3,-.04,.54])+q,(.045,.045,.04),10),felt(wool,sheen=.6))
    for s in(-1,1):
        m.mesh(moved(ball((0,0,0),(.075,.03,.035),14),(-.31+s*.125,-.05,.46),s*.35,'y'),felt(skin));m.mesh(ball((-.31+s*.045,-.146,.44),(.013,.008,.017),10),felt(0xffffff,.4))
        for y in(-.1,.1):m.mesh(tube([(s*.17,y,.24),(s*.17,y,.12),(s*.17,y,.0)],.032,10),felt(skin))
    return m
def can(px,color=0x7fc4c9):
    m=Model();m.mesh(lathe([(.02,.0),(.2,.0),(.215,.03),(.2,.2),(.17,.36),(.175,.39)],48),felt(color,.4,coat=.4));m.mesh(lathe([(.17,.37),(.1,.385),(.0,.38)],40,20),felt(np.clip(rgb(color)*.55,0,1)))
    m.mesh(tube(spline([(.17,0,.1),(.3,0,.2),(.42,0,.42)],20),np.linspace(.042,.028,20),14),felt(color,.4,coat=.4));v,f=lathe([(.03,0),(.05,.03),(.08,.08),(.0,.095)],30,20);m.mesh((turned(v,.75,'y')+[.41,0,.4],f),felt(np.clip(rgb(color)*.9,0,1),.4,coat=.4))
    m.mesh(tube(spline([(-.17,0,.34),(-.36,0,.34),(-.36,0,.14),(-.19,0,.08)],30),.022,12),felt(color,.4,coat=.4));m.mesh(tube(spline([(-.13,0,.38),(-.02,0,.55),(.13,0,.38)],24),.02,12),felt(color,.4,coat=.4))
    for z in(.06,.3):m.mesh(tube([(math.cos(a)*(.213 if z<.1 else .186),math.sin(a)*(.213 if z<.1 else .186),z) for a in np.linspace(0,2*np.pi,50)],.009,8,False),felt(np.clip(rgb(color)*.85,0,1),.4))
    p=np.array([[0,-.21,.185]]);flecks(m,p,np.array([[0,-1,.1]]),blossom,.075,rgb(0xfff6e2)[None],view.rng,.2,.02);m.mesh(ball((0,-.215,.185),(.02,.012,.02),10),felt(0xffb83d));return m
def hive(px,color=0xf3c15f):
    m=Model()
    for k in range(7):
        t=k/6;r=.24*math.sqrt(max(.05,1-(t*.98)**2.2))+.02;m.mesh(tube([(math.cos(a)*r*.86,math.sin(a)*r*.86,.36+k*.066) for a in np.linspace(0,2*np.pi,60)],.047,14,False),felt(np.clip(rgb(color)*(1-.05*(k%2)),0,1)))
    m.mesh(ball((0,0,.52),(.2,.2,.26),30),felt(color));m.mesh(ball((0,-.235,.42),(.055,.03,.05),18),felt(0x5a3a22));m.mesh(box(.62,.42,.05,.016,(0,0,.26)),wood(0xc48d5f,along='x',scale=3))
    for x in(-.24,.24):
        for y in(-.14,.14):m.mesh(box(.045,.045,.28,.012,(x,y,0)),wood(0xb67f56,scale=3))
    return m
def mailbox(px,color=0x7bb8d8):
    m=Model();m.mesh(box(.06,.06,.52,.014),wood(0xc48d5f,scale=3));a=np.linspace(0,np.pi,24);o=np.r_[[(-.12,0),(.12,0)],np.c_[np.cos(a)*.12,.12+np.sin(a)*.12]]
    v,f=slab(o,.4,.2);m.mesh((v+[0,0,.52],f),felt(color));m.mesh(box(.02,.02,.15,.006,(.14,.06,.62)),felt(0xef6a55));m.mesh(box(.02,.09,.06,.006,(.14,.02,.73)),felt(0xef6a55));m.mesh(ball((0,-.215,.67),(.018,.014,.018),10),felt(0xffd36b,.3))
    for x,z,r in[(0,.6,.034)]+[(.05*math.sin(a),.612+.052*math.cos(a),.0145) for a in(-1.05,-.36,.36,1.05)]:m.mesh(ball((x,-.21,z),(r,.008,r*.86),14),felt(0xfff6e6))
    return m
def hay(px):
    m=Model();m.lies=True;v,f=lathe([(.001,-.2),(.24,-.2),(.27,-.17),(.27,.17),(.24,.2),(.001,.2)],56,60);v=turned(v,np.pi/2,'x')+[0,0,.26];s=(v,f);m.mesh(s,felt(0xd9ab55));fuzz(m,s,0xf2cd7c,px,min(9,.09*px/view.k),.3,1.3,wild=.7,much=.25);a=np.linspace(0,5*2*np.pi,240);r=.03+.2*a/a[-1];m.mesh(tube(np.c_[np.cos(a)*r,np.full(240,-.205),.26+np.sin(a)*r],.008,6),felt(0xb98434));return m
def blanket(px,a=0xf2806e,b=0xfff6e6):
    'A checked picnic cloth lying on the grass.'
    m=Model();m.lies=True;n=40;x,y=np.meshgrid(np.linspace(-.6,.6,n),np.linspace(-.45,.45,n));z=.03+.012*np.sin(x*9)*np.cos(y*8)+.01*noise(np.c_[x.ravel(),y.ravel(),0*x.ravel()],9,3).reshape(x.shape);v=np.stack([x,y,z],-1).reshape(-1,3)
    key=('cloth',a,b)
    if key not in fabric:
        mt=material(a,1,sheen=.4);t=mt.node_tree;co=t.nodes.new('ShaderNodeTexCoord');ch=t.nodes.new('ShaderNodeTexChecker');ch.inputs['Scale'].default_value=11;ch.inputs[1].default_value=(*rgb(a),1);ch.inputs[2].default_value=(*rgb(b),1);t.links.new(co.outputs['Object'],ch.inputs[0]);t.links.new(ch.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']);fog(mt);fabric[key]=mt
    m.mesh((v,[q[::-1] for q in grid(n,n,False)]),fabric[key]);e=np.linspace(-.6,.6,46)
    for q in e:
        for sy in(-1,1):m.mesh(tube([(q,sy*.45,.03),(q,sy*.475,.015),(q,sy*.5,.005)],.006,5,False),felt(b))
    return m
def duck(px,color=0xfff6e0):
    m=Model();m.mesh(ball((0,0,.12),(.26,.17,.15),28),felt(color,sheen=.6));m.mesh(ball((-.19,0,.33),(.115,.11,.11),24),felt(color,sheen=.6));m.mesh(ball((-.32,0,.31),(.07,.055,.025),16),felt(0xf5a13c));m.mesh(moved(ball((0,0,0),(.12,.05,.07),16),(.24,0,.2),-.6,'y'),felt(color,sheen=.6))
    for s in(-1,1):m.mesh(ball((-.24,s*.085,.36),(.015,.012,.018),10),felt(0x2a2024,.3));m.mesh(ball((.04,s*.15,.15),(.15,.045,.085),18),felt(np.clip(rgb(color)*.93,0,1)))
    return m

# Cherry lane
pinks=(0xffc3d6,0xffd9e5,0xffaec8,0xffeef3)
def cherry(px,size=8.,shades_=pinks,**more):
    return roundtree(px,0xffb9cf,shades_,size,trunkc=0x8a6258,outline=star(5,.62),**more)
def hexa(m,profile,color,at=0,seg=6,turn=math.pi/6,**more):
    v,f=lathe(profile,seg,smooth=False);return m.mesh((turned(v,turn,'z')+[0,0,at],f),felt(color,**more),smooth=False)
def torii(px,color=0xe8584f,dark=0x5a4a55):
    'A vermilion gate.'
    m=Model();c=felt(color,.8);d=felt(dark,.85)
    for s in(-1,1):m.mesh(tube(spline([(s*.4,0,-.03),(s*.375,0,.45),(s*.35,0,.9)],20),.045,20,False),c);m.mesh(lathe([(0,-.02),(.07,-.02),(.072,.05),(.06,.07),(0,.07)],24,smooth=False),d);v=m.parts[-1]
    m.parts.pop();m.parts.pop(-2)
    for s in(-1,1):f=lathe([(0,-.02),(.07,-.02),(.072,.05),(.06,.07),(0,.07)],24,smooth=False);m.mesh(moved(f,(s*.4,0,0)),d)
    x=np.linspace(-.6,.6,40);rise=.86+.1*(x/.6)**2
    m.mesh(box(1.02,.07,.07,.02,(0,0,.66)),c);m.mesh(box(.1,.06,.16,.02,(0,-.01,.71)),c)
    for z,h,w,mat in[(0,.07,.075,c),(.065,.05,.1,d)]:
        k=len(x);q=np.array([(X,sy*w,Z+z+sz*h) for X,Z in zip(x*(1+z*.6),rise) for sy,sz in((-1,0),(1,0),(1,1),(-1,1))]);f=[(4*i+a,4*i+(a+1)%4,4*i+4+(a+1)%4,4*i+4+a) for i in range(k-1) for a in range(4)]+[(3,2,1,0),(4*k-4,4*k-3,4*k-2,4*k-1)];m.mesh((q,[g[::-1] for g in f]),mat,smooth=False)
    return m
def stonelantern(px,color=0xc9c4bd,glow=0xffd98a,moss=0xa9c08a):
    m=Model();hexa(m,[(0,0),(.21,0),(.21,.05),(.17,.09),(0,.09)],color);m.mesh(lathe([(.085,.08),(.07,.15),(.068,.38),(.09,.46)],30,20),felt(color));hexa(m,[(0,.45),(.12,.45),(.18,.5),(.18,.54),(0,.54)],np.clip(rgb(color)*.94,0,1))
    m.mesh(box(.15,.15,.15,.02,(0,0,.545)),material_glow(glow,1.6))
    for a in range(6):b=a*math.pi/3;m.mesh(moved(box(.028,.028,.16,.008),(math.cos(b)*.115,math.sin(b)*.115,.54)),felt(color))
    hexa(m,[(0,.7),(.13,.695),(.255,.7),(.265,.725),(.17,.785),(.08,.85),(.045,.88),(0,.88)],color);m.mesh(lathe([(.03,.87),(.055,.9),(.05,.94),(.012,.985),(0,.99)],24,24),felt(color))
    rng=view.rng
    for k in range(26):a=rng.random()*6.28;r=.1+.13*rng.random();m.mesh(ball((math.cos(a)*r,math.sin(a)*r,.80-.35*(r-.1)),(.035,.03,.012),10),felt(np.clip(rgb(moss)*(.8+.4*rng.random()),0,1)))
    return m
def paperlantern(px,color=0xff8f80,glow=.55,tall=1.):
    'Hangs from the origin.'
    m=Model();t=np.linspace(-1,1,70);p=[(.17*math.sqrt(max(0,1-(x*.93)**2))*(1+.035*abs(math.sin(x*22))),-.27+x*.17*tall) for x in t];key=('paper',color,glow)
    if key not in fabric:mt=material(color,.8,glow=glow);fog(mt);fabric[key]=mt
    m.mesh(lathe(p,40,smooth=False),fabric[key])
    for z in(-.27+.17*tall,-.27-.17*tall):m.mesh(lathe([(0,z-.018),(.065,z-.018),(.065,z+.018),(0,z+.018)],30,smooth=False),felt(0x4a3338))
    m.mesh(tube([(0,0,0),(0,0,-.05),(0,0,-.09)],.006,6),felt(0x4a3338))
    for k in range(9):a=k*.7;m.mesh(tube([(math.cos(a)*.012,math.sin(a)*.012,-.27-.17*tall),(math.cos(a)*.016,math.sin(a)*.016,-.52),(math.cos(a)*.02,math.sin(a)*.02,-.6)],.005,5),felt(0xffd36b))
    return m
def bridge(px,color=0xe2574c,deck=0xd9a878,long=1.,wide=.36,high=.2):
    m=Model();f=lambda x:high*math.cos(math.pi*x/long)
    n=22
    for k in range(n):
        x=(k+.5)/n*long-long/2;s=math.atan(-high*math.pi/long*math.sin(math.pi*x/long));v,q=box(long/n*.93,wide,.022,.007);m.mesh((turned(v,-s,'y')+[x,0,f(x)],q),wood(deck,0xb07f52,along='y',scale=4))
    xs=np.linspace(-long/2,long/2,40)
    for s in(-1,1):
        y=s*(wide/2+.005);m.mesh(tube([(x,y,f(x)+.005) for x in xs],.026,10),felt(color));m.mesh(tube([(x*1.03,y,f(x)+.2) for x in xs],.02,10),felt(color));m.mesh(tube([(x,y,f(x)+.11) for x in xs],.011,8),felt(color))
        for k in range(6):
            x=(k/5-.5)*long*.98;m.mesh(moved(box(.034,.034,.25,.009),(x,y,f(x)-.02)),felt(color));m.mesh(ball((x,y,f(x)+.25),(.026,.026,.034),14),felt(0xffd36b,.4,coat=.3))
    return m
def wagasa(px,color=0xe8584f,ring=0xfff1e2,lean=1.05,turn_=.5):
    'An open paper umbrella resting on the ground.'
    m=Model();m.lies=True;n=32;r=np.linspace(0,1,24);u=np.linspace(0,2*np.pi,n*4,endpoint=False);rr=1+.0*u;z=.17*(1-r**1.15);fold=.012*np.abs(np.sin(u*n/2));v=np.stack([np.outer(r*.46,np.cos(u)),np.outer(r*.46,np.sin(u)),z[:,None]-r[:,None]*fold[None]],-1).reshape(-1,3)
    t=np.repeat(r,n*4);c=np.repeat(rgb(color)[None],len(v),0);c=mix(c,np.repeat(rgb(ring)[None],len(v),0),(smooth(.58,.6,t)*(1-smooth(.72,.74,t)))*1.);c=mix(c,np.repeat(rgb(0x7c3a36)[None],len(v),0),1-smooth(.06,.09,t))
    key='umbrella'
    if key not in fabric:mt=material(0xffffff,.8,sheen=.3,tint='tint');fog(mt);fabric[key]=mt
    def put(p):q=turned(turned(p,lean,'x'),turn_,'z');return q
    low=put(v)[:,2].min();up=np.array([0,0,-low+.0]);m.mesh((put(v)+up,[q[::-1] for q in grid(24,n*4)]),fabric[key],c);m.mesh((put(np.array(tube([(0,0,.21),(0,0,0),(0,0,-.5)],.014,10)[0]))+up,tube([(0,0,.21),(0,0,0),(0,0,-.5)],.014,10)[1]),wood(0xb67f56));return m
def teabench(px,cloth=0xe2574c):
    m=Model();m.mesh(box(.9,.34,.045,.015,(0,0,.24)),wood(0xc48d5f,along='x',scale=3));m.mesh(box(.8,.37,.02,.009,(0,0,.283)),felt(cloth,sheen=.6));m.mesh(box(.8,.012,.1,.006,(0,-.182,.2)),felt(cloth,sheen=.6))
    for x in(-.38,.38):
        for y in(-.12,.12):m.mesh(box(.05,.05,.25,.012,(x,y,0)),wood(0xb67f56,scale=3))
    m.mesh(moved(lathe([(0,0),(.075,.0),(.105,.05),(.09,.11),(.05,.135),(.0,.14)],36,40),(.16,.0,.3)),felt(0x7fa89a,.35,coat=.5));m.mesh(ball((.16,0,.45),(.018,.018,.018),12),felt(0x7fa89a,.35,coat=.5));m.mesh(tube(spline([(.25,0,.36),(.3,0,.38),(.32,0,.43)],10),np.linspace(.02,.012,10),10),felt(0x7fa89a,.35,coat=.5));a=np.linspace(.25,np.pi-.25,20);m.mesh(tube(np.c_[.16+np.cos(a)*.085,0*a,.41+np.sin(a)*.11],.008,8),felt(0x8a5a3c))
    for x in(-.02,-.13):m.mesh(moved(lathe([(0,0),(.03,0),(.042,.055),(.036,.055),(.028,.02),(0,.02)],24,30),(x,-.06,.3)),felt(0xfff3e2,.4,coat=.4))
    m.mesh(moved(lathe([(0,0),(.1,0),(.13,.02),(.0,.014)],36,20),(-.29,0,.3)),felt(0xfff3e2,.4,coat=.4))
    for j,y in enumerate((-.045,.03)):
        m.mesh(tube([(-.42,y,.345),(-.3,y,.345),(-.16,y,.345)],.006,6),wood(0xd9a878))
        for k,c in enumerate((0xffb3c4,0xfff6ea,0xa9cf8a)):m.mesh(ball((-.36+k*.065,y,.35),(.036,.036,.034),18),felt(c,sheen=.5))
    return m.mark('steam',(.33,0,.45),1.)
def luckycat(px,coat=0xfffaf0):
    m=Model();c=felt(coat,sheen=.6);m.mesh(ball((0,0,.26),(.23,.2,.27),32),c);m.mesh(ball((0,-.02,.62),(.25,.21,.21),36),c)
    for s in(-1,1):
        v,f=ball((0,0,0),(.08,.05,.11),24,lambda p:p*np.c_[1-.6*np.clip(p[:,2],0,1),np.ones(len(p)),np.ones(len(p))]);m.mesh((turned(v,s*.4,'y')+[s*.155,0,.8],f),c);m.mesh((turned(v*[.55,.6,.6],s*.4,'y')+[s*.155,-.028,.795],f),felt(0xff9d94));m.mesh(ball((s*.11,-.16,.03),(.09,.09,.055),20),c)
        m.mesh(tube(spline([(s*.13,-.196,.625),(s*.095,-.214,.65),(s*.06,-.222,.625)],14),.0085,8),felt(0x4a3338));m.mesh(ball((s*.16,-.178,.565),(.036,.012,.022),12),felt(0xffaaa0))
        m.mesh(tube(spline([(0,-.226,.575),(s*.02,-.224,.555),(s*.045,-.216,.565)],10),.006,6),felt(0x4a3338))
    m.mesh(tube(spline([(.17,-.06,.3),(.27,-.1,.42),(.28,-.13,.6)],16),np.linspace(.07,.062,16),16),c);m.mesh(ball((.28,-.14,.63),(.075,.065,.07),20),c)
    m.mesh(tube([(math.cos(a)*.17,-.01+math.sin(a)*.165,.45) for a in np.linspace(0,2*np.pi,40)],.024,10,False),felt(0xe8584f));m.mesh(ball((0,-.19,.43),(.04,.04,.04),18),felt(0xffc93d,.25,coat=.8,metal=.4));m.mesh(ball((0,-.235,.585),(.014,.008,.01),10),felt(0xff7d7d))
    v,f=slab(np.c_[np.cos(np.linspace(0,2*np.pi,30,endpoint=False))*.09,np.sin(np.linspace(0,2*np.pi,30,endpoint=False))*.12],.03);m.mesh((v+[-.08,-.215,.25],f),felt(0xffc93d,.3,coat=.6,metal=.3));m.mesh(box(.02,.012,.1,.004,(-.08,-.236,.2)),felt(0xc98a1e));return m
def pagoda(px,wall=0xfff1e0,roof=0x7f8fb0,trim=0xe2574c,tiers=3):
    m=Model();z=.05;m.mesh(box(.62,.62,.06,.02),felt(0xc9c0b6))
    for k in range(tiers):
        w=.42*(1-.17*k);h=.2*(1-.06*k);m.mesh(box(w,w,h,.012,(0,0,z)),felt(wall))
        for x in np.linspace(-w/2+.015,w/2-.015,4):m.mesh(box(.02,.02,h,.005,(x,-w/2-.004,z)),felt(trim))
        for x in(-w/3,0,w/3):m.mesh(box(w*.2,.01,h*.5,.004,(x,-w/2-.003,z+h*.24)),material_glow(0xffdf9a,1.1))
        z+=h;n=48;r=np.linspace(1,.0,16);a=np.linspace(0,2*np.pi,n,endpoint=False);sq=1/np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a)));sq=sq*.93+.07;W=w*.5+.17*(1-.12*k);corner=(sq-1)/.4
        v=np.stack([np.outer(r,np.cos(a)*sq)*W,np.outer(r,np.sin(a)*sq)*W,z+.0+(1-r[:,None])**1.35*.15+corner[None]*.05*r[:,None]**3],-1).reshape(-1,3);m.mesh((v,[q[::-1] for q in grid(16,n)][::1]),felt(roof));m.mesh((v-[0,0,.018],grid(16,n)),felt(trim));z+=.075
    m.mesh(tube([(0,0,z),(0,0,z+.1),(0,0,z+.26)],np.linspace(.016,.006,3),10,False),felt(0xffc93d,.3,coat=.5))
    for k in range(4):m.mesh(lathe([(0,z+.1+k*.035),(.035-.005*k,z+.105+k*.035),(0,z+.115+k*.035)],20,smooth=False),felt(0xffc93d,.3,coat=.5))
    return m
def branch(px,seed=1,long=1.,shades_=pinks,wood_=0x8a6258,size=11.,thick=.028):
    'A flowering branch that reaches out to the left from the origin.'
    m=Model();rng=np.random.default_rng(seed);main=spline([(0.05,0,.06),(-.3,0,.03),(-.62,0,-.04),(-.95*long,0,-.02)],50);m.mesh(tube(main,np.linspace(thick,.007,50),10),wood(wood_,0x5d4038,along='x',scale=4));p=[]
    for k in range(9):
        i=6+k*5;q=main[min(i,49)];s=1 if k%2 else -1;e=q+np.array([-.16-.06*rng.random(),(rng.random()-.5)*.2,s*(.07+.1*rng.random())]);w=spline([q,(q+e)/2+[0,0,s*.02],e],14);m.mesh(tube(w,np.linspace(.011,.004,14),8),wood(wood_,0x5d4038,along='x',scale=4));p+=[w[j] for j in range(4,14)]
    p+=[main[j] for j in range(14,50)];p=np.array(p);n=520;c=p[rng.integers(0,len(p),n)]+rng.normal(size=(n,3))*[.045,.05,.04];tint=np.array([rgb(x) for x in shades_])[rng.integers(0,len(shades_),n)]*(1+(rng.random((n,1))-.5)*.12)
    flecks(m,c,unit(rng.normal(size=(n,3))*.7+[0,-1,.2]),blossom,size/px*(.75+.6*rng.random(n)),np.clip(tint,0,1),rng,.3,.45);d=c[:260]+[0,-.004,0];m.mesh(join(*[ball(q+[0,-.012,0],(size/px*.2,)*3,8) for q in d]),felt(0xff8fb0));return m
def mountain(px,color=0xaebfe0,snow=0xffffff):
    m=Model();v,f=lathe([(.62,0),(.5,.06),(.34,.2),(.2,.38),(.1,.5),(.07,.53),(0,.52)],120,90);v[:,2]+=(noise(v,7,3)-.5)*.05*(v[:,2]>.02);a=np.arctan2(v[:,1],v[:,0]);edge=.33+.05*np.sin(a*9)+.04*np.sin(a*17+1);c=mix(np.repeat(rgb(color)[None],len(v),0),np.repeat(rgb(snow)[None],len(v),0),smooth(-.01,.03,v[:,2]-edge));key='mount'
    if key not in fabric:mt=material(0xffffff,1,tint='tint');fog(mt);fabric[key]=mt
    return m.mesh((v,f),fabric[key],c)

# The lagoon
def lighthouse(px,wall=0xfffaf0,band=0xee6a55,glow=0xffe9a8,shine=2.):
    m=Model();rng=view.rng;prof=lambda z:.17-.075*(z/.95)**.8;zs=np.linspace(0,.95,60);v,f=lathe([(prof(z),z) for z in zs],56,smooth=False);c=np.where((((v[:,2]/.95*5).astype(int)%2)==1)[:,None],rgb(band),rgb(wall));key='banded'
    if key not in fabric:mt=material(0xffffff,.9,sheen=.3,tint='tint');bumpy(mt,120,.2);fog(mt);fabric[key]=mt
    m.mesh((v,f),fabric[key],c);m.mesh(lathe([(0,.95),(.15,.95),(.155,.975),(.15,.99),(0,.99)],48,smooth=False),felt(band))
    for k in range(14):a=k*2*np.pi/14;m.mesh(tube([(math.cos(a)*.142,math.sin(a)*.142,.98),(math.cos(a)*.142,math.sin(a)*.142,1.03),(math.cos(a)*.142,math.sin(a)*.142,1.07)],.005,6),felt(wall))
    m.mesh(tube([(math.cos(a)*.142,math.sin(a)*.142,1.07) for a in np.linspace(0,2*np.pi,40)],.007,6,False),felt(wall));m.mesh(lathe([(0,.99),(.07,.99),(.07,1.13),(0,1.13)],30,smooth=False),material_glow(glow,shine))
    for k in range(8):a=k*np.pi/4;m.mesh(box(.012,.012,.15,.003,(math.cos(a)*.078,math.sin(a)*.078,.985)),felt(0x4a5a6e))
    m.mesh(lathe([(.115,1.13),(.1,1.155),(.05,1.22),(.012,1.25),(0,1.25)],40,40),felt(band));m.mesh(ball((0,0,1.27),(.02,.02,.03),14),felt(0xffc93d,.3,coat=.5));v,f=slab(arch(.1,.18),.03);m.mesh((v+[0,-.168,0],f),felt(0x4f8fc0))
    for z in(.36,.62):v,f=slab(arch(.05,.085),.02);m.mesh((v+[0,-prof(z+.04)-.0,z],f),felt(0x4a5a6e))
    for k in range(18):a=k*.7;r=.17+.1*rng.random();m.mesh(ball((math.cos(a)*r,math.sin(a)*r*.8,.01),(.06,.055,.045+.03*rng.random()),12),felt(np.clip(rgb(0xb9b4ae)*(.8+.35*rng.random()),0,1)))
    return m.mark('beam',(0,0,1.06),.14)
def palm(px,lean=.35,leafc=0x7cc58a):
    m=Model();rng=view.rng;p=spline([(0,0,-.03),(lean*.2,0,.3),(lean*.6,0,.62),(lean,0,.88)],50);m.mesh(tube(p,np.linspace(.05,.03,50)*(1+.09*(np.arange(50)%4==0)),14,False),wood(0xc79a6b,0x9d7248,scale=3));top=p[-1]
    for k in range(11):
        a=k*2.4;rise=.75-.09*k;q=spline([(0,0,0),(.16,0,.13*rise+.05),(.32,0,.05*rise),(.47,0,-.12+.05*rise)],40);col=np.clip(rgb(leafc)*(.82+.36*rng.random()),0,1);parts=[]
        parts.append(tube(q,np.linspace(.009,.003,40),6))
        for i in range(3,39):
            for s in(-1,1):
                L=.13*math.sin(np.pi*min(1,(i+4)/44))**.7;d=unit(np.array([.75,s*1.,-.42]));e=np.array([.1,0,0]);o=q[i];w=.0085;parts.append((np.array([o-e*w*8,o+e*w*8,o+d*L*.6+e*w*7,o+d*L+[0,0,-.02],o+d*L*.6-e*w*7]),[(0,1,2,4),(4,2,3)]))
        v,f=join(*parts);m.mesh((turned(v,a,'z')+top,f),felt(col),smooth=False)
    for k in range(3):a=k*2.1+.4;m.mesh(ball(top+[math.cos(a)*.045,math.sin(a)*.045-.02,-.035],(.036,.036,.04),16),felt(0x8a5a3c,.8))
    return m
def beachumbrella(px,colors=(0xff8f80,0xfff8ea),tilt=.38):
    m=Model();n=8;r=np.linspace(0,1,22);u=np.linspace(0,2*np.pi,n*10,endpoint=False);sag=1-.05*(1-np.abs(((u*n/(2*np.pi))%1)*2-1)**2);v=np.stack([np.outer(np.sin(r*1.25)/np.sin(1.25)*.5,np.cos(u)*sag),np.outer(np.sin(r*1.25)/np.sin(1.25)*.5,np.sin(u)*sag),np.repeat((.26*np.cos(r*1.25)/1.-.08)[:,None],len(u),1)],-1).reshape(-1,3);c=np.tile(np.where(((u*n/(2*np.pi)).astype(int)%2)[:,None],rgb(colors[0]),rgb(colors[1])),(22,1));key='umbrella'
    if key not in fabric:mt=material(0xffffff,.8,sheen=.3,tint='tint');fog(mt);fabric[key]=mt
    go=lambda q:turned(np.asarray(q),tilt,'y')+[math.sin(tilt)*.78,0,math.cos(tilt)*.78]
    m.mesh((go(v),[q[::-1] for q in grid(22,n*10)]),fabric[key],c);m.mesh(ball(go([[0,0,.19]])[0],(.022,.022,.03),12),felt(colors[0]));t,f=tube([(0,0,.18),(0,0,-.3),(0,0,-.88)],.014,10);m.mesh((go(t),f),felt(0xfff8ea));return m
def bucket(px,color=0xff8f80,sand=True):
    m=Model();m.mesh(lathe([(0,0),(.13,0),(.17,.24),(.18,.245),(.18,.265),(.165,.265),(.155,.2),(0,.2)],44,smooth=False),felt(color,.45,coat=.3));m.mesh(tube([(math.cos(a)*.155,math.sin(a)*.155,.13) for a in np.linspace(0,2*np.pi,40)],.012,8,False),felt(0xfff8ea,.45))
    if sand:m.mesh(ball((0,0,.22),(.15,.15,.09),24),felt(0xf6dba6))
    a=np.linspace(0,np.pi,30);v,f=tube(np.c_[np.cos(a)*.178,0*a,.25+np.sin(a)*.17],.009,8);m.mesh((turned(v-[0,0,.25],-.5,'x')+[0,0,.25],f),felt(0xfff8ea));v,f=join(tube([(0,0,0),(0,0,.12),(0,0,.24)],.013,10),box(.09,.018,.13,.02,(0,0,-.12)),box(.075,.03,.025,.01,(0,0,.23)));m.mesh((turned(v,-.55,'y')+[-.27,-.06,.1],f),felt(0x62bfd0,.45,coat=.3));return m
def sandcastle(px,color=0xf6dba6):
    m=Model();m.lies=True;c=felt(color);dark=felt(0xc79f62)
    m.mesh(box(.62,.46,.18,.04),c)
    for x,y,r,h in[(-.27,-.18,.1,.34),(.27,-.18,.1,.34),(0,.05,.13,.5),(-.27,.18,.09,.32),(.27,.18,.09,.32)]:
        m.mesh(moved(lathe([(r*1.12,0),(r,h*.5),(r*.95,h),(0,h)],36,smooth=False),(x,y,0)),c)
        for k in range(8):a=k*np.pi/4;m.mesh(box(.045,.045,.05,.012,(x+math.cos(a)*r*.82,y+math.sin(a)*r*.82,h-.005)),c)
    m.parts=[p for p in m.parts]
    v,f=slab(arch(.12,.15),.03);m.mesh((v+[0,-.235,0],f),dark)
    for k in range(9):m.mesh(ball((-.24+k*.06,-.235,.165),(.022,.012,.02),10),felt([0xffb3a6,0xfff8ea,0x9fd8dc][k%3]))
    m.mesh(tube([(0,.05,.48),(0,.05,.6),(0,.05,.74)],.008,6),felt(0xb67f56));v,f=slab([(0,.63),(0,.74),(.15,.685)],.012);m.mesh((v+[0,.05,0],f),felt(0xee6a55));return m
def beachball(px,colors=(0xff8f80,0xfff8ea,0x7fd0dc,0xfff8ea,0xffd36b,0xfff8ea)):
    v,f=ball((0,0,0),(.3,.3,.3),72);u=np.arctan2(v[:,1],v[:,0])%(2*np.pi);c=np.array([rgb(x) for x in colors])[(u/(2*np.pi)*6).astype(int)%6];cap=np.abs(v[:,2])>.285;c[cap]=rgb(0xfff8ea);v=turned(turned(v,.6,'x'),.5,'y')+[0,0,.3];key='shiny'
    if key not in fabric:mt=material(0xffffff,.35,coat=.4,tint='tint');fog(mt);fabric[key]=mt
    return Model().mesh((v,f),fabric[key],c)
def scallop(px,color=0xffb9a4,up=.95):
    'A fan-shaped shell leaning back.'
    m=Model();m.lies=True;a=np.linspace(-1.18,1.18,90);r=np.linspace(.03,1,26);rib=1+.035*np.cos(a*19);v=np.stack([np.outer(r,np.sin(a)*rib)*.3,np.repeat((-.1*np.sin(np.pi*r*.62))[:,None],90,1)-np.outer(r**1.2,.016*np.cos(a*19)),np.outer(r,np.cos(a)*rib)*.34],-1).reshape(-1,3);c=mix(np.repeat(rgb(0xfff3e6)[None],len(v),0),np.repeat(rgb(color)[None],len(v),0),np.repeat(.35+.65*(np.sin(r*13)*.5+.5),90));key='shiny'
    if key not in fabric:mt=material(0xffffff,.35,coat=.4,tint='tint');fog(mt);fabric[key]=mt
    g=[q for q in grid(26,90,False)];v=turned(v,up-1.2,'x')+[0,0,.015];m.mesh((v,g),fabric[key],c);m.mesh((v+[0,.012,0],[q[::-1] for q in g]),fabric[key],c);m.mesh(box(.13,.05,.05,.015,(0,0,-.005)),felt(color));return m
def starfish(px,color=0xff9a76,dots=0xffe6cf,flat_=True):
    m=Model();m.lies=True
    def arm(p):
        a=np.arctan2(p[:,1],p[:,0]);k=.62+.38*np.cos(a*5)*np.clip(1-np.abs(p[:,2]),0,1)**.4;q=p*np.c_[k,k,np.ones(len(p))];return q
    s=ball((0,0,.05),(.33,.33,.07),80,arm);m.mesh(s,felt(color,sheen=.5))
    for k in range(5):
        a=k*2*np.pi/5
        for j in range(5):r=.05+j*.052;m.mesh(ball((math.cos(a)*r,math.sin(a)*r,.112-.055*(r/.33)**1.6),(.017-.0018*j,)*3,10),felt(dots))
    return m
def crab(px,color=0xf2705e):
    m=Model();m.mesh(ball((0,0,.17),(.25,.18,.13),32),felt(color,.6,coat=.3))
    for s in(-1,1):
        m.mesh(tube([(s*.08,-.12,.26),(s*.085,-.13,.33),(s*.09,-.135,.37)],.011,8),felt(color));m.mesh(ball((s*.09,-.14,.39),(.038,.038,.04),16),felt(0xffffff,.4));m.mesh(ball((s*.086,-.17,.39),(.02,.012,.024),12),felt(0x2a2024,.3))
        m.mesh(tube(spline([(s*.2,-.06,.19),(s*.33,-.12,.22),(s*.36,-.15,.32)],14),.025,10),felt(color));m.mesh(ball((s*.36,-.16,.38),(.075,.05,.075),20),felt(color,.6,coat=.3));m.mesh(moved(box(.022,.12,.08,.005),(s*.36,-.17,.4),s*.3,'y'),felt(0xfff3e6))
        for k in range(3):m.mesh(tube(spline([(s*.2,.02+k*.05,.13),(s*(.32+.02*k),.04+k*.06,.15),(s*(.38+.02*k),.05+k*.07,.01)],12),np.linspace(.018,.009,12),8),felt(color))
    m.mesh(tube(spline([(-.05,-.178,.16),(0,-.187,.145),(.05,-.178,.16)],10),.007,6),felt(0x7c2f2a));return m
def sailboat(px,hull=0xee6a55,sail=0xfffaf0,flag=0xffc93d):
    m=Model();n=40;t=np.linspace(-1,1,n);sec=np.linspace(-np.pi/2,np.pi/2,16);w=.13*np.sqrt(np.clip(1-np.abs(t)**2.6,0,1))+.004;z0=.1+.05*t**2
    v=np.stack([np.repeat(t[:,None]*.42,16,1)*(1-.16*(1-np.abs(np.sin(sec))[None])),np.outer(w,np.sin(sec)),z0[:,None]-np.outer(.14*np.sqrt(np.clip(1-np.abs(t)**3,0,1)),np.cos(sec))],-1).reshape(-1,3)
    m.mesh((v,[q for q in grid(n,16,False)]),felt(hull,.5,coat=.3));m.mesh((v*[.985,.9,1]+[0,0,.004],[q[::-1] for q in grid(n,16,False)]),wood(0xd9a878,0xb98354,along='x'))
    for s in(-1,1):m.mesh(tube(np.c_[t*.42,s*w,z0],.012,8),felt(0xfff3e2))
    m.mesh(tube([(0,0,.0),(0,0,.5),(0,0,.98)],.013,10),wood(0xb67f56));k=np.linspace(0,1,14)
    def cloth(a,b,c,color,bulge):
        i,j=np.meshgrid(k,k);p=np.array(a)*(1-j[...,None])+(np.array(b)*(1-i[...,None])+np.array(c)*i[...,None])*j[...,None];p[...,1]-=bulge*np.sin(np.pi*i)*np.sin(np.pi*j*.8);p=p.reshape(-1,3);g=grid(14,14,False);m.mesh((p,g),felt(color));m.mesh((p+[0,.006,0],[q[::-1] for q in g]),felt(color))
    cloth((.025,0,.95),(.025,0,.2),(.4,0,.2),sail,.06);cloth((-.025,0,.86),(-.33,0,.2),(-.025,0,.2),np.clip(rgb(hull)*.6+.4,0,1),.05);v,f=slab([(0,.97),(0,1.05),(.13,1.01)],.01);m.mesh((v,f),felt(flag));return m
def coral(px,color=0xff9f94):
    m=Model();rng=view.rng
    def grow(p,d,L,r,k):
        e=p+d*L;m.mesh(tube(spline([p,(p+e)/2+rng.normal(size=3)*.012,e],8),np.linspace(r,r*.8,8),10),felt(color));m.mesh(ball(e,(r*.95,)*3,10),felt(np.clip(rgb(color)*1.25,0,1)))
        if k:
            for s in(-1,1):grow(e,unit(d+np.array([s*.55,rng.normal()*.35,.12])),L*.74,r*.8,k-1)
    for a in(-.5,.1,.6):grow(np.array([a*.12,0,0]),unit(np.array([a,0,1.])),.15,.034,3)
    return m
def pinwheel(px,colors=(0xff8f80,0xffd36b,0x7fd0dc,0xb79bea),tall=.62):
    m=Model();m.mesh(tube([(0,.02,0),(0,.02,tall/2),(0,.02,tall)],.014,10),felt(0xfff8ea))
    for k in range(4):
        a=k*np.pi/2+.3;p=np.array([(0,0,0),(.26,-.0,.02),(.24,-.02,.2),(.1,-.055,.14)]);q=np.array([(0,-.05,0),(.02,-.052,.03)]);v=np.vstack([p,q]);v=turned(v,-a,'y')+[0,-.01,tall];m.mesh((v,[(0,1,2,3),(3,2,1,0),(0,3,5),(5,3,0),(3,4,5),(5,4,3)]),felt(colors[k]),smooth=False)
    m.mesh(ball((0,-.065,tall),(.03,.02,.03),14),felt(0xfff8ea));return m

# The grove
def bigtree(px,color=0xa27a5c,dark=0x6b4b38,moss=0x9ccc7a,tall=2.6,wide=.17,seed=1,roots=True):
    'The lower part of a very old tree, with roots and moss.'
    m=Model();rng=np.random.default_rng(seed);n=70;u=np.linspace(0,2*np.pi,72,endpoint=False);z=np.linspace(-.05,tall,n);r=wide*(1+1.1*np.exp(-np.clip(z,0,9)*6)+.12*np.sin(z*2+seed))
    lob=1+(.32*np.exp(-np.clip(z,0,9)*4))[:,None]*np.cos(u*5+seed)[None]+.05*np.cos(u*9+z[:,None]*2)+.03*np.cos(u*17+z[:,None]*3);bow=.05*np.sin(z*1.4+seed)
    v=np.stack([bow[:,None]+r[:,None]*lob*np.cos(u),r[:,None]*lob*np.sin(u),np.repeat(z[:,None],72,1)],-1).reshape(-1,3);f=[q[::-1] for q in grid(n,72)];m.mesh((v,f),wood(color,dark,scale=2.2))
    p,q=scatter(v,f,int(min(26000,max(300,px*px*.5))),rng);side=noise(p*[1,1,.6],4,seed)+.35*smooth(.7,0,p[:,2])+.12*q[:,0];keep=side>.66;p,q=p[keep],q[keep]
    if len(p):m.take(hair(p,unit(q+[0,-.1,.5]+rng.normal(size=p.shape)*.4),min(5*view.k/px,.03)*(.6+.8*rng.random(len(p))),vary(moss,len(p),rng,.2,.03),fiber(),1.3*view.k/px,4,np.array([0,0,-.2]),.35))
    return m
def foliage(px,shades_=(0xa9d88c,0xbfe39f,0x95cc80),size=9.,seed=1):
    'Leaves of tall trees, seen from below. Hangs around the origin.'
    m=Model();rng=np.random.default_rng(seed);return crown(m,[((rng.normal()*.22,rng.normal()*.1,rng.normal()*.07),(.2+.1*rng.random(),.2,.13+.05*rng.random())) for _ in range(6)],px,shades_[0],list(shades_),size)
def fern(px,color=0x86c27a,fronds=9,long=.55):
    m=Model();rng=view.rng
    for k in range(fronds):
        a=k*2*np.pi/fronds+rng.normal()*.15;L=long*(.8+.4*rng.random());q=spline([(0,0,0),(L*.35,0,L*.62),(L*.8,0,L*.75),(L*1.08,0,L*.5)],30);col=np.clip(rgb(color)*(.82+.36*rng.random()),0,1);parts=[tube(q,np.linspace(.008,.003,30),5)]
        for i in range(3,30):
            w=.15*long/.55*math.sin(np.pi*(i-1)/31)**.8;d=unit(q[min(i+1,29)]-q[i-1])
            for s in(-1,1):e=unit(np.array([.35*d[0],s,.35*d[2]-.12]));o=q[i];parts.append((np.array([o,o+e*w*.45+d*.014,o+e*w,o+e*w*.45-d*.012]),[(0,1,2,3)]))
        v,f=join(*parts);m.mesh((turned(v,a,'z'),f),felt(col),smooth=False)
    return m
def mushroomhouse(px,cap=0xee6a50,wall=0xfff0d9,glow=0xffd98a,door=0x9a6a45,wide=.55):
    m=Model();rng=view.rng;m.mesh(lathe([(.34,0),(.33,.08),(.27,.3),(.25,.5),(.26,.62)],56),felt(wall))
    top=[(wide*.96,.5),(wide,.55),(wide*.93,.72),(wide*.68,.94),(wide*.34,1.08),(.001,1.12)];c=lathe(top,72,70);m.mesh(c,felt(cap,sheen=.7));m.mesh(lathe([(.001,.6),(wide*.55,.56),(wide*.95,.505)],72,30),felt(np.clip(rgb(wall)*.88,0,1)))
    for k in range(64):a=k*2*np.pi/64;m.mesh((turned(np.array([(.24,-.002,.595),(wide*.94,-.004,.506),(wide*.94,.004,.506),(.24,.002,.595),(wide*.6,0,.53)]),a,'z'),[(0,1,4),(3,4,2)]),felt(np.clip(rgb(wall)*.72,0,1)),smooth=False)
    for k in range(24):
        a=k*2.39996;t=(k+.4)/24;row=int(68-t*54)*72;q=c[0][row+int(a/(2*np.pi)*72)%72];r=.028+.034*((k*.37)%1);n=unit(q-np.array([0,0,.45]));v,f=ball((0,0,0),(r,r,r*.35),16);x=unit(np.cross(n,[0,1,.1]));y=np.cross(n,x);m.mesh((v@np.array([x,y,n])+q,f),felt(0xfff8ea))
    v,f=slab(arch(.19,.3),.05);m.mesh((v+[0,-.325,.0],f),wood(door,0x70492f,scale=3));a=arch(.22,.318);a=np.vstack([a[1:],a[:1]]);m.mesh(tube(np.c_[a[:,0],np.full(len(a),-.34),a[:,1]],.017,8,False),felt(0xc9b8a6));m.mesh(ball((.055,-.365,.14),(.013,.012,.013),10),felt(0xffd36b,.3,coat=.6))
    for x,z,y in((-.17,.36,-.21),(.17,.36,-.21)):
        q=Model();window(q,(0,0,0),.085,.085,0xc99a6b,glow,1.5,True,True)
        for d in q.parts:
            o=np.empty(len(d.vertices)*3);d.vertices.foreach_get('co',o);o=turned(o.reshape(-1,3),x*3.4,'z')+[x,y-.02,z];d.vertices.foreach_set('co',o.ravel());m.parts.append(d)
    m.mesh(box(.1,.1,.2,.015,(.24,.12,.92)),felt(0xc9b8a6));m.mesh(box(.13,.13,.03,.01,(.24,.12,1.11)),felt(0xb09f90))
    for k in range(9):a=-2.6+k*.26;m.mesh(ball((math.cos(a)*.36,math.sin(a)*.36,.02),(.045,.035,.03),12),felt(np.clip(rgb(0xc9b8a6)*(.85+.3*rng.random()),0,1)))
    for k in range(3):m.mesh(ball((.02*k,-.42-.1*k,.008),(.1,.05,.014),18),felt(0xc9b8a6))
    return m.mark('smoke',(.24,.12,1.16),1.)
def log(px,color=0xa27a5c,moss=0x9ccc7a):
    m=Model();m.lies=True;rng=view.rng;t=np.linspace(-.5,.5,40);u=np.linspace(0,2*np.pi,50,endpoint=False);rr=.14*(1+.05*np.cos(u*7)[None]+.04*np.cos(u*3+t[:,None]*9));v=np.stack([np.repeat(t[:,None],50,1),rr*np.cos(u),.13+rr*np.sin(u)],-1).reshape(-1,3);f=[q[::-1] for q in grid(40,50)];m.mesh((v,f),wood(color,0x6b4b38,along='x',scale=3))
    for x in(-.5,.5):
        for r,c in((.145,0x8a5f45),(.125,0xe3bd8b),(.09,0xcf9f6b),(.055,0xe3bd8b),(.025,0xcf9f6b)):v2,f2=lathe([(0,0),(r,0),(r,.006*(1+(.15-r)*9)),(0,.006*(1+(.15-r)*9))],40,smooth=False);m.mesh((turned(v2,(1 if x>0 else -1)*np.pi/2,'y')+[x,0,.13],f2),felt(c))
    p,q=scatter(v,f,9000,rng);k=(q[:,2]>.35)&(noise(p,7,2)>.42);p,q=p[k],q[k];m.take(hair(p,unit(q+rng.normal(size=p.shape)*.4),min(6*view.k/px,.04)*(.6+.8*rng.random(len(p))),vary(moss,len(p),rng,.2,.03),fiber(),max(.002,1.3*view.k/px),4,np.array([0,0,-.2]),.35));return m
def acorn(px,nut=0xc98a4e,cup=0x8a5f42):
    m=Model();m.lies=True;s=lathe([(0,.0),(.09,.05),(.14,.16),(.15,.28),(.14,.34)],36);v,f=s
    for shape,c,co in((s,nut,.4),(lathe([(.165,.3),(.175,.35),(.14,.43),(.05,.47),(0,.475)],36),cup,0)):v,f=shape;m.mesh((turned(v-[0,0,.24],-.45,'y')+[0,0,.2],f),felt(c,.5,coat=co))
    v,f=tube([(0,0,.46),(0,0,.52),(.02,0,.57)],.016,8);m.mesh((turned(v-[0,0,.24],-.45,'y')+[0,0,.2],f),felt(cup));return m
def hedgehog(px,skin=0xf3d9b4,spine=0x9a6f50):
    m=Model();rng=view.rng;m.mesh(ball((-.05,0,.2),(.3,.21,.2),32),felt(skin));s=ball((.03,0,.23),(.3,.25,.23),40);v,f=s;m.mesh(s,felt(np.clip(rgb(spine)*.6,0,1)));p,q=scatter(v,f,5200,rng);k=(p[:,0]>-.14+.1*np.abs(p[:,1])*2)&(p[:,2]>.09);p,q=p[k],q[k];m.take(hair(p,unit(q+[.55,0,.1]+rng.normal(size=p.shape)*.12),.085*(.8+.4*rng.random(len(p))),vary(spine,len(p),rng,.35),fiber(),.0055,4,np.zeros(3),.1))
    m.mesh(ball((-.37,0,.18),(.07,.06,.055),18),felt(skin));m.mesh(ball((-.44,0,.195),(.028,.028,.026),14),felt(0x33262a,.3,coat=.6))
    for s in(-1,1):m.mesh(ball((-.3,s*.115,.25),(.02,.014,.026),12),felt(0x33262a,.3,coat=.6));m.mesh(ball((-.2,s*.15,.34),(.05,.03,.05),14),felt(skin));m.mesh(ball((-.27,s*.15,.13),(.045,.022,.025),12),felt(0xffaaa0))
    for x in(-.18,.16):
        for s in(-1,1):m.mesh(ball((x,s*.1,.02),(.05,.04,.03),14),felt(np.clip(rgb(skin)*.92,0,1)))
    return m
def lantern(px,frame_=0x6b7a5a,glow=0xffb84d,shine=.8):
    'A little camping lantern.'
    m=Model();m.mesh(lathe([(0,0),(.13,0),(.14,.03),(.12,.06),(0,.06)],36,smooth=False),felt(frame_,.5,coat=.2));m.mesh(ball((0,0,.17),(.055,.055,.09),24),material_glow(glow,shine*2.2))
    key='glass'
    if key not in fabric:mt=material(0xfff4d8,.1,coat=.5);mt.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.22;fabric[key]=mt
    m.mesh(lathe([(.1,.06),(.118,.12),(.118,.22),(.1,.28)],36),fabric[key])
    for k in range(4):a=k*np.pi/2+.6;m.mesh(tube([(math.cos(a)*.122,math.sin(a)*.122,.05),(math.cos(a)*.128,math.sin(a)*.128,.17),(math.cos(a)*.122,math.sin(a)*.122,.29)],.009,8),felt(frame_,.5,coat=.2))
    m.mesh(lathe([(.14,.28),(.13,.31),(.07,.37),(.04,.4),(0,.4)],36,smooth=False),felt(frame_,.5,coat=.2));a=np.linspace(0,np.pi,30);m.mesh(tube(np.c_[np.cos(a)*.13,0*a,.31+np.sin(a)*.22],.009,8),felt(0xc9b8a6,.4));return m.mark('lamp',(0,0,.17),.1)

# Maple valley
autumn=(0xf08a3c,0xffb04a,0xe2623c,0xffc766)
def maple(px,shades_=autumn,size=9.,color=0xe07a38):
    return roundtree(px,color,shades_,size,trunkc=0x8a5f45,outline=mapleleaf)
def pumpkin(px,color=0xf5923c):
    m=Model();m.lies=True;u=np.linspace(0,2*np.pi,96,endpoint=False);t=np.linspace(0,np.pi,40);rib=1-.1*np.abs(np.cos(u*5))**.6*1.0+.06;r=np.sin(t)[:,None]*.3*(rib-.1*0);z=.2+np.cos(t)[:,None]*.19-.05*np.exp(-(np.sin(t)[:,None]/.3)**2)*np.sign(np.cos(t)[:,None]);v=np.stack([r*np.cos(u),r*np.sin(u),np.repeat(z,96,1)],-1).reshape(-1,3);m.mesh((v,grid(40,96)),felt(color,.6,coat=.15))
    m.mesh(tube(spline([(0,0,.32),(.01,0,.4),(.06,0,.46)],14),np.linspace(.04,.028,14),10),felt(0x7f8f4a));a=np.linspace(0,9,60);m.mesh(tube(np.c_[.03+a*.028,-.05+np.sin(a*1.6)*.03,.36-.012*a+np.cos(a*1.6)*.03],.006,6),felt(0x8fae5a));v,f=leaf(.2,.17,.2,.5);m.mesh((turned(v,2.6,'z')+[0,-.02,.36],f),felt(0x86a858));return m
def cabin(px,wall=0xb98256,roof=0xc85f45,glow=0xffcf7a,shine=1.6,snow=0):
    'A log house.'
    m=Model();rng=view.rng;w,d=.92,.62;n=8;h=n*.056
    for k in range(n):
        z=.03+k*.056
        for y in(-d/2,d/2):m.mesh(tube([(-w/2-.05,y,z),(0,y,z),(w/2+.05,y,z)],.031,12),wood([wall,0xc98f60][k%2],0x8a5a38,along='x',scale=3));
        for x in(-w/2,w/2):m.mesh(tube([(x,-d/2-.05,z+.028),(x,0,z+.028),(x,d/2+.05,z+.028)],.031,12),wood([wall,0xc98f60][k%2],0x8a5a38,along='y',scale=3))
        for x in(-w/2-.053,w/2+.053):
            v,f=lathe([(0,0),(.024,0),(.024,.005),(0,.005)],20,smooth=False);m.mesh((turned(v,-np.pi/2,'y')*[np.sign(x),1,1]+[x,-d/2,z],f),felt(0xe9c391))
        for x in(-w/2,w/2):
            for r,c in((.025,0xe9c391),(.015,0xcf9e68),(.007,0xe9c391)):m.mesh(ball((x,-d/2-.05-.003*(.025/r)**.5,z+.028),(r,.004,r),16),felt(c))
    m.mesh(box(w-.03,d-.03,h,.01),felt(np.clip(rgb(wall)*.6,0,1)))
    for s in(-1,1):m.mesh((np.array([(s*(w/2-.01),-d/2,h),(s*(w/2-.01),d/2,h),(s*(w/2-.01),0,h+.33)]),[(0,1,2),(2,1,0)]),wood(wall,0x8a5a38,along='y',scale=3),smooth=False)
    over=.11;low=h-.06;top=h+.37
    for s in(-1,1):
        a=(-w/2-over,s*(d/2+over),low);b=(w/2+over,s*(d/2+over),low);c=(-w/2-over,0,top);q=np.array([a,b,(w/2+over,0,top),c]);nn=unit(np.cross(q[1]-q[0],q[3]-q[0]));nn=nn*np.sign(nn[2]);m.mesh((np.vstack([q-nn*.004,q+nn*.02]),[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),felt(np.clip(rgb(roof)*.55,0,1)),smooth=False);shingles(m,a,b,c,roof,9,15,px)
        if snow:
            k=np.linspace(0,1,34);j=np.linspace(0,1,18);A,B,C=(np.array(e,float) for e in(a,b,c));U,V=np.meshgrid(k,j);edge=.03*np.sin(U*19)+.02*np.sin(U*43);V2=np.clip(V+(1-V)*(edge*.7-.03),-.06,1.02);P=A+(B-A)*(U*1.03-.015)[...,None]+(C-A)*V2[...,None]+nn*(.035+.05*np.sin(np.pi*np.clip(U,.02,.98))**.3*np.clip(1-np.abs(V*2-1)**8,0,1))[...,None];g=grid(18,34,False);g=g if s>0 else [e[::-1] for e in g];m.mesh((P.reshape(-1,3),g),felt(0xfafdff,.9,sheen=.2));m.mesh((P.reshape(-1,3)-nn*.03,[e[::-1] for e in g]),felt(0xe3edf9))
    if snow:m.mesh(tube([(x,0,top+.05+.01*math.sin(x*17)) for x in np.linspace(-w/2-over,w/2+over,30)],.06,14),felt(0xfafdff,.9,sheen=.2))
    else:m.mesh(tube([(x,0,top+.018) for x in np.linspace(-w/2-over,w/2+over,20)],.034,12),felt(np.clip(rgb(roof)*.9,0,1)))
    m.mesh(box(.15,.15,.46,.02,(.24,.08,h+.12)),felt(0xb9b0a8))
    for k in range(7):
        for j in range(2):m.mesh(ball((.205+j*.07+(k%2)*.015,.0,h+.17+k*.056),(.038,.02,.024),10),felt(np.clip(rgb(0xb0a79f)*(.8+.4*rng.random()),0,1)))
    m.mesh(box(.19,.19,.05,.02,(.24,.08,h+.57)),felt(0x9a9088))
    if snow:m.mesh(ball((.24,.08,h+.63),(.11,.11,.045),20),felt(0xfafdff))
    fy=-d/2-.02;v,f=slab(arch(.2,.32),.06);m.mesh((v+[-.02,fy-.012,0],f),wood(0x8f5b3d,0x6d4630,scale=3));a=arch(.225,.335);a=np.vstack([a[1:],a[:1]]);m.mesh(tube(np.c_[a[:,0]-.02,np.full(len(a),fy-.03),a[:,1]],.016,8,False),felt(0xf3e2c4));m.mesh(ball((.045,fy-.055,.15),(.013,.012,.013),12),felt(0xffd36b,.3,coat=.6))
    for x in(-.3,.27):window(m,(x,fy-.012,.16),.15,.16,0xf3e2c4,glow,shine);m.mesh(box(.2,.05,.022,.008,(x,fy-.03,.125)),felt(0xf3e2c4))
    if snow:
        for x in(-.3,.27):m.mesh(ball((x,fy-.035,.155),(.1,.03,.018),16),felt(0xfafdff))
        a=np.linspace(0,2*np.pi,40);m.mesh(tube(np.c_[-.02+np.cos(a)*.055,np.full(40,fy-.06),.225+np.sin(a)*.055],.018,10,False),felt(0x5f9a6c));m.mesh(ball((-.02,fy-.08,.17),(.022,.014,.018),12),felt(0xe8584f))
    m.mesh(box(.3,.16,.035,.014,(-.02,fy-.09,-.008)),wood(0xc48d5f,along='x',scale=3));return m.mark('smoke',(.24,.08,h+.66),1.)
def woodpile(px):
    m=Model();rng=view.rng
    for row in range(3):
        for k in range(5-row):
            x=(k-(4-row)/2)*.15;z=.075+row*.128;v,f=lathe([(0,-.2),(.073,-.2),(.075,.2),(0,.2)],24,smooth=False);m.mesh((turned(v,np.pi/2,'x')+[x,0,z],f),wood(0xa06f4c,0x6b4630,along='y',scale=4))
            for r,c in((.062,0xf0cf9c),(.04,0xd9ab72),(.018,0xf0cf9c)):m.mesh(ball((x,-.2-.004*(.07/r)**.5,z),(r,.005,r),18),felt(c))
    for x in(-.42,.42):m.mesh(box(.04,.3,.5,.012,(x,0,0)),wood(0xb67f56,scale=4))
    return m
def campfire(px,shine=.95):
    m=Model();m.lies=True;rng=view.rng
    for k in range(10):a=k*2*np.pi/10;m.mesh(ball((math.cos(a)*.27,math.sin(a)*.27,.04),(.075,.065,.055),14),felt(np.clip(rgb(0xb5aca4)*(.75+.4*rng.random()),0,1)))
    for k in range(5):a=k*2*np.pi/5+.3;m.mesh(tube([(math.cos(a)*.2,math.sin(a)*.2,.04),(math.cos(a)*.08,math.sin(a)*.08,.13),(-math.cos(a)*.03,-math.sin(a)*.03,.22)],.034,10),wood(0x8a5f45,0x5d3f2c,scale=4))
    for x,y,h,r,c in[(0,0,.42,.1,0xf58a00),(-.07,-.03,.3,.075,0xf07000),(.075,-.02,.32,.075,0xf07000),(0,-.05,.27,.06,0xf7b500),(.01,-.075,.17,.04,0xffe45e)]:v,f=lathe([(.001,0),(r*.8,h*.12),(r,h*.3),(r*.55,h*.62),(r*.12,h*.92),(.001,h)],24,30);v[:,0]+=.03*np.sin(v[:,2]*13);m.mesh((v+[x,y,.08],f),material_glow(c,shine))
    for k in list(fabric):
        if k[0]=='glow':b=fabric[k].node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Specular IOR Level'].default_value=0
    return m.mark('fire',(0,-.05,.28),.3)
def squirrel(px,fur=0xd98046,belly=0xfff0d9):
    m=Model();c=felt(fur,sheen=.6);b=felt(belly,sheen=.6);m.mesh(ball((0,0,.2),(.15,.15,.2),28),c);m.mesh(ball((-.05,-.05,.19),(.11,.115,.155),24),b);m.mesh(ball((-.05,-.02,.45),(.14,.125,.125),28),c);m.mesh(ball((-.13,-.05,.42),(.075,.075,.06),20),b);m.mesh(ball((-.2,-.055,.44),(.02,.02,.017),12),felt(0x3b2620,.3))
    for s in(-1,1):m.mesh(ball((-.06+s*.0,.0+s*.075,.585),(.035,.03,.065),16),c);m.mesh(ball((-.13,-.02+s*.085,.475),(.019,.014,.025),12),felt(0x33262a,.3,coat=.7));m.mesh(ball((-.09,s*.09,.04),(.08,.05,.04),16),c);m.mesh(tube(spline([(-.04,s*.12,.3),(-.12,s*.1,.25),(-.17,s*.04,.27)],12),.03,10),c)
    t=spline([(.1,0,.06),(.27,0,.12),(.33,0,.36),(.24,0,.58),(.33,0,.7)],50);v,f=tube(t,.03+.085*np.sin(np.linspace(.25,np.pi*.93,50)),20);plush(m,(v,f),fur,px,min(6,.06*px/view.k),.35,.8);m.mesh(ball((-.19,0,.29),(.045,.045,.055),16),felt(0xc98a4e,.5,coat=.3));m.mesh(ball((-.19,0,.33),(.05,.05,.025),16),felt(0x8a5f42));return m
def syrup(px):
    'A maple leaf bottle of syrup.'
    m=Model();o=mapleleaf*[.22,.24]+[0,.09+.01];v,f=slab(o,.11,.6,7);key='syrup'
    if key not in fabric:mt=material(0xd9761e,.12,coat=.8,soft=.05);fog(mt);fabric[key]=mt
    m.mesh((v,f),fabric[key]);m.mesh(lathe([(0,.3),(.035,.3),(.035,.38),(0,.38)],24,smooth=False),fabric[key]);m.mesh(lathe([(0,.37),(.045,.37),(.045,.42),(0,.425)],24,smooth=False),felt(0xf3e2c4));m.mesh(box(.12,.012,.09,.01,(0,-.062,.04)),felt(0xfff6e6));return m
def leafpile(px,colors=autumn+(0xd9a13c,)):
    m=Model();m.lies=True;rng=view.rng;s=ball((0,0,.02),(.42,.32,.22),40);v,f=s;m.mesh(s,felt(0xa85a2c));p,q=scatter(v,f,900,rng);k=p[:,2]>.0;p,q=p[k],q[k];n=len(p);flecks(m,p+q*rng.random((n,1))*.03,q,mapleleaf,.07*(.7+.6*rng.random(n)),np.clip(shades2(colors)[rng.integers(0,len(colors),n)]*(.85+.3*rng.random((n,1))),0,1),rng,.35,.6);return m
def shades2(colors):return np.array([rgb(c) for c in colors])

# The snow cottage
def snowman(px,scarf=0xe8584f,hat=0x5b6cae):
    m=Model();s=felt(0xfafdff,.9,sheen=.3);m.mesh(ball((0,0,.22),(.26,.25,.24),40),s);m.mesh(ball((0,-.01,.56),(.19,.185,.18),36),s);m.mesh(ball((0,-.02,.82),(.145,.14,.135),32),s)
    for s_ in(-1,1):m.mesh(ball((s_*.05,-.15,.85),(.015,.01,.019),12),felt(0x33262a,.4));m.mesh(ball((s_*.085,-.135,.8),(.024,.01,.015),12),felt(0xffb3b0));m.mesh(tube(spline([(s_*.16,-.02,.6),(s_*.28,-.05,.66),(s_*.37,-.06,.77)],12),.012,8),wood(0x8a5f45));m.mesh(tube([(s_*.33,-.055,.715),(s_*.37,-.055,.715),(s_*.4,-.06,.735)],.008,6),wood(0x8a5f45))
    v,f=lathe([(.026,0),(.018,.06),(.001,.14)],16,14);m.mesh((turned(v,np.pi/2,'x')+[0,-.155,.82],f),felt(0xff9540));m.mesh(tube(spline([(-.05,-.152,.775),(0,-.157,.762),(.05,-.152,.775)],10),.006,6),felt(0x33262a))
    for z in(.5,.58,.2):m.mesh(ball((0,-.19-(.06 if z<.3 else 0),z+.03),(.018,.012,.018),12),felt(0x33262a,.4))
    a=np.linspace(0,2*np.pi,60);m.mesh(tube(np.c_[np.cos(a)*.135,-.02+np.sin(a)*.13,.71+.012*np.sin(a*2)],.036,12,False),felt(scarf,sheen=.7));m.mesh(box(.075,.03,.24,.014,(.09,-.165,.47)),felt(scarf,sheen=.7))
    for k in range(5):m.mesh(box(.011,.012,.035,.004,(.063+k*.0135,-.165,.44)),felt(0xfff3e2))
    m.mesh(lathe([(.15,.9),(.155,.93),(.13,1.0),(.07,1.07),(.0,1.09)],36,36),felt(hat,sheen=.7));m.mesh(tube([(math.cos(b)*.15,-.02*0+math.sin(b)*.15,.915) for b in np.linspace(0,2*np.pi,40)],.026,10,False),felt(0xfff3e2,sheen=.7));m.mesh(ball((0,0,1.11),(.045,.045,.045),16),felt(0xfff3e2,sheen=.7));return m
def gift(px,color=0xe8584f,ribbon=0xfff3e2,size=(.34,.3,.26)):
    m=Model();m.lies=True;w,d,h=size;m.mesh(box(w,d,h,.02),felt(color));m.mesh(box(w+.03,d+.03,h*.24,.018,(0,0,h*.8)),felt(np.clip(rgb(color)*1.08,0,1)));m.mesh(box(.05,d+.036,h*1.045,.008),felt(ribbon));m.mesh(box(w+.036,.05,h*1.045,.008),felt(ribbon))
    for s in(-1,1):a=np.linspace(0,2*np.pi,24);m.mesh(tube(np.c_[s*(.055+.05*np.cos(a)),.0+.012*np.sin(a*2),h*1.09+.045*np.sin(a)+.02],.016,8,False),felt(ribbon))
    m.mesh(ball((0,-.005,h*1.1),(.026,.024,.024),12),felt(ribbon));return m
def sled(px,gifts=True):
    m=Model()
    for y in(-.13,.13):m.mesh(tube(spline([(-.46,y,.03),(-.4,y,.02),(0,y,.018),(.36,y,.02),(.5,y,.1),(.46,y,.2),(.36,y,.2)],60),.02,8),felt(0xe8584f))
    for k in range(4):m.mesh(box(.8,.068,.022,.008,(0,-.115+k*.077,.15)),wood([0xd9a36f,0xe3b27f][k%2],0xb07f52,along='x',scale=3))
    for x in(-.26,.2):
        for y in(-.13,.13):m.mesh(box(.03,.03,.14,.008,(x,y,.015)),wood(0xb67f56,scale=3))
    a=np.linspace(0,1,24);m.mesh(tube(np.c_[.44+a*.25,-.1+0*a,.2-.17*a+.03*np.sin(a*9)],.008,6),felt(0xfff3e2))
    if gifts:
        for (x,y,z,s,c,rb) in((-.2,.0,.17,.95,0x6aa58e,0xfff3e2),(.12,.0,.17,.8,0xe8584f,0xffd36b),(-.06,.0,.42,.62,0xffd36b,0xe8584f)):
            g=gift(px,c,rb)
            for d in g.parts:o=np.empty(len(d.vertices)*3);d.vertices.foreach_get('co',o);d.vertices.foreach_set('co',(turned(o.reshape(-1,3)*s,x*2,'z')+[x,y,z]).ravel());m.parts.append(d)
    return m
def lamppost(px,color=0x4f5a7a,glow=0xffdf9a,shine=3.,snow=1):
    m=Model();c=felt(color,.5,coat=.2);m.mesh(lathe([(.1,0),(.09,.05),(.05,.08),(.032,.14),(.028,.5),(.026,.86),(.045,.9),(0,.9)],30,60),c);m.mesh(lathe([(.05,.9),(.085,1.1)],6,2,smooth=False),material_glow(glow,shine),smooth=False)
    for k in range(6):a=k*np.pi/3;m.mesh(tube([(math.cos(a)*.05,math.sin(a)*.05,.9),(math.cos(a)*.068,math.sin(a)*.068,1.),(math.cos(a)*.087,math.sin(a)*.087,1.1)],.007,6),c)
    m.mesh(lathe([(.115,1.095),(.1,1.12),(.03,1.18),(.012,1.22),(0,1.22)],30,30),c)
    if snow:m.mesh(lathe([(.105,1.125),(.09,1.16),(.04,1.205),(0,1.22)],30,24),felt(0xfafdff));m.mesh(ball((0,0,.0),(.16,.14,.05),20),felt(0xfafdff))
    return m.mark('lamp',(0,0,1.),.1)
def xmastree(px,snow=.5,lights=True,star_=True):
    m=pine(px,0x5a9a86,(0x5a9a86,0x74b39c,0x4a8674),snow,6);rng=np.random.default_rng(4)
    for k in range(46):
        t=(k+.5)/46;z=.24+.72*t;r=.35*(1-.78*t)*(1.02+.0*t);a=k*2.39996;x,y=math.cos(a)*r,-abs(math.sin(a))*r if k%4 else math.sin(a)*r;c=[0xe8584f,0xffd36b,0x7fb8e8,0xfff3e2,0xff9fb5][k%5];m.mesh(ball((x,y,z-.02),(.024,.024,.024),14),felt(c,.25,coat=.8) if k%3 or not lights else material_glow([0xffd36b,0xffb27a,0xfff0c0][k%9//3],4.))
        if lights and k%3==0:m.mark('bulb',(x,y-.03,z-.02),.03)
    for k in range(5):
        z0=.3+k*.14;a=np.linspace(-np.pi*1.02,.02*np.pi,40);r=.36*(1-.78*(z0-.24)/.72);m.mesh(tube(np.c_[np.cos(a)*r,np.sin(a)*r,z0+.03*np.sin(a*3+k)],.008,6),felt(0xffe6a8,.4))
    if star_:v,f=slab(star(5,.45)*.085,.03);m.mesh((v+[0,-.0,1.05],f),material_glow(0xffd152,1.6)).mark('lamp',(0,-.03,1.05),.08)
    return m
def candycane(px):
    m=Model();p=spline([(0,0,0),(0,0,.3),(0,0,.52),(.06,0,.65),(.17,0,.66),(.21,0,.55)],120);v,f=tube(p,.036,20);t=np.repeat(np.arange(120),20)/120*17+np.tile(np.arange(20),120)/20*1.;c=np.where(((t%1)<.45)[:,None],rgb(0xe8584f),rgb(0xfffaf4));key='shiny'
    if key not in fabric:mt=material(0xffffff,.35,coat=.4,tint='tint');fog(mt);fabric[key]=mt
    return m.mesh((v,f),fabric[key],c)
def robin(px,body=0xa98a74,breast=0xf0764a):
    m=Model();m.mesh(ball((0,0,.17),(.18,.14,.14),28),felt(body,sheen=.5));m.mesh(ball((-.07,-.02,.15),(.13,.125,.115),24),felt(breast,sheen=.5));m.mesh(ball((-.12,0,.3),(.1,.095,.095),24),felt(body,sheen=.5));m.mesh(ball((-.15,-.01,.28),(.08,.09,.07),20),felt(breast,sheen=.5));v,f=lathe([(.022,0),(.001,.07)],12,6);m.mesh((turned(v,-np.pi/2,'y')+[-.215,0,.3],f),felt(0xffb84d));m.mesh(moved(ball((0,0,0),(.12,.04,.02),14),(.21,0,.2),-.35,'y'),felt(body))
    for s in(-1,1):m.mesh(ball((-.175,s*.06,.33),(.013,.01,.016),10),felt(0x201a1c,.3));m.mesh(ball((.03,s*.12,.18),(.12,.035,.07),16),felt(np.clip(rgb(body)*.85,0,1)));m.mesh(tube([(-.02,s*.04,.05),(-.02,s*.04,.02),(-.03,s*.04,.0)],.008,6),felt(0xffb84d))
    return m

# The bay at night
def crescent(px,color=0xffe3a0,shine=1.25):
    'A plush sickle, about one unit tall, centered on the origin.'
    m=Model();t=np.linspace(-1,1,110);a=np.pi+t*2.0;p=np.c_[np.cos(a)*.36+.06,0*a,np.sin(a)*.42];v,f=tube(p,.15*np.cos(t*np.pi/2*.985)**.75+.002,36,False);m.mesh((v,f),material_glow(color,shine));return m
def telescope(px,color=0x6f7fc4):
    m=Model();go=lambda q:turned(np.asarray(q),.62,'x' if 0 else 'y')
    for a in(.3,2.4,4.5):m.mesh(tube([(0,0,.52),(math.cos(a)*.13,math.sin(a)*.13,.26),(math.cos(a)*.27,math.sin(a)*.24,0)],.016,8),wood(0xc48d5f,scale=3))
    m.mesh(ball((0,0,.54),(.05,.05,.05),18),felt(0xffd36b,.35,coat=.5))
    for prof,c in(([(0,-.3),(.045,-.3),(.045,-.12),(0,-.12)],0xffd36b),([(0,-.14),(.066,-.14),(.066,.16),(0,.16)],color),([(0,.14),(.082,.14),(.082,.42),(0,.42)],color),([(0,.4),(.092,.4),(.092,.45),(.07,.45),(0,.43)],0xffd36b),([(0,.13),(.086,.13),(.086,.155),(0,.155)],0xffd36b)):v,f=lathe(prof,32,smooth=False);m.mesh((turned(v,.85,'y')+[.02,0,.62],f),felt(c,.45,coat=.3))
    return m
def jar(px,shine=6.,cloth=0xe88fa8):
    'Fireflies in a jar.'
    m=Model();rng=np.random.default_rng(2);key='jar'
    if key not in fabric:mt=material(0xe6f0ff,.05,coat=1);mt.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.2;fabric[key]=mt
    m.mesh(lathe([(0,0),(.15,.0),(.17,.03),(.17,.3),(.13,.36),(.12,.4)],44,60),fabric[key]);m.mesh(lathe([(0,.39),(.14,.39),(.145,.45),(0,.46)],36,smooth=False),felt(cloth,sheen=.6));m.mesh(tube([(math.cos(a)*.128,math.sin(a)*.128,.385) for a in np.linspace(0,2*np.pi,36)],.013,8,False),felt(0xffd36b))
    for k in range(11):a=rng.random()*6.28;r=.11*math.sqrt(rng.random());q=(math.cos(a)*r,math.sin(a)*r,.05+.27*rng.random());m.mesh(ball(q,(.014,)*3,10),material_glow(0xfff0a0,shine*2)).mark('spark',q,.03)
    for k in range(14):a=rng.random()*6.28;r=.12*math.sqrt(rng.random());m.mesh(ball((math.cos(a)*r,math.sin(a)*r,.015),(.035,.03,.018),10),felt(0x6fa07a))
    return m
def glowflower(px,color=0xa9c6ff,shine=1.6,tall=.62):
    m=Model();rng=view.rng;stalk(m,tall,0x5a7f9a,.016,.06)
    for a in(.7,2.8):v,f=leaf(.32,.1,.8,.8);m.mesh((turned(v,a,'z')+[0,0,.02],f),felt(0x5a86a0))
    for k in range(6):v,f=petal(.17,.13,.016,.35,.6,.32);m.mesh(facing((turned(v,k*np.pi/3,'z'),f),.8,(0,-.02,tall)),material_glow(color,shine))
    m.mesh(facing(ball((0,0,.03),(.035,.035,.03),14),.8,(0,-.02,tall)),material_glow(0xfff3c0,4.));return m
def pier(px,long=1.6,lamps=True):
    'Runs away from the viewer.'
    m=Model();n=22
    for k in range(n):y=(k+.5)/n*long;v,f=box(.42,long/n*.88,.03,.008,(0,y,.12));m.mesh((turned(v,(k*7%5-2)*.006,'z'),f),wood([0xa27a66,0xb58a72][k%2],0x6f5048,along='x',scale=3))
    for k in range(5):
        for s in(-1,1):m.mesh(tube([(s*.2,k*long/4,-.3),(s*.2,k*long/4,.1),(s*.2,k*long/4,.26)],.024,10),wood(0x8a6658,0x5d443c,scale=3))
    if lamps:
        for k,s in((0,1),(2,-1),(4,1)):y=k*long/4;m.mesh(tube([(s*.2,y,.24),(s*.2,y,.4),(s*.2,y,.52)],.013,8),felt(0x4a4470));m.mesh(ball((s*.2,y,.56),(.045,.045,.055),18),material_glow(0xffd98a,5.)).mark('lamp',(s*.2,y,.56),.05);m.mesh(lathe([(.06,.605),(.03,.64),(0,.65)],20,10),felt(0x4a4470)) if 0 else None
    return m
def books(px):
    m=Model();m.lies=True;z=0
    for k,(w,d,h,c,t) in enumerate([(.42,.3,.07,0x7a8fd6,.1),(.38,.28,.06,0xe88fa8,-.15),(.34,.25,.055,0xffd36b,.2)]):
        v,f=box(w,d,h,.012);m.mesh((turned(v,t,'z')+[0,0,z],f),felt(c));v,f=box(w*.96,d*.96,h*.66,.004,(0,-.012,h*.17));m.mesh((turned(v,t,'z')+[0,0,z],f),felt(0xfff6e6));z+=h
    m.mesh(moved(lathe([(0,0),(.06,.0),(.07,.02),(.068,.12),(.06,.12),(.058,.03),(0,.03)],30,40),(.02,0,z)),felt(0xf3e9ff,.4,coat=.4));m.mesh(moved(ball((0,0,0),(.057,.057,.01),18),(.02,0,z+.1)),felt(0x8a5a3c,.3));a=np.linspace(-np.pi/2,np.pi/2,16);m.mesh(tube(np.c_[.088+np.cos(a)*.035,0*a,z+.065+np.sin(a)*.035],.01,8),felt(0xf3e9ff,.4,coat=.4));return m.mark('steam',(.02,0,z+.13),1.)

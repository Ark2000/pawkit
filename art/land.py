# A kit for the painted-looking dioramas behind the board: soft ground, plush
# trees, felt flowers and wooden toys. Things are placed by where they should
# appear in the picture, u from the left and v from the top, and sized in
# picture widths, so tall and wide pictures can be composed separately.
import sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import craft
from craft import *
from mathutils import Matrix,Vector

class View:pass
view=View()

def stage(width,height,horizon,focal,eye,ground=None,samples=160,scale=1.,far=90,clear=False):
    'A camera at height `eye`, tilted so that the horizon lies at `horizon`. `focal` is in picture widths. `ground(x,y)` is the height of the land.'
    s=start(round(width*scale),round(height*scale),samples,clear,'Khronos PBR Neutral')
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02
    s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.transparent_max_bounces=16
    pitch=math.atan((.5-horizon)*height/width/focal);cam=camera((0,0,eye),(0,math.cos(pitch),eye-math.sin(pitch)),lens=focal*36)
    cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.clip_start=.05
    view.ahead=np.array([0,math.cos(pitch),-math.sin(pitch)]);view.up=np.array([0,math.sin(pitch),math.cos(pitch)])
    view.w,view.h,view.hz,view.f,view.eye,view.ground,view.far=width*scale,height*scale,horizon,focal,eye,ground,far
    view.ratio=height/width;view.k=scale;view.rng=np.random.default_rng(11);view.cam=cam;view.things=[];view.notes=[]
    return s
def ray(u,v):
    'Direction through a picture position. It advances by one along the axis of the camera.'
    return view.ahead+np.array([(u-.5)/view.f,0,0])+view.up*(.5-v)*view.ratio/view.f
def depth(p):return (np.asarray(p,float)-[0,0,view.eye])@view.ahead
def seen(p):
    'Picture position of points.'
    q=np.asarray(p,float)-[0,0,view.eye];d=np.maximum(q@view.ahead,1e-6);return .5+view.f*q[...,0]/d,.5-view.f*(q@view.up)/d/view.ratio
def hit(u,v):
    'Where the land lies at a picture position.'
    d=ray(u,v);t=np.geomspace(.3,view.far,4000);p=t[:,None]*d+[0,0,view.eye];g=view.ground(p[:,0],p[:,1]);k=np.argmax(p[:,2]<=g)
    if p[k,2]>g[k]:k=len(t)-1
    return np.array([p[k,0],p[k,1],g[k]])

# Models are built once around the origin, standing on z=0, and then put in many places.
class Model:
    lies=False
    def __init__(s):s.parts=[];s.base=None;s.marks=[]
    def mark(s,kind,at,size):
        'Remember a spot where the game adds some life, such as smoke from a chimney.'
        s.marks.append((kind,at,size));return s
    def foot(s):
        'Where the model touches the ground, seen from above.'
        if s.base is None:
            q=[]
            for d in s.parts:
                if isinstance(d,bpy.types.Mesh):v=np.empty(len(d.vertices)*3);d.vertices.foreach_get('co',v);q.append(v.reshape(-1,3))
            if not q:s.base=np.zeros((1,2));return s.base
            q=np.vstack(q);low=q[q[:,2]<max(q[:,2].min(),-.02)+.05][:,:2];a=np.arange(16)*np.pi/8;s.base=np.array([low[np.argmax(low@[math.cos(t),math.sin(t)])] for t in a]+[low.mean(0)])
        return s.base
    def take(s,*objects):
        for o in objects:s.parts.append(o.data);bpy.data.objects.remove(o)
        return s
    def mesh(s,shape,mat,tint=None,smooth=True):return s.take(mesh(shape[0],shape[1],mat,tint,smooth))
    def put(s,at,size=1.,turn=0.,lean=0.,tip=0.):
        m=Matrix.Translation(Vector(at))@Matrix.Rotation(lean,4,'Y')@Matrix.Rotation(tip,4,'X')@Matrix.Rotation(turn,4,'Z')@Matrix.Scale(size,4)
        for d in s.parts:
            o=bpy.data.objects.new('part',d);bpy.context.scene.collection.objects.link(o);o.matrix_world=m
        for kind,spot,k in s.marks:q=np.array(m@Vector(spot));view.notes.append((kind,q,k*size,size,turn))
        return s
def spots(path):
    'Write down where the marks appear in the picture. Those behind something else are left out.'
    import json
    dg=bpy.context.evaluated_depsgraph_get();eye=Vector((0,0,view.eye));out=[]
    for kind,q,k,*_ in view.notes:
        u,v=seen(q);d=Vector(q)-eye;hit_,at,*_=bpy.context.scene.ray_cast(dg,eye,d.normalized())
        if -.02<u<1.02 and -.02<v<1.02 and (not hit_ or (at-eye).length>d.length-max(k*1.6,.02*d.length)):out.append([kind,round(float(u),4),round(float(v),4),round(float(k*view.f/depth(q)),4)])
    json.dump(out,open(path,'w'),separators=(',',':'));return out
def place(model,u,v,size,turn=0.,lean=0.,sink=0.,tip=0.):
    """Stand a model on the land at a picture position. `size` is the width of one model unit in the picture.
    Upright things sink until their whole foot is in the ground, others lie along the slope."""
    p=hit(u,v);k=size*depth(p)/view.f;c,q=math.cos(turn),math.sin(turn);f=model.foot()@np.array([[c,q],[-q,c]])*k;g=view.ground(f[:,0]+p[0],f[:,1]+p[1])
    if model.lies:
        (a,b,z),*_=np.linalg.lstsq(np.c_[f,np.ones(len(f))],g,rcond=None);p[2]=z+np.minimum(g-f@[a,b]-z,0).min();lean-=math.atan(a);tip+=math.atan(b)
    else:p[2]=g.min()
    if size*view.w>40*view.k:view.things.append((u,v,np.abs(model.foot()[:,0]).max()*size))
    p[2]-=sink*k;model.put(p,k,turn,lean,tip);return p
def drape(model,u,v,size,turn=0.,lift=.006):
    'Lay a cloth over the land. `lift` keeps it above the grass, in picture widths.'
    p=hit(u,v);one=depth(p)/view.f;k=size*one;c,s=math.cos(turn),math.sin(turn);view.things.append((u,v,.62*size))
    for d in model.parts:
        q=np.empty(len(d.vertices)*3);d.vertices.foreach_get('co',q);q=q.reshape(-1,3)*k;x,y=q[:,0]*c-q[:,1]*s+p[0],q[:,0]*s+q[:,1]*c+p[1];d.vertices.foreach_set('co',np.c_[x,y,view.ground(x,y)+q[:,2]+lift*one].ravel());d.update()
    model.put((0,0,0));return lambda x,y:np.array([p[0]+(x*c-y*s)*k,p[1]+(x*s+y*c)*k]),k,lift*one
def on(cloth,model,x,y,size,turn=0.):
    'Put something on a draped cloth. `size` is in units of the cloth.'
    at,k,lift=cloth;q=at(x,y);z=view.ground(q[:1],q[1:])[0]+lift+.03*k;model.put((*q,z),size*k,turn);return np.array([*q,z])
def yard(u,v,size,turn=0.):
    'Turns positions around a building, in its own units with the front at -y, into places in the world.'
    p=hit(u,v);k=size*depth(p)/view.f;c,s=math.cos(turn),math.sin(turn)
    def at(x,y):return np.array([p[0]+(x*c-y*s)*k,p[1]+(x*s+y*c)*k])
    at.unit=k;return at
def stand(model,at,x,y,size,turn=0.):
    'Stand a model in the yard of a building.'
    q=at(x,y);k=size*at.unit;f=model.foot()*k+q;model.put((*q,view.ground(f[:,0],f[:,1]).min()),k,turn);return model
def terraces(*spots):
    'Level the land under buildings, given as (u, v, size[, radius]).'
    base=view.ground;S=[]
    for u,v,size,*r in spots:p=hit(u,v);S.append((*p,(r[0] if r else .72)*size*depth(p)/view.f))
    def ground(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));g=base(x,y)
        for cx,cy,z,R in S:w=1-smooth(1.,2.,np.hypot(x-cx,y-cy)/R);g=g*(1-w)+z*w
        return g
    for k in('edge','level','center','unit','size'):
        if hasattr(base,k):setattr(ground,k,getattr(base,k))
    view.ground=ground
def hang(model,u,v,far,size,turn=0.,lean=0.,tip=0.):
    'Hold a model in the air at a picture position.'
    p=ray(u,v)*far+[0,0,view.eye];model.put(p,size*far/view.f,turn,lean,tip);return p

# Shapes
def box(w,d,h,r=.05,at=(0,0,0),seg=16):
    'A box with round edges, standing on `at`.'
    u=(np.arange(seg)+.5)*2*np.pi/seg;rows=seg//2*2;v=(np.arange(rows)+.0)*np.pi/(rows-1)
    p=np.stack([np.outer(np.sin(v),np.cos(u)),np.outer(np.sin(v),np.sin(u)),np.outer(np.cos(v),np.ones(seg))],-1).reshape(-1,3)
    half=np.array([w,d,h])/2;r=min(r,*half);return np.sign(p)*(half-r)+p*r+np.array(at)+[0,0,h/2],grid(rows,seg)
def lathe(profile,seg=48,steps=60,smooth=True):
    'Turn a list of (radius, height) around the z axis.'
    p=spline([(r,0,z) for r,z in profile],steps) if smooth else np.array([(r,0,z) for r,z in profile],float)
    p[:,0]=np.maximum(p[:,0],1e-4);u=np.linspace(0,2*np.pi,seg,endpoint=False);n=len(p)
    v=np.stack([np.outer(p[:,0],np.cos(u)),np.outer(p[:,0],np.sin(u)),np.outer(p[:,2],np.ones(seg))],-1).reshape(-1,3)
    f=grid(n,seg);return v,([q[::-1] for q in f] if profile[-1][1]>profile[0][1] else f)
def join(*shapes):
    vs,fs,n=[],[],0
    for v,f in shapes:vs.append(v);fs+=[tuple(i+n for i in q) for q in f];n+=len(v)
    return np.vstack(vs),fs
def moved(shape,by=(0,0,0),turn=0,axis='z',scale=1.):
    v,f=shape;return turned(np.asarray(v)*np.array(scale),turn,axis)+np.array(by),f
def slab(outline,thick,round_=.4,rows=5):
    'A soft cushion cut from a flat outline (x, z), facing the viewer.'
    o=np.asarray(outline,float);c=o.mean(0);out=[]
    t=np.linspace(-1,1,rows)
    for k in t:
        s=1-round_*.12*k**4;out.append(np.c_[c[0]+(o[:,0]-c[0])*s,np.full(len(o),k*thick/2),c[1]+(o[:,1]-c[1])*s])
    v=np.vstack([np.repeat([[c[0],-thick/2*1.15,c[1]]],1,0),*out,np.repeat([[c[0],thick/2*1.15,c[1]]],1,0)]);n=len(o)
    f=[(0,1+(j+1)%n,1+j) for j in range(n)]
    for i in range(rows-1):
        for j in range(n):f.append((1+i*n+j,1+i*n+(j+1)%n,1+(i+1)*n+(j+1)%n,1+(i+1)*n+j))
    e=1+(rows-1)*n;f+=[(e+j,e+(j+1)%n,e+n) for j in range(n)]
    return v,f

# Surfaces
def vary(color,n,rng,much=.16,warm=.0):
    c=rgb(color) if isinstance(color,int) else np.asarray(color)
    k=1+(rng.random((n,1))-.5)*2*much
    return np.clip(c*k+(rng.random((n,1))-.5)*warm*np.array([1,.3,-1]),0,1)
fabric={}
def felt(color,rough=1.,sheen=.35,**more):
    key=(tuple(np.round(rgb(color),4)),rough,sheen,tuple(sorted(more.items())))
    if key not in fabric or fabric[key].name not in bpy.data.materials:
        m=material(color,rough,sheen=sheen,**more);bumpy(m,140,.25);fog(m);fabric[key]=m
    return fabric[key]
def wood(color=0xb98256,dark=0x8a5a38,rough=.75,along='z',scale=1.):
    key=('wood',color,dark,along,scale)
    if key not in fabric:
        m=material(color,rough);t=m.node_tree;b=t.nodes['Principled BSDF']
        co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');n=t.nodes.new('ShaderNodeTexNoise');r=t.nodes.new('ShaderNodeValToRGB')
        s=[16*scale]*3;s['xyz'.index(along)]=1.6*scale;mp.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=6;n.inputs['Distortion'].default_value=.6
        r.color_ramp.elements[0].color=(*rgb(dark),1);r.color_ramp.elements[1].color=(*rgb(color),1);r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].position=.62
        t.links.new(co.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs[0]);t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color'])
        bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.35;bu.inputs['Distance'].default_value=.01;t.links.new(n.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
        fog(m);fabric[key]=m
    return fabric[key]
def bumpy(m,scale,strength):
    t=m.node_tree;b=t.nodes['Principled BSDF'];co=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');bu=t.nodes.new('ShaderNodeBump')
    n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3;bu.inputs['Strength'].default_value=strength;bu.inputs['Distance'].default_value=.01
    t.links.new(co.outputs['Object'],n.inputs[0]);t.links.new(n.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
air=None
def haze(color,near,far,most=.8):
    global air;air=(color,near,far,most);fabric.clear()
def fog(m):
    'Far things fade into the color of the air.'
    if not air:return m
    color,near,far,most=air;t=m.node_tree;out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');src=out.inputs[0].links[0].from_socket
    cam=t.nodes.new('ShaderNodeCameraData');r=t.nodes.new('ShaderNodeMapRange');mx=t.nodes.new('ShaderNodeMixShader');e=t.nodes.new('ShaderNodeEmission')
    r.interpolation_type='SMOOTHERSTEP' if False else 'LINEAR';r.inputs['From Min'].default_value=near;r.inputs['From Max'].default_value=far;r.inputs['To Max'].default_value=most
    e.inputs[0].default_value=(*rgb(color),1)
    t.links.new(cam.outputs['View Z Depth'],r.inputs[0]);t.links.new(r.outputs[0],mx.inputs[0]);t.links.new(src,mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0])
    return m
def fiber(rough=.9,through=.35,key='fiber'):
    'Wool, grass and leaves: soft strands colored one by one, that let some light through.'
    if key not in fabric:
        m=bpy.data.materials.new(key);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
        out=t.nodes.new('ShaderNodeOutputMaterial');a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='tint'
        d=t.nodes.new('ShaderNodeBsdfDiffuse');l=t.nodes.new('ShaderNodeBsdfTranslucent');mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=through
        for n in (d,l):t.links.new(a.outputs['Color'],n.inputs[0])
        t.links.new(d.outputs[0],mx.inputs[1]);t.links.new(l.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0])
        fog(m);fabric[key]=m
    return fabric[key]
def fuzz(m,shape,color,px,long=6.,dense=.3,width=1.1,most=60000,wild=.35,lift=(0,0,0),much=.14,steps=4):
    'Short wool on a shape. `px` is the size of one unit on the picture, `long` and `width` are in pixels.'
    v,f=shape;v=np.asarray(v);rng=view.rng;long*=view.k;width=max(.7,width*view.k);dense/=max(.35,view.k)
    tri=np.array([(q[0],q[1],q[2]) for q in f]+[(q[0],q[2],q[3]) for q in f if len(q)>3]);a,b,c=v[tri[:,0]],v[tri[:,1]],v[tri[:,2]]
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1).sum()/2;count=int(min(most,max(60,area*px*px*dense)))
    r,n=scatter(v,f,count,rng);tint=color(r,n) if callable(color) else vary(color,count,rng,much)
    dirs=unit(n+rng.normal(size=r.shape)*wild+np.array(lift))
    m.take(hair(r,dirs,long/px*(.6+.8*rng.random(count)),tint,fiber(),width/px,steps,np.array([0,0,-.25]),.35))
    return m
def plush(m,shape,color,px,long=6.,dense=.3,under=.8,**more):
    'A solid with wool on it.'
    m.mesh(shape,felt(np.clip(rgb(color)*under,0,1)));return fuzz(m,shape,color,px,long,dense,**more)

# Light and sky
def sky(stops,light=(1,1,1),strength=1.):
    'The camera sees a gradient given as (height, color); everything else is lit evenly.'
    w=bpy.data.worlds.new('sky');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputWorld');mx=t.nodes.new('ShaderNodeMixShader');p=t.nodes.new('ShaderNodeLightPath')
    a=t.nodes.new('ShaderNodeBackground');b=t.nodes.new('ShaderNodeBackground');a.inputs[0].default_value=(*rgb(light),1);a.inputs[1].default_value=strength
    co=t.nodes.new('ShaderNodeTexCoord');sep=t.nodes.new('ShaderNodeSeparateXYZ');r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for k,(at,color) in enumerate(sorted(stops)):e[k].position=at
    for k,(at,color) in enumerate(sorted(stops)):e[k].color=(*rgb(color),1)
    t.links.new(co.outputs['Window'],sep.inputs[0]);t.links.new(sep.outputs['Y'],r.inputs[0]);t.links.new(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=1.12
    t.links.new(p.outputs['Is Camera Ray'],mx.inputs[0]);t.links.new(a.outputs[0],mx.inputs[1]);t.links.new(b.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0])
def sun(direction,energy=3.2,color=(1,.93,.8),soft=.12):
    d=np.array(direction,float);return light(tuple(-d*50),(0,0,0),energy,soft,color,'SUN')

# Land
def terrain(tint,cols=420,rows=640,near=None,rough=1.):
    'The solid ground, denser close by. `tint(x,y,z)` colors it.'
    if saving:cols,rows=cols//3,rows//3
    d=ray(.5,1.08);near=near or d[1]*view.eye/-d[2]*.8
    y=np.geomspace(near,view.far,rows);u=np.linspace(-.12,1.12,cols);X=np.outer(y*1.12,(u-.5)/view.f);Y=np.repeat(y[:,None],cols,1)
    Z=view.ground(X.ravel(),Y.ravel()).reshape(X.shape);v=np.stack([X,Y,Z],-1).reshape(-1,3)
    f=[]
    idx=np.arange(rows*cols).reshape(rows,cols);a,b,c,d=idx[:-1,:-1].ravel(),idx[:-1,1:].ravel(),idx[1:,1:].ravel(),idx[1:,:-1].ravel()
    f=np.stack([a,b,c,d],1);m=material(0xffffff,rough,tint='tint');fog(m)
    mesh(v,f,m,tint(v[:,0],v[:,1],v[:,2]));view.land=(v,f);return v,f
def rolling(bumps,rough=.05,seed=0,lift=None):
    'Hills given as (u, v of the top, width, distance[, depth]) on the picture.'
    B=[]
    for u,v,wide,y,*deep in bumps:d=ray(u,v);d=d*y/d[1];B.append((d[0],y,wide*y/view.f/2,(deep[0] if deep else .42)*y,view.eye+d[2]))
    def ground(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));s=np.zeros(x.shape)
        for cx,cy,rx,ry,h in B:d=((x-cx)/rx)**2+((y-cy)/ry)**2;s=s+(h*np.clip(1-d,0,1)**2)**5
        p=np.stack([x.ravel(),y.ravel(),np.zeros(x.size)],-1);n=(noise(p,.45,seed)-.5)+.5*(noise(p,1.1,seed+1)-.5)
        return s**.2+rough*n.reshape(x.shape)*np.clip(y/4,.4,6)+(lift(x,y) if lift else 0)
    return ground
def basin(ground,u,v,rx,ry,deep=.05):
    'A hollow with a level edge around a picture position, in picture widths. Returns the new land and the water level.'
    c=hit(u,v);k=depth(c)/view.f;rx,ry=rx*k,ry*k;level=c[2]
    def edge(x,y):a=np.arctan2(y-c[1],x-c[0]);return np.hypot((x-c[0])/rx,(y-c[1])/ry)*(1+.08*np.sin(a*3+1)+.05*np.sin(a*5))
    def land(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));d=edge(x,y);g=ground(x,y);near=1-smooth(1.05,2.4,d);return (g*(1-near)+(level+.0035*k)*near)-smooth(1.05,.8,d)*deep*k
    land.edge=edge;land.level=level;land.center=c;land.unit=k;land.size=(rx,ry);return land
def pond(land,color=0x9bdde0,deep=0x5fb8c6,rough=.06):
    n=120;a=np.linspace(0,2*np.pi,n,endpoint=False);r=np.linspace(1,0,30);c=land.center;v=np.stack([c[0]+np.outer(r,np.cos(a))*land.size[0]*1.12,c[1]+np.outer(r,np.sin(a))*land.size[1]*1.12,np.full((30,n),land.level-.004*land.unit)],-1).reshape(-1,3)
    m=water(rough);mesh(v,[q[::-1] for q in grid(30,n)],m,mix(np.repeat(rgb(deep)[None],len(v),0),np.repeat(rgb(color)[None],len(v),0),np.repeat(r,n)**2));return m
def water(rough=.06,scale=1.2,strength=.25):
    m=material(0xffffff,rough,tint='tint');t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=.6
    co=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2;bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=strength;bu.inputs['Distance'].default_value=.1
    t.links.new(co.outputs['Object'],n.inputs[0]);t.links.new(n.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal']);return fog(m)
def trail(points,wide):
    'A path that runs smoothly through picture positions. Gives the distance to it, measured in path widths.'
    k=np.array([hit(u,v)[:2] for u,v,_ in spline([(*p,0) for p in points],120)]);way=np.r_[0,np.cumsum(np.hypot(*np.diff(k,axis=0).T))]
    def far(x,y):
        q=np.stack([np.ravel(x),np.ravel(y)],-1);best=np.full(len(q),1e9)
        for a,b in zip(k[:-1],k[1:]):
            ab=b-a;t=np.clip(((q-a)@ab)/max(ab@ab,1e-12),0,1);best=np.minimum(best,np.hypot(*(q-a-t[:,None]*ab).T))
        return (best/wide).reshape(np.shape(x))
    def steps(gap):
        'Places along the path, `gap` path widths apart, and the directions of walking there.'
        t=np.arange(0,way[-1],gap*wide);p=np.stack([np.interp(t,way,k[:,i]) for i in(0,1)],-1);return p,unit(np.gradient(p,axis=0))
    far.steps=steps;far.wide=wide;return far
def door(home,x=0.,y=-.62):
    'Picture position of a place in a yard.'
    q=home(x,y);return tuple(float(k) for k in seen([*q,view.ground(q[:1],q[1:])[0]]))
def strew(count,where=None,box_=(0,0,1,1),rng=None):
    'Points on the land, spread evenly over the picture, with the world size of one pixel there.'
    rng=rng or view.rng;v,f=view.land;a,b,c,d=(v[f[:,k]] for k in range(4))
    pu,pv=seen(v);P=np.c_[pu,pv*view.ratio];q=[P[f[:,k]] for k in range(4)]
    cr=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
    area=np.abs(cr(q[1]-q[0],q[2]-q[0]))+np.abs(cr(q[2]-q[0],q[3]-q[0]))
    mu=sum(k[:,0] for k in q)/4;mv=sum(k[:,1] for k in q)/4/view.ratio
    area*=(mu>box_[0]-.04)&(mu<box_[2]+.04)&(mv>box_[1]-.03)&(mv<box_[3]+.05)
    # Faces that turn away behind a hill are still counted; they are few.
    pick=rng.choice(len(f),count,p=area/area.sum());s,t=rng.random((2,count,1))
    p=(a[pick]*(1-s)+b[pick]*s)*(1-t)+(d[pick]*(1-s)+c[pick]*s)*t
    if where is not None:p=p[rng.random(len(p))<where(p[:,0],p[:,1])]
    return p,depth(p)/view.f/view.w
def grass(count,tint,long,where=None,width=1.2,lean=(.12,0,0),wild=.4,steps=4,box_=(0,0,1,1),clump=.35,tip=.25,droop=.25):
    '`long(x,y)` is the length in pixels.'
    rng=view.rng;p,one=strew(count,where,box_);n=len(p)
    wave=np.stack([noise(p*np.array([1,1,0]),1.7/clump,k+3)-.5 for k in (0,1)],-1)
    d=unit(np.c_[rng.normal(size=(n,2))*wild+wave*1.2,np.ones(n)]+np.array(lean))
    L=(long(p[:,0],p[:,1]) if callable(long) else long)*one*(.55+.9*rng.random(n))
    c=tint(p,rng);return hair(p-np.array([0,0,1])*one[:,None]*2,d,L,c,fiber(),width*one,steps,np.c_[d[:,:2]*.7,np.full(n,-droop)],tip)

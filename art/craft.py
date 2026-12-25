# Helpers for building small felt and plush models in Blender and rendering them.
# x points right, z points up and the viewer looks along +y.
import bpy,math,os,sys
import numpy as np

# With --save a script writes a .blend file and renders nothing. Hair and land are
# kept coarse there, or the files would be too large to share.
saving='--save' in sys.argv
def save(path):
    bpy.ops.wm.save_as_mainfile(filepath=path,compress=True)

def rgb(color):
    if not isinstance(color,int):return np.array(color,float)
    v=np.array([color>>16&255,color>>8&255,color&255])/255
    return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)

def start(width,height,samples=192,clear=True,look='Standard'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX','CUDA','HIP','ONEAPI','METAL'):
        try:
            prefs.compute_device_type=kind;prefs.get_devices()
        except Exception:continue
        found=[d for d in prefs.devices if d.type==kind]
        if found:
            for d in prefs.devices:d.use=d.type==kind
            break
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.device='GPU'
    s.cycles.samples=samples;s.cycles.use_denoising=True
    s.cycles.sample_clamp_indirect=6
    s.render.film_transparent=clear
    s.render.resolution_x=width;s.render.resolution_y=height
    s.render.image_settings.color_mode='RGBA' if clear else 'RGB'
    s.view_settings.view_transform=look
    return s

def world(color=(1,1,1),strength=1.):
    w=bpy.data.worlds.new('world');bpy.context.scene.world=w;w.use_nodes=True
    back=w.node_tree.nodes['Background']
    back.inputs[0].default_value=(*rgb(color),1);back.inputs[1].default_value=strength
    return w

def camera(at,to,ortho=None,lens=50,focus=None,stop=2.8):
    from mathutils import Vector
    cam=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
    bpy.context.scene.collection.objects.link(cam);bpy.context.scene.camera=cam
    cam.location=at;cam.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    if ortho:cam.data.type='ORTHO';cam.data.ortho_scale=ortho
    else:cam.data.lens=lens
    cam.data.clip_end=2000
    if focus:
        cam.data.dof.use_dof=True;cam.data.dof.focus_distance=focus;cam.data.dof.aperture_fstop=stop
    return cam

def light(at,to,energy,size=1.,color=(1,1,1),kind='AREA'):
    from mathutils import Vector
    data=bpy.data.lights.new('light',kind);data.energy=energy;data.color=rgb(color)
    if kind=='AREA':data.size=size
    elif kind=='SUN':data.angle=size
    o=bpy.data.objects.new('light',data);bpy.context.scene.collection.objects.link(o)
    o.location=at;o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return o

def material(color,rough=.85,sheen=0,coat=0,soft=0,glow=0,name='mat',tint=None,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF'];i=b.inputs
    i['Base Color'].default_value=(*rgb(color),1);i['Roughness'].default_value=rough
    i['Sheen Weight'].default_value=sheen;i['Sheen Roughness'].default_value=.5
    i['Coat Weight'].default_value=coat;i['Coat Roughness'].default_value=.08
    i['Metallic'].default_value=metal
    if soft:
        i['Subsurface Weight'].default_value=1;i['Subsurface Radius'].default_value=(1,.45,.3);i['Subsurface Scale'].default_value=soft
    if glow:
        i['Emission Color'].default_value=(*rgb(color),1);i['Emission Strength'].default_value=glow
    if tint:
        at=m.node_tree.nodes.new('ShaderNodeAttribute');at.attribute_name=tint
        m.node_tree.links.new(at.outputs['Color'],i['Base Color'])
    return m

def hairy(rough=.45,shine=.25,name='hair'):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial');h=t.nodes.new('ShaderNodeBsdfHairPrincipled');a=t.nodes.new('ShaderNodeAttribute')
    h.model='CHIANG';h.parametrization='COLOR';a.attribute_name='tint'
    h.inputs['Roughness'].default_value=rough;h.inputs['Radial Roughness'].default_value=.6
    h.inputs['Coat'].default_value=shine
    t.links.new(a.outputs['Color'],h.inputs['Color']);t.links.new(h.outputs[0],out.inputs[0])
    return m

def mesh(verts,faces,mat,tint=None,smooth=True,name='mesh'):
    d=bpy.data.meshes.new(name);d.from_pydata(np.asarray(verts,float).tolist(),[],[list(map(int,f)) for f in faces]);d.update()
    if smooth:d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    if tint is not None:
        a=d.color_attributes.new('tint','BYTE_COLOR' if saving else 'FLOAT_COLOR','POINT')
        a.data.foreach_set('color',np.c_[tint,np.ones(len(tint))].astype(np.float32).ravel())
    if mat:d.materials.append(mat)
    o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o)
    return o

def grid(rows,cols,closed=True):
    f=[]
    for i in range(rows-1):
        for j in range(cols if closed else cols-1):
            a=i*cols+j;b=i*cols+(j+1)%cols
            f.append((a,a+cols,b+cols,b))
    return f

def ball(center=(0,0,0),radii=(1,1,1),seg=64,bend=None):
    'Points and faces of an ellipsoid. `bend` may reshape the unit sphere.'
    rows=seg//2+1;u=np.linspace(0,2*np.pi,seg,endpoint=False);v=np.linspace(0,np.pi,rows)
    p=np.stack([np.outer(np.sin(v),np.cos(u)),np.outer(np.sin(v),np.sin(u)),np.outer(np.cos(v),np.ones(seg))],-1).reshape(-1,3)
    if bend:p=bend(p)
    return p*np.array(radii)+np.array(center),grid(rows,seg)

def turned(points,angle,axis='y',pivot=(0,0,0)):
    c,s=math.cos(angle),math.sin(angle)
    m={'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[axis]
    return (np.asarray(points)-pivot)@np.array(m).T+pivot

def spline(knots,count):
    'A smooth curve through a few knots.'
    k=np.asarray(knots,float);k=np.vstack([2*k[0]-k[1],k,2*k[-1]-k[-2]]);out=[]
    for t in np.linspace(0,len(k)-3-1e-9,count):
        i=int(t);f=t-i;a,b,c,d=k[i:i+4]
        out.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(out)

def tube(path,radius,sides=14,caps=True):
    path=np.asarray(path,float);n=len(path);radius=np.broadcast_to(radius,(n,)).astype(float).copy()
    if caps:
        e=min(6,n//4)
        for k in range(e):
            f=math.sqrt(max(0,1-(1-(k+.02)/e)**2));radius[k]*=f;radius[-1-k]*=f
    tan=np.gradient(path,axis=0);tan/=np.linalg.norm(tan,axis=1,keepdims=True)
    up=np.array([0,-1,0.]) if abs(tan[0][1])<.9 else np.array([1.,0,0]);pts=[]
    for p,t,r in zip(path,tan,radius):
        a=np.cross(t,up);a/=np.linalg.norm(a);b=np.cross(a,t);up=b
        w=np.linspace(0,2*np.pi,sides,endpoint=False)
        pts.append(p+r*(np.outer(np.cos(w),a)+np.outer(np.sin(w),b)))
    return np.vstack(pts),grid(n,sides)

def scatter(verts,faces,count,rng):
    'Evenly spread points on a surface, with their normals.'
    v=np.asarray(verts,float);tri=np.array([t for f in faces for t in ([f[0],f[1],f[2]],[f[0],f[2],f[3]] if len(f)>3 else [f[0]]*3)])
    # Smooth normals per point.
    a,b,c=v[tri[:,0]],v[tri[:,1]],v[tri[:,2]];cr=np.cross(b-a,c-a);nv=np.zeros_like(v)
    for k in range(3):np.add.at(nv,tri[:,k],cr)
    nv/=np.linalg.norm(nv,axis=1,keepdims=True)+1e-12
    area=np.linalg.norm(cr,axis=1);pick=rng.choice(len(tri),count,p=area/area.sum())
    s=np.sqrt(rng.random((count,1)));t=rng.random((count,1));w=(1-s,s*(1-t),s*t)
    p=sum(w[k]*v[tri[pick,k]] for k in range(3));n=sum(w[k]*nv[tri[pick,k]] for k in range(3))
    return p,n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)

def hair(roots,dirs,length,tint,mat,width=.0022,steps=5,droop=(0,0,0),tip=.15,name='hair'):
    'One strand per root. `droop` bends the tips.'
    if saving and len(roots)>300:
        few=np.random.default_rng(len(roots)).permutation(len(roots))[:max(300,len(roots)//25)];n=len(roots);keep=lambda q:q[few] if len(np.shape(q)) and len(q)==n else q
        dirs,length,tint,droop,width=(keep(np.asarray(q)) for q in(dirs,length,tint,droop,width));roots=roots[few];width=np.asarray(width)*2.6
    n=len(roots);t=np.linspace(0,1,steps)[None,:,None];L=np.broadcast_to(np.asarray(length,float).reshape(-1,1,1),(n,1,1))
    d=np.broadcast_to(np.asarray(droop,float),(n,3))[:,None]
    pts=roots[:,None]+dirs[:,None]*L*t+d*L*t**2
    h=bpy.data.hair_curves.new(name);h.add_curves([steps]*n)
    h.attributes['position'].data.foreach_set('vector',pts.astype(np.float32).ravel())
    r=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')
    w=np.broadcast_to(np.asarray(width,float).reshape(-1,1),(n,1))*np.linspace(1,tip,steps)[None]
    r.data.foreach_set('value',w.astype(np.float32).ravel())
    c=h.attributes.new('tint','FLOAT_COLOR','CURVE')
    c.data.foreach_set('color',np.c_[np.broadcast_to(tint,(n,3)),np.ones(n)].astype(np.float32).ravel())
    o=bpy.data.objects.new(name,h);bpy.context.scene.collection.objects.link(o);h.materials.append(mat)
    return o

def noise(p,freq,seed=0):
    'Smooth value noise between 0 and 1.'
    q=np.asarray(p,float)*freq+seed*17.13;i=np.floor(q).astype(np.int64);f=q-i;f=f*f*(3-2*f);out=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                h=(i[:,0]+dx)*374761393+(i[:,1]+dy)*668265263+(i[:,2]+dz)*2147483647+seed*144665
                h=(h^(h>>13))*1274126177&0xffffffff;h=(h^(h>>16))&0xffffffff
                w=(f[:,0] if dx else 1-f[:,0])*(f[:,1] if dy else 1-f[:,1])*(f[:,2] if dz else 1-f[:,2])
                out=out+w*h/0xffffffff
    return out
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):
    t=np.asarray(t)[...,None];return a*(1-t)+b*t
def unit(v):return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)

def render(path):
    bpy.context.scene.render.filepath=path;bpy.ops.render.render(write_still=True)
def finish(path):
    'Render a picture, or keep the model next to it.'
    if saving:save(os.path.abspath(path[:-3]+'blend'))
    else:render(path)

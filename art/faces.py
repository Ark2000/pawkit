# Renders single props as tile faces, each fitted to its own picture.
import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bits import *
import props,land
land.view.notes=[]
out,*only=sys.argv[sys.argv.index('--')+1:]
turns=dict(can=0,duck=.5,robin=.5,snail=.0,hedgehog=.5,sailboat=.0,wagasa=.0,squirrel=.5,crab=0,gift=.45)
lean=dict(ladybug=48,scallop=20,crab=38,beachball=20,yarn=22,pumpkin=24,starfish=62,mushroomhouse=14)
for name in only:
    t=time.time()
    try:
        a=math.radians(lean.get(name,18));plate(256,256,1.,96,lean=lean.get(name,18),key=2.8,strength=1.05)
        getattr(props,name)(300,**dict(yarn=dict(color=0x9a86dd,loose=False),snail=dict(shell=0x7fc96b,skin=0xf0c090),gift=dict(color=0x3fb09a),crescent=dict(color=0xffc23d,shine=.35),glowflower=dict(color=0x8fb0ff,shine=.5)).get(name,{})).put((0,0,0),1.,turns.get(name,0));bpy.context.view_layer.update()
        q=[]
        for o in bpy.context.scene.objects:
            if o.name.startswith('part'):
                d=o.data
                if isinstance(d,bpy.types.Mesh):v=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',v)
                else:v=np.empty(len(d.attributes['position'].data)*3,np.float32);d.attributes['position'].data.foreach_get('vector',v)
                q.append(v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3])
        q=np.vstack(q);up=np.array([0,math.sin(a),math.cos(a)]);ahead=np.array([0,math.cos(a),-math.sin(a)]);x,y=q[:,0],q@up
        x0,x1,y0,y1=*np.percentile(x,[.02,99.98]),*np.percentile(y,[.02,99.98]);c=np.array([1,0,0])*(x0+x1)/2+up*(y0+y1)/2
        cam=bpy.context.scene.camera;cam.location=c-ahead*20;cam.data.ortho_scale=max(x1-x0,y1-y0)*1.06
        render(f'{out}/{name}.png');print('done',name,round(time.time()-t,1))
    except Exception as e:print('fail',name,repr(e))

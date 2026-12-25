# Puts every model on one table and saves it as models.blend, to look around in Blender.
# blender -b --python shelf.py -- <file.blend> --save
import sys,os,inspect
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
import props,bits
out=sys.argv[sys.argv.index('--')+1]
s=stage(1800,1400,-1.6,5,20,lambda x,y:np.zeros(np.broadcast(x,y).shape),96);haze(0xffffff,900,901,0);sky([(0,0xfdf3dc),(1,0xfdf3dc)],(1,.97,.93),.85);sun((.55,.75,-1),3.4)
skip={'petal','leaf','facing','flecks','star','stalk','crown','trunk','window','shingles','arch','material_glow','fence','hexa','shades2','moved'}
models=[(n,lambda f=f:f(300)) for n,f in inspect.getmembers(props,inspect.isfunction) if f.__module__=='props' and n not in skip and list(inspect.signature(f).parameters)[:1]==['px']]
models+=[(n,lambda n=n,a=a:getattr(bits,n)(300,*a)) for n,a in(('soft_star',(0xffe08a,)),('flake',(0xffffff,)),('heart',(0xff7d8e,)),('greenleaf',(0x8fcc82,)),('autumnleaf',(0xf5873d,)),('butterfly',(0xffb95c,0xf0803c,0xfff3cf)),('gull',()))]
for i,(name,make) in enumerate(models):
    model=make();first=len(bpy.data.objects);model.put((i%12*1.6-9,i//12*2+18,0));box_=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(box_)
    for o in [o for o in bpy.context.scene.collection.objects if o.name.startswith('part')]:bpy.context.scene.collection.objects.unlink(o);box_.objects.link(o);o.name=name
save(os.path.abspath(out));print(len(models),'models',os.path.getsize(out)//1024,'KB')

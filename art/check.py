# A contact sheet of props, to judge their look. blender -b --python check.py -- out.png name[:size] ...
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
import props
args=sys.argv[sys.argv.index('--')+1:];out=args[0];names=args[1:]
cols=min(6,len(names));rows=-(-len(names)//cols);W=300*cols;H=330*rows
s=stage(W,H,.5-3.5*W/H,5,14*1.,lambda x,y:np.zeros_like(x),96)
haze(0xffffff,900,901,0);sky([(0,0xfdf3dc),(1,0xfdf3dc)],(1,.97,.93),.85);sun((.55,.75,-1),3.4)
terrain(lambda x,y,z:np.repeat(rgb(0xb9dc9f)[None],len(x),0),60,90)
for i,n in enumerate(names):
    name,*opt=n.split(':');size=float(opt[0]) if opt else .75;w=size/cols
    kw=eval('dict('+opt[1]+')') if len(opt)>1 else {}
    model=getattr(props,name)(w*W,**kw);place(model,(i%cols+.5)/cols,(i//cols+.86)/rows,w,turn=float(opt[2]) if len(opt)>2 else 0)
render(out)

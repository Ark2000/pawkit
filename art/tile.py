# The felt tile: a stuffed cream top sewn onto a green back, seen from a little
# below, so that its thickness shows under the face.
# blender -b --python tile.py -- <folder> [samples] [--save]
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from board import *

LEAN=math.radians(25);TALL=1.18;THICK=.4 # one unit is the width of a tile
UNIT=320;WIDE,HIGH,TOP=1.4,1.8,.71       # the picture, in units
def frame(samples):
    s=table(round(WIDE*UNIT),HIGH,samples);s.render.resolution_y=round(HIGH*UNIT)
    ahead=np.array([0,math.cos(LEAN),math.sin(LEAN)]);up=np.array([0,-math.sin(LEAN),math.cos(LEAN)]);c=up*(TOP-HIGH/2);cam=s.camera
    from mathutils import Vector
    cam.location=c-ahead*20;cam.rotation_euler=Vector(ahead).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=HIGH
    light((0,-3,-6),(0,0,0),210,4,(1,.96,.9));light((0,-9,2),(0,0,0),260,7)
def ring(inset,r=.135,steps=26):
    hx,hz=.487-inset,TALL/2/math.cos(LEAN)-.013-inset;r=min(max(r-inset*.8,.02),hx,hz);a=np.linspace(0,math.pi/2,steps);out=[]
    for sx,sz,o in((1,1,0),(1,-1,1),(-1,-1,2),(-1,1,3)):
        t=a+o*math.pi/2;out.append(np.c_[sx*(hx-r)+np.sin(t)*r,sz*(hz-r)+np.cos(t)*r])
    return np.vstack(out)
def box(front,back,bevel,dome):
    'A cushion between two depths with a rolled edge.'
    rows=[]
    for d in np.linspace(.4865,bevel,18):rows.append((d,front-dome*(1-(1-min(1,(d-bevel)/.3))**2)))
    for t in np.linspace(0,math.pi/2,10)[1:]:rows.append((bevel*(1-math.sin(t)),front+bevel*(1-math.cos(t))))
    for t in np.linspace(0,math.pi/2,8):rows.append((bevel*(1-math.cos(t)),back-bevel*(1-math.sin(t))))
    v=np.vstack([np.c_[q[:,0],np.full(len(q),y),q[:,1]] for q,y in((ring(d),y) for d,y in rows)]);n=len(ring(0));f=grid(len(rows),n);f=[q[::-1] for q in f];f.append(tuple(range(n)));return v,f
def tile(path,samples):
    frame(samples);m=Model();top=box(0,.245,.075,.02);back=box(.215,THICK,.06,0)
    m.mesh(top,felt(0xfffaf0,sheen=.5));m.mesh(back,felt(0x9ad68e,sheen=.5))
    fuzz(m,top,0xfffdf8,UNIT,5,.22,width=.8,wild=.8,much=.05,most=70000);fuzz(m,back,0xaee6a2,UNIT,5,.3,width=.9,wild=.8,most=60000)
    # Stitches along the edge of the face.
    o=ring(.07);way=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([o,o[:1]]),axis=0).T))];q=np.vstack([o,o[:1]]);count=38;thread=felt(0xe9bd84,.8)
    for j in range(count):
        t=(j+np.linspace(.18,.8,9))/count*way[-1];m.mesh(tube(np.c_[np.interp(t,way,q[:,0]),-.004-.014*np.sin(np.linspace(0,np.pi,9)),np.interp(t,way,q[:,1])],.0072,8),thread)
    m.put((0,0,0));finish(path)
if __name__=='__main__':
    out,*more=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--save'];tile(out+'/tile.png',int(more[0]) if more else 192)

# tiles.py <folder from tile.py> <folder from faces.py>: writes docs/tiles, the
# felt tiles with their shade and glow, and rows of faces, cats and eyes.
import sys,os,json
import numpy as np
from PIL import Image,ImageFilter,ImageChops
from quilt import fit
body,faces=sys.argv[1:3];here=os.path.dirname(os.path.abspath(__file__));out=here+'/../docs/tiles/';os.makedirs(out,exist_ok=True)
def write(im,name,**how):im.save(out+name+'.webp',method=6,**how);print(name,im.size,os.path.getsize(out+name+'.webp')//1024,'KB')
def flat(mask,color,much=1.):
    im=Image.new('RGBA',mask.size,(*color,0));im.putalpha(mask.point(lambda a:round(a*much)));return im
def moved(mask,y):m=Image.new('L',mask.size);m.paste(mask,(0,y));return m
quilt=Image.open(here+'/../docs/quilt.webp').convert('RGBA');at=json.load(open(here+'/../kit/quilt.json'))
def piece(name):x,y,w=at[name];return quilt.crop((x,y,x+w,y+w))

tile=Image.open(body+'/tile.png').convert('RGBA');solid=tile.getchannel('A');W=(252,324);base=Image.new('RGBA',tile.size)
for y,blur,much in((26,20,.34),(9,7,.36)):base.alpha_composite(flat(moved(solid,y).filter(ImageFilter.GaussianBlur(blur)),(52,56,24),much))
base.alpha_composite(tile);write(base.resize(W,Image.LANCZOS),'tile',quality=90)
write(flat(solid,(112,78,58),.31).resize(W,Image.LANCZOS),'shade',quality=80)
wide=solid.filter(ImageFilter.MaxFilter(11));rim=ImageChops.subtract(wide.filter(ImageFilter.GaussianBlur(1.5)),solid.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.GaussianBlur(3)))
glow=flat(wide.filter(ImageFilter.GaussianBlur(13)),(255,205,80),.85);hole=np.asarray(glow).copy();hole[...,3]=(hole[...,3]*(1-np.asarray(solid)/255.)).astype(np.uint8);glow=Image.fromarray(hole);glow.alpha_composite(flat(rim,(255,176,38)));write(glow.resize(W,Image.LANCZOS),'glow',quality=88)

# Every face fills its cell equally well and throws a little shadow on the felt.
first=['daisy','sakura','mushroom','maple','snow','star','acorn','beachball','can','gift','hedgehog','hive','ladybug','pumpkin','sailboat','squirrel','yarn','snail','clover','wagasa','scallop','tulip'];C=144
order=first+['basket','books','bucket','cabin','campfire','candycane','coral','crab','crescent','duck','glowflower','jar','lantern','lighthouse','luckycat','mailbox','mushroomhouse','pagoda','palm','paperlantern','pinwheel','robin','sandcastle','sheep','sled','snowman','starfish','syrup','teabench','telescope','torii','windmill','xmastree']
own=dict(daisy='bloom-5-0',sakura='bloom-6-0',mushroom='bloom-8-0',maple='bloom-9-0',snow='bloom-10-0',star='bloom-11-0')
def cell(name):
    im=piece(own[name]) if name in own else Image.open(f'{faces}/{name}.png').convert('RGBA');a=np.asarray(im.getchannel('A'))>90;y,x=np.where(a);x0,x1,y0,y1=x.min(),x.max()+1,y.min(),y.max()+1
    w,h=x1-x0,y1-y0;side=max(w,h,(w*h)**.5*1.16);cx,cy=(x0+x1)/2,(y0+y1)/2;s=side*C/(C-14)/2;im=fit(im.crop(tuple(round(v) for v in(cx-s,cy-s,cx+s,cy+s))),C)
    one=flat(moved(im.getchannel('A'),4).filter(ImageFilter.GaussianBlur(3)),(120,78,40),.42);one.alpha_composite(im);return one
# faces.webp is one row of the first 22, still used by older games. gallery.webp
# has all of them, eleven to a row. Neither may change, new faces need a new sheet.
def sheet(names,wide,name):
    im=Image.new('RGBA',(C*wide,C*-(-len(names)//wide)))
    for k,n in enumerate(names):im.paste(cell(n),(k%wide*C,k//wide*C))
    write(im,name,quality=88)
if '--gallery' in sys.argv:sheet(order,11,'gallery');names=json.load(open(here+'/../kit/tiles.json'));names['gallery']=order;json.dump(names,open(here+'/../kit/tiles.json','w',newline='\n'),separators=(',',':'));sys.exit()
sheet(first,22,'faces')
coats=['orange','siamese','calico','tuxedo','gray','cream','brown'];row=Image.new('RGBA',(288*7,288))
for k,name in enumerate(coats):row.paste(fit(piece('cat-'+name),288),(k*288,0))
write(row,'cats',quality=88)
row=Image.new('RGBA',(128,64))
for k,name in enumerate(('eye','lid')):row.paste(fit(piece(name),64),(k*64,0))
write(row,'eyes',quality=90)
json.dump(dict(faces=first,coats=coats,gallery=order),open(here+'/../kit/tiles.json','w',newline='\n'),separators=(',',':'))

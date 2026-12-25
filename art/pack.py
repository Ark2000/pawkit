# pack.py <folder with landscapes> <folder with small pictures>: compress everything
# for the web. Also notes the colors shown while a landscape loads, where the
# lively spots are, and where each small picture lies on the common sheet.
import sys,os,json,glob
import numpy as np
from PIL import Image,ImageFilter
lands,bits=sys.argv[1:3];here=os.path.dirname(os.path.abspath(__file__));out=os.path.join(here,'..','docs');wash,spots,sheet={},{},[]
def note(name,data):json.dump(data,open(f'{here}/../kit/{name}.json','w',newline='\n'),separators=(',',':'))
def clean(im):
    'Round off nearly invisible and nearly solid pixels.'
    a=np.asarray(im.convert('RGBA')).copy();a[a[...,3]<4]=0;return Image.fromarray(a)
for n in range(5,12):
    wash[n]={};spots[n]={}
    for shape in('tall','wide'):
        f=f'{lands}/{n}-{shape}';im=Image.open(f+'.png').convert('RGB');w,h=im.size;spots[n][shape]=json.load(open(f+'.json'))
        # The board hides most of the middle, so that part may be softer.
        soft=im.filter(ImageFilter.GaussianBlur(w/900 if shape=='tall' else w/1200));y,x=np.mgrid[0:h,0:w]/np.array([h,w])[:,None,None]
        m=np.clip((y-.36)/.06,0,1)*np.clip((.74-y)/.05,0,1) if shape=='tall' else np.clip((.15-np.abs(x-.5))/.04,0,1)*np.clip((y-.2)/.05,0,1)
        im=Image.composite(soft,im,Image.fromarray((m*255).astype(np.uint8)));im.save(f'{out}/land/{n}-{shape}.webp',quality=76,method=6)
        wash[n][shape]=['#%02x%02x%02x'%tuple(c) for c in np.asarray(im.resize((1,8),Image.BOX))[:,0]];print(n,shape,os.path.getsize(f'{out}/land/{n}-{shape}.webp')//1024,'KB')
    cells=[]
    for k in range(3):
        a=np.asarray(clean(Image.open(f'{bits}/plant-{n}-{k}.png'))).astype(float)
        # Shadows fade out before they reach the edge.
        h,w=a.shape[:2];x=np.arange(w)/w;dark=(a[...,:3].max(-1)<40)[...,None];fade=np.clip(np.minimum(x,1-x)/.2,0,1)[None,:,None];a[...,3:]*=np.where(dark,fade**.8,1);im=Image.fromarray(a.astype(np.uint8))
        cell=Image.new('RGBA',(240,320));cell.paste(im,(0,(320-im.height)//2));cells.append(cell)
    row=Image.new('RGBA',(720,320))
    for k,c in enumerate(cells):row.paste(c,(k*240,0))
    row.save(f'{out}/plants/{n}.webp',quality=84,method=6)
for shape in('tall','wide'):sheet.append(('sails-'+shape,clean(Image.open(f'{lands}/5-{shape}-sails.png'))))
for f in glob.glob(bits+'/*.png'):
    name=os.path.basename(f)[:-4]
    if not name.startswith('plant'):sheet.append((name,clean(Image.open(f))))
# Light: soft glows, a glint, the ray of the lighthouse and a shooting star.
def light(w,h,color,strength):
    y,x=np.mgrid[0:h,0:w]+.5;a=np.zeros((h,w,4));a[...,:3]=color;a[...,3]=np.clip(strength(x,y),0,1)*255;return Image.fromarray((a+.5).astype(np.uint8))
def soft(x,y):return np.interp(np.hypot(x-48,y-48)/48,[0,.18,.45,.75,1],[1,.72,.24,.06,0])
for name,color in(('warm',(255,214,120)),('pale',(255,247,214)),('fire',(255,170,70))):sheet.append(('glow-'+name,light(96,96,color,soft)))
sheet.append(('glint',light(64,64,(255,253,240),lambda x,y:(1-(np.sqrt(np.abs(x-32)/31)+np.sqrt(np.abs(y-32)/31)))*9)))
sheet.append(('ray',light(256,96,(255,240,190),lambda x,y:.62*(1-x/256)*np.clip((2+x*.148-np.abs(y-48))/(3+x*.05)+.5,0,1)*np.clip(x/6,0,1))))
sheet.append(('streak',light(256,16,(255,250,225),lambda x,y:.95*x/256*np.clip(.6+x*.0105-np.abs(y-8),0,1)*np.clip((254-x)/3,0,1))))
sheet.sort(key=lambda s:(-s[1].height,s[0]));x=y=tall=0;at={};page=Image.new('RGBA',(1536,2048))
for name,im in sheet:
    if x+im.width>1536:x=0;y+=tall+2;tall=0
    page.paste(im,(x,y));at[name]=[x,y,im.width,im.height];x+=im.width+2;tall=max(tall,im.height)
page=page.crop((0,0,1536,y+tall));page.save(out+'/bits.webp',quality=88,method=6);print('sheet',page.size,os.path.getsize(out+'/bits.webp')//1024,'KB')
note('wash',wash);note('spots',spots);note('atlas',at)

# cloth.py <folder from ui.py> <folder from cats.py>: turns the cushions into
# light and shade that lie over any color, and writes docs/ui.
import sys,os
import numpy as np
from PIL import Image
from quilt import fit
ui,cats=sys.argv[1:3];out=os.path.dirname(os.path.abspath(__file__))+'/../docs/ui/';os.makedirs(out,exist_ok=True)
def write(im,name,**how):im.save(out+name+'.webp',method=6,**how);print(name,im.size,os.path.getsize(out+name+'.webp')//1024,'KB')
def shade(name,strength,middle):
    'Darker than the middle becomes brown, lighter becomes white.'
    a=np.asarray(Image.open(f'{ui}/{name}.png').convert('RGBA')).astype(float)/255;s=a[...,:3].mean(-1);n=len(s);base=np.median(s) if middle is None else s[n//2-middle:n//2+middle,n//2-middle:n//2+middle].mean();r=s/base
    dark=np.clip((1-r)*strength*1.35,0,.85);light=np.clip((r-1)*strength*1.5,0,.8);b=np.zeros((*s.shape,4));b[...,:3]=np.where((r<1)[...,None],np.array([128,66,30])/255,1);b[...,3]=np.where(r<1,dark,light)
    # Behind the edge lies nothing, so its color carries on.
    b[...,3]*=np.clip((a[...,3]-.5)*2,0,1);return Image.fromarray((b*255+.5).astype(np.uint8))
for name in('cushion','pill','label','panel','cord'):write(shade(name,1.15,3),name,lossless=True)
write(shade('weave',.42,None),'weave',lossless=True)
for name in('heart-0','heart-1'):write(fit(Image.open(f'{ui}/{name}.png'),128),name,quality=90)
write(fit(Image.open(ui+'/knob.png'),96),'knob',quality=90)
row=Image.new('RGBA',(7*128,128))
for n in range(5,12):row.paste(fit(Image.open(f'{ui}/paw-{n}.png'),128),((n-5)*128,0))
write(row,'paws',quality=90)
head=Image.open(cats+'/cat-orange.png').convert('RGBA');w=head.width;eye=fit(Image.open(cats+'/eye.png'),round(w*.2/1.1))
for side in(-1,1):head.alpha_composite(eye,(round(w/2+side*.15/1.1*w-eye.width/2),round(w/2-.012/1.1*w-eye.width/2)))
write(fit(head.crop((w//14,w//14,w-w//14,w-w//14)),128),'cat',quality=90)
# The arm fades out below.
im=np.asarray(fit(Image.open(ui+'/hand.png'),256)).copy();im[...,3]=(im[...,3]*np.clip((250-np.arange(256))/90,0,1)[:,None]).astype(np.uint8);write(Image.fromarray(im),'hand',quality=90)

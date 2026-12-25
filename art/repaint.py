# repaint.py <folder with old PNGs> <folder with repainted PNGs>: takes pictures
# that an image model painted over the renders of scenes.py. Brings their light
# and color part of the way back to the render, sharpens what had to be scaled
# up, and saves docs/land/<place>-<shape>-2.webp and kit/wash.json. The spots of
# smoke, sails and lamps stay valid only when nothing has moved.
import os,sys,json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image,ImageFilter
here=os.path.dirname(os.path.abspath(__file__));old,new=sys.argv[1:3]
def low(a):
    h,w=a.shape[:2];return np.stack([np.asarray(Image.fromarray(a[...,c].astype(np.uint8)).resize((w//8,h//8),Image.BOX).filter(ImageFilter.GaussianBlur(19)).resize((w,h),Image.BICUBIC)).astype(np.float32) for c in range(3)],-1)
def paint(job):
    n,shape=job;a=Image.open(f'{old}/{n}-{shape}.png').convert('RGB');b=Image.open(f'{new}/{n}-{shape}.png').convert('RGB').resize(a.size,Image.LANCZOS)
    a,b=(np.asarray(im.convert('YCbCr')).astype(np.float32) for im in (a,b))
    # The ground of the tall pictures came out darker, so they go back further.
    b=np.clip(b+(low(a)-low(b))*(.45 if shape=='tall' else .3)+.5,0,255).astype(np.uint8)
    im=Image.merge('YCbCr',[Image.fromarray(b[...,c]) for c in range(3)]).convert('RGB').filter(ImageFilter.UnsharpMask(1.4,45,2))
    f=f'{here}/../docs/land/{n}-{shape}-2.webp';im.save(f,quality=82,method=6);print(n,shape,os.path.getsize(f)//1024,'KB')
    return ['#%02x%02x%02x'%tuple(c) for c in np.asarray(im.resize((1,8),Image.BOX))[:,0]]
jobs=[(n,s) for n in range(5,12) for s in ('tall','wide')]
with ThreadPoolExecutor(6) as pool:wash=dict(zip(jobs,pool.map(paint,jobs)))
json.dump({n:{s:wash[n,s] for s in ('tall','wide')} for n in range(5,12)},open(here+'/../kit/wash.json','w',newline='\n'),separators=(',',':'))

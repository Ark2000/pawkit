# longs.py <folder from long.py> <folder from cats.py>: saves every long cat as a
# small picture of its own, because a game shows only a few of them at a time, a
# soft shadow for every shape at half the size, and one strip of round heads.
import sys,os,json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image,ImageFilter
from quilt import fit
UNIT,PAD=120,.2
def scale(im,w,h):
    'Like fit() of quilt.py for any proportions.'
    a=np.asarray(im.convert('RGBA')).astype(np.float32)/255;a[...,:3]*=a[...,3:]
    b=np.stack([np.asarray(Image.fromarray(a[...,k]).resize((w,h),Image.LANCZOS)) for k in range(4)],-1)
    al=np.clip(b[...,3:],0,1);b=np.concatenate([np.clip(b[...,:3]/np.maximum(al,1e-4),0,1),al],-1);b[b[...,3]<.012]=0
    return Image.fromarray((b*255+.5).astype(np.uint8))
if __name__=='__main__':
    cats,heads=sys.argv[1:3];here=os.path.dirname(os.path.abspath(__file__));book=here+'/../kit/long.json';out=here+'/../docs/long/'
    os.makedirs(out,exist_ok=True);data=json.load(open(book));coats=['orange','siamese','calico','tuxedo','gray','cream','brown','white','lilac']
    size={k:tuple(round((max(p[a] for p in s)+1+2*PAD)*UNIT) for a in (0,1)) for k,s in data['shapes'].items() if len(s)>1}
    def cat(job):
        coat,k=job;im=scale(Image.open(f'{cats}/{coat}-{k}.png'),*size[k]);im.save(f'{out}{coat}-{k}.webp',quality=86,method=6)
        if coat==coats[0]:
            dark=Image.new('RGBA',im.size,(59,32,16,0));dark.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(9)));dark.resize((im.width//2,im.height//2),Image.BILINEAR).save(f'{out}shade-{k}.webp',quality=70,method=6)
        return os.path.getsize(f'{out}{coat}-{k}.webp')
    with ThreadPoolExecutor(6) as pool:sizes=list(pool.map(cat,[(c,k) for c in coats for k in size]))
    print(len(sizes),'cats',sum(sizes)//1024,'KB')
    # The first seven heads are already on the sheet of the tiles.
    row=Image.open(here+'/../docs/tiles/cats.webp').convert('RGBA');n=row.height;strip=Image.new('RGBA',(9*n,n));strip.paste(row,(0,0))
    for k,c in enumerate(coats[7:]):strip.paste(fit(Image.open(f'{heads}/cat-{c}.png'),n),((7+k)*n,0))
    strip.save(out+'heads.webp',quality=88,method=6);print('heads',strip.size,os.path.getsize(out+'heads.webp')//1024,'KB')
    json.dump({'coats':coats,'pad':PAD,'shapes':data['shapes']},open(book,'w',newline='\n'),separators=(',',':'))

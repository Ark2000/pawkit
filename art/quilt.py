# quilt.py <folder from board.py> <folder from cats.py>: packs the pictures of
# the board on one sheet, docs/quilt.webp, and notes where each one lies.
import sys,os,json,glob
import numpy as np
from PIL import Image
def fit(im,size):
    'Scale with the color weighted by how solid it is, so no edge turns dark.'
    a=np.asarray(im.convert('RGBA')).astype(np.float32)/255;a[...,:3]*=a[...,3:];b=np.stack([np.asarray(Image.fromarray(a[...,k]).resize((size,size),Image.LANCZOS)) for k in range(4)],-1);al=np.clip(b[...,3:],0,1);b=np.concatenate([np.clip(b[...,:3]/np.maximum(al,1e-4),0,1),al],-1);b[b[...,3]<.012]=0;return Image.fromarray((b*255+.5).astype(np.uint8))
if __name__=='__main__':
    board,cats=sys.argv[1:3];here=os.path.dirname(os.path.abspath(__file__));sheet=[]
    for f in glob.glob(board+'/*.png'):im=Image.open(f);sheet.append((os.path.basename(f)[:-4],fit(im,im.width)))
    for f in glob.glob(cats+'/*.png'):
        name=os.path.basename(f)[:-4];im=Image.open(f);w=im.width
        # Only the middle of a tail picture holds the tail.
        if name.startswith('tail'):im=im.crop((w//5,w//5,w-w//5,w-w//5))
        sheet.append((name,fit(im,{'cat':384,'tail':240}.get(name.split('-')[0],96))))
    sheet.sort(key=lambda s:(-s[1].height,s[0]));x=y=tall=0;at={};page=Image.new('RGBA',(2048,4096))
    for name,im in sheet:
        if x+im.width>2048:x=0;y+=tall+2;tall=0
        page.paste(im,(x,y));at[name]=[x,y,im.width];x+=im.width+2;tall=max(tall,im.height)
    page=page.crop((0,0,2048,y+tall));out=here+'/../docs/quilt.webp';page.save(out,quality=88,method=6);print('quilt',page.size,os.path.getsize(out)//1024,'KB')
    json.dump(at,open(here+'/../kit/quilt.json','w',newline='\n'),separators=(',',':'))

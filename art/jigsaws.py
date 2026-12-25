# jigsaws.py <renders of jigsaw.py> <pawsaw>: packs the puzzle pictures, the open eyes and faces.json.
import sys,os,json
import numpy as np
from PIL import Image
src,out=sys.argv[1:3];faces={};P=280
for place in range(5,12):
    for k in 'abc':
        id=f'{place}{k}';a,b=(Image.open(f'{src}/{id}{x}.png').convert('RGB') for x in('','-awake'));W=a.width
        a.save(f'{out}/docs/pictures/{id}.webp',quality=86,method=6);a.resize((300,300),Image.LANCZOS).save(f'{out}/docs/pictures/{id}-small.webp',quality=80,method=6)
        list_=sorted([m[1:] for m in json.load(open(f'{src}/{id}.json')) if m[0]=='face']);faces[id]=list_;strip=Image.new('RGBA',(P*len(list_),P))
        # The eyes and what is around them, with a soft edge.
        y,x=np.mgrid[-1:1:P*1j,-1:1:P*1j];soft=Image.fromarray((np.clip((1-np.maximum(abs(x),abs(y)))*7,0,1)*255).astype('uint8'))
        for i,(u,v,r) in enumerate(list_):
            box=[(u-r)*W,(v-r)*W,(u+r)*W,(v+r)*W];q=b.crop([round(c) for c in box]).resize((P,P),Image.LANCZOS);q.putalpha(soft);strip.paste(q,(P*i,0))
        strip.save(f'{out}/docs/pictures/{id}-eyes.webp',quality=84,method=6)
        d=np.abs(np.asarray(a,float)-np.asarray(b,float)).max(2)>40;print(id,len(list_),'cats',[f'{int(c)}' for c in (d.sum(),)],os.path.getsize(f'{out}/docs/pictures/{id}.webp')//1024,'KB')
open(out+'/faces.json','w',newline='\n').write('{\n'+',\n'.join(f' "{k}":{json.dumps(v,separators=(",",":"))}' for k,v in faces.items())+'\n}\n')

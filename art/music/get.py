"""Downloads the recordings into samples/ and measures them: index.json for band.py, meas.json for maple.py."""
import json,re,os,subprocess,urllib.parse,urllib.request
V,C='sgossner/VSCO-2-CE','sgossner/VCSL'
want=dict(
 flute=(V,r'Woodwinds/Flute/susvib/'),clarinet=(V,r'Woodwinds/Clarinet/susLong/.*_v[12]_rr1'),bassoon=(V,r'Woodwinds/Bassoon/stac/.*_v1_rr1'),
 cellopizz=(V,r'Cello Section/pizzT/.*_v[12]_RR'),violapizz=(V,r'Viola Section/pizz/.*_v1_rr'),violas=(V,r'Viola Section/susvib/.*_v1_'),
 violins=(V,r'Violin Section/susVib/.*_v1'),piano=(V,r'Keys/Upright Piano/Player_dyn1_rr1'),
 harp=(C,r'Folk Harp/.*Normal.*_v[12]_RR1'),zither=(C,r'Dan Tranh/Normal/.*_mf_1'),recorder=(C,r'Baroque Tenor Recorder/SusVib/'),
 vibes=(C,r'Vibraphone/Soft Mallets/'),marimba=(C,r'Struck Idiophones/Marimba/.*soft'),glock=(C,r'Struck Idiophones/Glockenspiel/.*soft'),
 epiano=(C,r'TX81Z/FM Piano/.*_vl[12]'),shaker=(C,r'Shaker, Large/'),
 cello=('sfzinstruments/karoryfer-bigcat.cello',r'Samples/sus/.*_(p|mp|mf)_\w+\.wav$'),
 bass=('sfzinstruments/dsmolken.double-bass',r'^pizz/pizz_[a-g][s#b]?\d_[pm][ab]\.wav$'))
if __name__=='__main__':
    trees={}; lines=[]
    for kind,(repo,rx) in want.items():
        if repo not in trees: trees[repo]=json.load(urllib.request.urlopen(f'https://api.github.com/repos/{repo}/git/trees/HEAD?recursive=1'))['tree']
        os.makedirs('samples/'+kind,exist_ok=True)
        for x in trees[repo]:
            p=x['path']
            if x['type']=='blob' and p.lower().endswith('.wav') and re.search(rx,p):
                lines.append(f'url="https://raw.githubusercontent.com/{repo}/HEAD/{urllib.parse.quote(p)}"\noutput="samples/{kind}/{p.split("/")[-1].replace("#","s")}"\n')
    open('get.txt','w').write(''.join(lines)); print(len(lines),'recordings')
    subprocess.run(['curl','-sfZ','--parallel-max','24','-K','get.txt'],check=True)
    G='https://freepats.zenvoid.org/Guitar/'
    # The .7z needs a tar with libarchive, as on Windows and macOS.
    tar='C:/Windows/System32/tar.exe' if os.name=='nt' else 'tar'
    for kind,url in(('nylon','SpanishClassicalGuitar/SpanishClassicalGuitar-SFZ+FLAC-20190618.7z'),('guitar','FSS-SteelStringGuitar/FSS-SteelStringGuitar-SFZ-20200521.tar.xz')):
        os.makedirs('samples/'+kind,exist_ok=True); f='samples/'+url.split('/')[-1]
        subprocess.run(['curl','-sf','-o',f,G+url],check=True); subprocess.run([tar,'-xf',f,'-C','samples/'+kind],check=True)
    import measure; measure.main()

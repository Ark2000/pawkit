// Small synthesized instruments. Everything here is a plain array of samples,
// so notes are exact in pitch and add nothing to the download.
// Partials are [ratio, level, seconds until silent].
export const voices={
  kalimba:{attack:.003,partials:[[1,1,1.5],[2,.07,.5],[5.4,.07,.13]],knock:.05},
  koto:{attack:.002,partials:[[1,1,1.6],[2,.42,1.1],[3,.26,.75],[4,.11,.5],[5,.08,.35],[6,.04,.25]],knock:.03},
  vibes:{attack:.005,partials:[[1,1,2.1],[4,.12,.6],[10,.012,.15]],tremble:[4.6,.14]},
  marimba:{attack:.003,partials:[[1,1,.85],[3.93,.17,.15],[9.24,.03,.05]],knock:.09},
  guitar:{attack:.004,partials:[[1,1,1.9],[2,.36,1.2],[3,.15,.8],[4,.07,.5],[5,.03,.3]],knock:.03},
  musicbox:{attack:.002,partials:[[1,1,2],[2.01,.06,.8],[3.98,.12,.5],[6.3,.03,.2]],knock:.02},
  glass:{attack:.022,partials:[[1,1,2.5],[1.004,.6,2.5],[2.003,.16,1.4],[3.01,.05,.8]]}
}
const pitch=midi=>440*2**((midi-69)/12)
// A repeatable generator keeps textures identical on every device.
function noise(seed){
  return ()=>(seed=seed*16807%2147483647)/1073741823.5-1
}

export function tone(name,midi,rate){
  const {attack,partials,knock=0,tremble}=voices[name]
  const f=pitch(midi),long=(440/f)**.35
  const data=new Float32Array(Math.ceil(rate*partials[0][2]*long))
  for(const [ratio,level,seconds] of partials){
    const hz=f*ratio
    if(hz>9000)continue
    // A decaying rotation is much cheaper than one sine per sample.
    const w=2*Math.PI*hz/rate,decay=10**(-3/(seconds*long*rate))
    const c=Math.cos(w)*decay,s=Math.sin(w)*decay,end=Math.min(data.length,seconds*long*rate)
    let x=level*(1-hz/12000),y=0
    for(let i=0;i<end;i++){
      data[i]+=y
      const next=x*c-y*s
      y=x*s+y*c;x=next
    }
  }
  const rand=noise(midi*97+7),rise=attack*rate
  let soft=0
  for(let i=0;i<rate*.012;i++){
    soft+=(rand()-soft)*.22
    data[i]+=soft*knock*6*Math.exp(-i/(rate*.0022))
  }
  let peak=0
  for(let i=0;i<data.length;i++){
    if(i<rise)data[i]*=.5-.5*Math.cos(Math.PI*i/rise)
    if(tremble)data[i]*=1-tremble[1]*(.5-.5*Math.cos(2*Math.PI*tremble[0]*i/rate))
    peak=Math.max(peak,Math.abs(data[i]))
  }
  const fade=rate*.03
  for(let i=0;i<data.length;i++)data[i]*=.5/peak*Math.min(1,(data.length-i)/fade)
  return data
}

// A cat purrs at about 26 beats a second, louder while breathing out. The upper
// resonances carry that flutter on phone speakers, which drop the low rumble.
export function purr(rate){
  const breath=2.3,data=new Float32Array(Math.round(rate*breath)),rand=noise(4711)
  let t=0
  while(t<breath-.05){
    const out=t>.95,hz=out?25:28
    const edge=out?(t-.95)/(breath-.95):t/.95
    const swell=Math.sin(Math.PI*edge)**.7*(out?1:.55)
    const start=Math.floor(t*rate)
    for(const [f,level,seconds] of [[70,.5,.05],[165,.75,.036],[350,1,.028],[620,.85,.02],[990,.5,.013],[1550,.24,.008]]){
      const w=2*Math.PI*f*(1+rand()*.05)/rate,size=level*swell*(1+rand()*.22)
      for(let i=0;i<seconds*rate&&start+i<data.length;i++){
        const fall=1-i/(seconds*rate)
        data[start+i]+=Math.sin(w*i)*size*fall*fall*Math.min(1,i/(rate*.0025))
      }
    }
    t+=(1+rand()*.05)/hz
  }
  let peak=0
  for(const v of data)peak=Math.max(peak,Math.abs(v))
  for(let i=0;i<data.length;i++)data[i]*=.5/peak
  return data
}

// Reverb tail of a small warm room. High frequencies die away first.
export function room(rate,seconds=1.9){
  return [11,29].map(seed=>{
    const data=new Float32Array(Math.round(rate*seconds)),rand=noise(seed*7919)
    let soft=0,open=0,level=0
    for(let i=0;i<data.length;i++){
      if(i%48===0){
        const t=i/data.length
        open=.5-.42*t;level=(1-t)**2.6*Math.min(1,i/(rate*.012))
      }
      soft+=(rand()-soft)*open
      data[i]=soft*level
    }
    return data
  })
}

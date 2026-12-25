import meow from './sfx/cat.wav'
import {tone,purr,room} from './voices.js'
import {scale,near,voice,melody} from './tune.js'

// No partial goes above 9 kHz, so half the usual sample rate is plenty.
const middle=74,mewHz=780,noteRate=24000
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v))
const Context=globalThis.AudioContext||globalThis.webkitAudioContext

// `song` reports the position in the current track, so notes follow its chords.
// `make` lets tests render the same graph offline.
export function sound(settings,song=()=>0,make=()=>new Context({latencyHint:'interactive'})){
  let ctx,effects,space,mew,rumble,furnished=false,size=5
  const active=new Set(),notes=new Map(),tune=melody()

  function build(){
    try{ctx=make()}catch{return}
    const squeeze=ctx.createDynamicsCompressor()
    squeeze.threshold.value=-16;squeeze.ratio.value=5;squeeze.attack.value=.004;squeeze.release.value=.18
    effects=ctx.createGain();space=ctx.createGain()
    effects.connect(squeeze).connect(ctx.destination)
    volume()
    // The first touch should sound at once. The rest can follow a moment later.
    setTimeout(furnish,120)
  }
  function furnish(){
    const [left,right]=room(ctx.sampleRate),buffer=ctx.createBuffer(2,left.length,ctx.sampleRate)
    buffer.copyToChannel(left,0);buffer.copyToChannel(right,1)
    const hall=ctx.createConvolver(),tail=ctx.createGain()
    hall.buffer=buffer
    tail.gain.value=.34
    space.connect(hall).connect(tail).connect(effects)
    furnished=true;warm()
  }
  function unlock(force=false){
    if(!Context||(settings.muted&&!ctx&&!force))return
    if(!ctx)build()
    if(ctx&&ctx.state!=='running'&&!document.hidden)ctx.resume?.().catch(()=>{})
  }
  for(const event of ['pointerdown','touchend','keydown']){
    document.addEventListener(event,()=>unlock(),{capture:true,passive:true})
  }
  document.addEventListener('visibilitychange',()=>{
    if(!ctx)return
    if(document.hidden){stop();ctx.suspend().catch(()=>{})}
    else ctx.resume().catch(()=>{})
  })
  function volume(){
    if(!ctx)return
    effects.gain.setTargetAtTime(settings.muted?0:settings.sfx/100,ctx.currentTime,.01)
  }
  function stop(){
    for(const source of active)try{source.stop()}catch{}
    active.clear();rumble=null
  }
  const ready=()=>{
    if(settings.muted||document.hidden)return false
    unlock()
    return !!ctx
  }
  function buffer(name,midi){
    const key=name+midi
    if(!notes.has(key)){
      const data=tone(name,midi,noteRate),made=ctx.createBuffer(1,data.length,noteRate)
      made.copyToChannel(data,0)
      notes.set(key,made)
    }
    return notes.get(key)
  }
  // Render notes while idle, the theme's own first, so playing costs nothing.
  function warm(){
    const lists=[...new Map([0,4,8,12].map(s=>scale(size,s)).map(list=>[list.join(),list])).values()]
    const wanted=[[voice(size),-9,9],['musicbox',0,8],['glass',-4,6],['kalimba',2,7],['guitar',-3,3],['marimba',-5,-4]]
    const queue=wanted.flatMap(([name,from,to])=>lists.flatMap(list=>{
      const at=near(list,middle)
      return list.slice(Math.max(0,at+from),at+to+1).map(midi=>[name,midi])
    }))
    const later=globalThis.requestIdleCallback||(f=>setTimeout(f,30)),now=size
    const next=()=>{
      if(!queue.length||now!==size)return
      buffer(...queue.shift());later(next)
    }
    later(next)
  }
  function start(source,gain,pan,delay,wet){
    // A long sweep can stack many ringing notes. Let the oldest go.
    if(active.size>34){
      const oldest=active.values().next().value
      active.delete(oldest);try{oldest.stop()}catch{}
    }
    const level=ctx.createGain(),side=ctx.createStereoPanner()
    level.gain.value=gain
    side.pan.value=clamp(pan*.7,-1,1)
    source.connect(level).connect(side)
    side.connect(effects)
    if(wet){
      const send=ctx.createGain()
      send.gain.value=wet
      side.connect(send).connect(space)
    }
    active.add(source)
    source.onended=()=>{active.delete(source);side.disconnect()}
    source.start(ctx.currentTime+delay)
    return level
  }
  function ring(midi,gain,{pan=0,delay=0,wet=.55,name=voice(size),short}={}){
    const source=ctx.createBufferSource()
    source.buffer=buffer(name,midi)
    const level=start(source,name==='marimba'?gain*1.4:gain,pan,delay,wet)
    if(short)level.gain.setTargetAtTime(0,ctx.currentTime+delay+short*.3,short*.4)
  }
  const ladder=()=>scale(size,song())
  const step=(list,k)=>list[clamp(near(list,middle)+k,0,list.length-1)]
  const run=(steps,gap,gain,options={})=>{
    const list=ladder()
    steps.forEach((k,i)=>ring(step(list,k),gain,{...options,delay:(options.delay||0)+i*gap,pan:options.sweep?options.sweep*(i/(steps.length-1)*2-1):options.pan}))
  }
  async function kitten(midi,gain,pan,delay){
    mew??=ctx.decodeAudioData(meow.slice().buffer).catch(()=>null)
    const clip=await mew
    if(!clip||settings.muted||document.hidden)return
    const source=ctx.createBufferSource()
    source.buffer=clip
    source.playbackRate.value=clamp(440*2**((midi-69)/12)/mewHz,.72,1.5)
    start(source,gain,pan,delay,.4)
  }

  // Three figures the ear can tell apart, plus a strum for a finished patch.
  const figures={
    row:[[0,1,2,3,4],.052,{name:'musicbox',sweep:.9}],
    column:[[5,4,3,2,0],.058,{name:'glass'}],
    ring:[[2,3,4,3,5],.05,{name:'kalimba'}],
    patch:[[-3,-1,1,3],.026,{name:'guitar',wet:.8}]
  }
  return {
    unlock,stop,volume,
    // Opening the audio device can stall, so do it before the first touch.
    prepare(){if(Context&&!ctx&&!settings.muted)build()},
    theme(n){
      size=n;tune.rest()
      if(furnished)warm()
    },
    // A proven mark plays the tune. Sliding runs up or down the scale.
    mark(pan,flow,way){
      if(!ready())return
      const lift=Math.min(2,Math.floor(flow/12)),list=ladder()
      ring(way?tune.slide(list,way):tune.tap(size,list,lift),way?.15:.2,{pan})
    },
    // A guess is the same instrument, muted, so it sounds unfinished.
    guess(pan,way){
      if(!ready())return
      const list=ladder()
      ring(way?tune.slide(list,way):step(list,-3),way?.11:.17,{pan,short:.24,wet:.25})
    },
    erase(pan){if(ready())run([-2,-4],.05,.13,{pan,short:.16,wet:.2})},
    touch(pan){if(ready())ring(tune.tap(size,ladder()),.13,{pan})},
    gold(pan){
      if(!ready())return
      run([3,5,6,8],.048,.17,{pan,name:'musicbox',wet:1})
      run([-2,1],.03,.11,{pan,wet:.7})
    },
    cue(name,pan=0,delay=0){
      if(!ready())return
      const [steps,gap,options]=figures[name]
      run(steps,gap,name==='patch'?.13:.15,{pan,delay,wet:.8,...options})
    },
    cat(pitch,pan){
      if(!ready())return
      const list=ladder()
      kitten(step(list,2+pitch),.5,pan,0)
      ;[-3,0,2,4].forEach((k,i)=>ring(step(list,k),.13,{pan,delay:.05+i*.05,wet:.8}))
    },
    mew(pitch,pan){if(ready())kitten(step(ladder(),1+pitch),.26,pan,0)},
    // Earlier guesses that turn out right answer one after another.
    confirm(count,pan,delay=0){
      if(ready())run([1,2,3,4,5,6].slice(0,Math.min(6,count+1)),.07,.1,{name:'musicbox',pan,delay,wet:.8})
    },
    flow(delay=0){if(ready())run([-3,-1,1,3,5],.11,.11,{name:'glass',wet:1,delay})},
    sprout(pan){if(ready())run([5,7],.07,.055,{pan,name:'kalimba',wet:1})},
    unfold(){if(ready())run([-3,-1,0,2,3],.085,.075,{wet:.9,sweep:.7})},
    click(){if(ready())ring(step(ladder(),-2),.11,{short:.12,wet:.3})},
    miss(pan){if(ready()){ring(step(ladder(),-4),.15,{pan,name:'marimba',wet:.3});ring(step(ladder(),-5),.11,{pan,name:'marimba',delay:.13,wet:.3})}},
    oops(pan){if(ready())run([0,-2,-3],.15,.16,{pan,name:'guitar',wet:.7})},
    // A short lullaby for the end of a round.
    rest(delay=0){if(ready())run([2,1,-1,-3,-4],.21,.13,{name:'glass',wet:1,delay})},
    // Every cat sings one note of a rising line, then the chord opens up.
    finale(pans,gap){
      if(!ready())return
      const list=ladder(),low=near(list,middle)-3
      pans.forEach((pan,i)=>{
        const midi=list[clamp(low+Math.round(i*7/(pans.length-1)),0,list.length-1)]
        ring(midi,.17,{pan,delay:i*gap,wet:.8})
        kitten(midi+(midi<70?12:0),.15,pan,i*gap)
      })
      run([-4,-2,0,2,4,6],.055,.13,{name:'glass',delay:pans.length*gap+.1,wet:1.1})
      run([-4,0,3,5],.09,.12,{name:voice(size),delay:pans.length*gap+.1,wet:.9})
    },
    // Plush brushes against plush: a short breath of air without any low tone.
    puff(pan){
      if(!ready())return
      if(!notes.has('puff')){
        const rate=ctx.sampleRate,data=new Float32Array(Math.round(rate*.26)),made=ctx.createBuffer(1,data.length,rate)
        const pole=hz=>1-Math.exp(-2*Math.PI*hz/rate),high=pole(1500),low=pole(450)
        let a=0,b=0,c=0,d=0
        for(let i=0;i<data.length;i++){
          const s=i/rate
          // Noise between two bounds, each of them soft on the ear.
          a+=(Math.random()*2-1-a)*high;b+=(a-b)*high
          c+=(b-c)*low;d+=(b-c-d)*low
          data[i]=(b-c-d)*2.6*Math.sin(Math.PI*Math.min(1,s/.05)/2)**2*Math.exp(-s*15)*(1+.35*Math.sin(s*170))*Math.min(1,(.26-s)*25)
        }
        made.copyToChannel(data,0);notes.set('puff',made)
      }
      const source=ctx.createBufferSource()
      source.buffer=notes.get('puff');source.playbackRate.value=.9+Math.random()*.2
      start(source,.5,pan,0,.15)
    },
    purr(on,pan=0){
      if(!on){
        if(!rumble)return
        const {source,level}=rumble
        level.gain.cancelScheduledValues(ctx.currentTime)
        level.gain.setTargetAtTime(0,ctx.currentTime+.25,.3)
        source.stop(ctx.currentTime+1.9)
        rumble=null
        return
      }
      if(rumble||!ready())return
      const source=ctx.createBufferSource()
      if(!notes.has('purr')){
        const data=purr(ctx.sampleRate),made=ctx.createBuffer(1,data.length,ctx.sampleRate)
        made.copyToChannel(data,0);notes.set('purr',made)
      }
      source.buffer=notes.get('purr');source.loop=true
      const level=start(source,0,pan,0,.15)
      level.gain.setTargetAtTime(.62,ctx.currentTime,.09)
      rumble={source,level}
    },
    // iOS ignores HTMLMediaElement.volume, so its music passes through here.
    musicGain(audio){
      unlock(true)
      if(!ctx?.createMediaElementSource)return
      const gain=ctx.createGain()
      ctx.createMediaElementSource(audio).connect(gain).connect(ctx.destination)
      return gain.gain
    }
  }
}

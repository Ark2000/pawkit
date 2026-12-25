import {base} from './base.js'
const tracks=['meadow','sakura','coast','forest','maple','snow','moon']
// Every place has two pieces. The second one, named -2 and written in
// art/music, keeps to one scale from start to end.
const enough=75

// Reuse two players so rapid level changes never accumulate audio streams.
export function musicControl(button,settings,persist,t,musicGain,slider){
  const gains=new WeakMap()
  function setVolume(audio,fraction){
    const value=fraction*settings.bgm/100
    const gain=gains.get(audio)
    if(gain)gain.value=value
    else audio.volume=value
  }
  function player(){
    const audio=new Audio()
    audio.preload='none'
    audio.loop=true
    audio.volume=0.5
    if(audio.volume!==0.5)gains.set(audio,musicGain(audio))
    audio.volume=1
    audio.addEventListener('play',label)
    audio.addEventListener('pause',label)
    audio.addEventListener('timeupdate',()=>heard(audio))
    return audio
  }
  let track=player(),previous,theme,frame,second,coming,last=0,played=0
  settings.music??=!settings.muted
  function label(){
    slider('bgm',settings.music)
    const playing=settings.music&&!track.paused
    button.setAttribute('aria-pressed',String(playing))
    button.ariaLabel=t('背景音乐','Background music')
    button.title=playing?t('关闭音乐','Mute music'):t('开启音乐','Play music')
  }
  function finish(){
    cancelAnimationFrame(frame)
    if(coming){coming=null;second=!second}
    previous?.pause()
    mix(1)
  }
  function pause(){
    track.pause()
    finish()
  }
  let blend=1
  function mix(progress){
    blend=progress
    setVolume(track,progress)
    if(previous)setVolume(previous,1-progress)
  }
  function fade(){
    const start=performance.now()
    function step(){
      const progress=Math.min(1,(performance.now()-start)/700)
      mix(progress)
      if(progress<1)frame=requestAnimationFrame(step)
      else finish()
    }
    step()
  }
  const url=()=>base+'music/'+tracks[theme-5]+(second?'-2':'')+'.mp3'
  // A piece ends where it begins. There, after a while, the other one takes over.
  function heard(audio){
    if(audio!==track)return
    const now=audio.currentTime
    if(now<last-1){
      played+=last
      if(played>enough)turn()
    }
    last=now
  }
  function turn(){
    if(coming||previous&&!previous.paused)return
    const next=coming=previous??=player()
    second=!second
    next.src=url()
    setVolume(next,0)
    // The old piece simply goes on if the browser refuses the new one.
    next.play().then(()=>{
      if(coming!==next)return
      coming=null
      ;[previous,track]=[track,next]
      last=played=0
      fade()
    }).catch(()=>{
      if(coming===next){coming=null;second=!second}
    })
  }
  function sync(){
    if(document.hidden||!settings.music)pause()
    else if(!track.paused)mix(blend)
    else {
      const active=track
      const transition=previous&&!previous.paused
      mix(transition?0:1)
      active.play().then(()=>{
        if(active!==track||active.paused)return
        if(transition&&blend===0)fade()
        else finish()
      }).catch(()=>{
        if(active===track){finish();label()}
      })
    }
    label()
  }
  function start(e){
    if(!settings.music||!track.paused||button.contains(e.target))return
    sync()
  }
  for(const event of ['pointerdown','pointerup','touchend','click','keydown']){
    document.addEventListener(event,start,{capture:true,passive:true})
  }
  button.onclick=()=>{
    settings.music=track.paused
    persist();sync()
  }
  document.addEventListener('visibilitychange',sync)
  window.addEventListener('pagehide',pause)
  window.addEventListener('pageshow',e=>{if(e.persisted)sync()})
  function musicTheme(size){
    if(size===theme)return label()
    finish()
    if(theme)[previous,track]=[track,previous??player()]
    theme=size
    second=Math.random()<.5
    last=played=0
    track.src=url()
    sync()
  }
  // Effects follow the harmony of whatever is playing right now.
  return {musicTheme,sync,position:()=>track.paused||(coming?!second:second)?0:track.currentTime}
}

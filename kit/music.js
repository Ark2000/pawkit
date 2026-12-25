import {base} from './base.js'
const tracks=['meadow','sakura','coast','forest','maple','snow','moon']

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
    return audio
  }
  let track=player(),previous,theme,frame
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
    track.src=base+'music/'+tracks[size-5]+'.mp3'
    sync()
  }
  // Effects follow the harmony of whatever is playing right now.
  return {musicTheme,sync,position:()=>track.paused?0:track.currentTime}
}

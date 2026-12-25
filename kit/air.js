// What lives in the landscape: clouds, petals or snow that pass behind the
// board, smoke, turning sails, lamps, butterflies. They always drift. The wind
// picks up while someone plays and eases off in between.
import spots from './spots.json'

const part=v=>v-Math.floor(v),wave=(t,a=0)=>.5+.5*Math.sin(t+a)
const kinds={5:['air-5-0','air-5-1','air-5-0'],6:['air-6-0','air-6-1','air-6-2'],7:['air-7-0'],8:['air-8-0','air-8-1','air-8-2'],9:['air-9-0','air-9-1','air-9-2'],10:['air-10-0','air-10-1'],11:['air-11-0','air-11-1']}
// `put(name, x, y, width, height, turn, alpha)` draws around a point. `area()`
// is where the landscape lies on the window.
export function makeAir(put,area){
  const motes=Array.from({length:13},(_,k)=>({k,big:(.55+part(k*.39)*.75)*17,home:part(.08+k*.618),far:part(k*.53),long:15+part(k*.77)*17}))
  let size=0,wind=1,push=1,drift=0,time=0
  // From a position in the picture to the window. The upper half of a tall
  // picture hangs from the top, the lower half stands on the bottom.
  function frame(){
    const {x,y,w,h,wide,high}=area()
    if(wide<=high){
      const W=wide/high<=.425?h*1080/2540:w,H=W*2540/1080,left=x+(w-W)/2
      return {shape:'tall',W,at:(u,v)=>[left+u*W,v<.5?y+v*H:y+h-(1-v)*H]}
    }
    const W=Math.max(w,h*16/9),H=W*9/16
    return {shape:'wide',W,at:(u,v)=>[x+(w-W)/2+u*W,y+(h-H)*.6+v*H]}
  }
  const draw={
    sails:(f,x,y,s)=>put('sails-'+f.shape,x,y,s*2.2,s*2.2,drift*.42,1),
    smoke(f,x,y,s,k){
      for(let j=0;j<5;j++){
        const t=part(time*.085+j/5+k*.37),b=s*(.07+.2*t)
        put('puff',x+s*(.34*t*t*(.5+.5*wind)+.035*Math.sin(t*9+j*2+k)*t),y-s*(.04+.52*t),b,b,t*1.6+j,Math.min(1,t*9)*(1-t)**1.25*.9)
      }
    },
    steam(f,x,y,s,k){
      for(let j=0;j<3;j++){
        const t=part(time*.17+j/3),b=s*(.05+.09*t)
        put('puff',x+s*.03*Math.sin(t*6+j*2),y-s*.24*t,b,b,t+j,Math.min(1,t*6)*(1-t)*.62)
      }
    },
    lamp(f,x,y,s,k){const b=s*(6.6+.5*Math.sin(time*2.1+k*1.7));put('glow-warm',x,y,b,b,0,.5+.09*Math.sin(time*2.9+k*2.3)+.05*Math.sin(time*7.3+k))},
    bulb(f,x,y,s,k){const a=wave(time*1.5,k*2.4);put('glow-warm',x,y,s*7,s*7,0,.16+.62*a*a)},
    star(f,x,y,s,k){const a=wave(time*.9,k*2.1)**3,b=s*(3+3*a);if(a>.03){put('glow-pale',x,y,b*1.3,b*1.3,0,a*.6);put('glint',x,y,b,b,0,a)}},
    spark(f,x,y,s,k){const a=wave(time*1.3,k*2.4)**2;put('glow-pale',x+s*.6*Math.sin(time*.7+k),y+s*.6*Math.cos(time*.9+k*2),s*6,s*6,0,.15+.75*a)},
    fire(f,x,y,s,k){
      const b=1+.09*Math.sin(time*11)+.07*Math.sin(time*17.3)
      put('glow-fire',x,y,s*3.4*b,s*3.4*b,0,.46+.08*Math.sin(time*13.7))
      for(let j=0;j<4;j++){const t=part(time*.32+j/4);put('glow-pale',x+s*.42*Math.sin(j*2.4+t*4)*(.35+t),y-s*(.2+2.1*t),s*.2,s*.2,0,(1-t)*Math.min(1,t*8))}
    },
    beam(f,x,y,s){
      if(size!==11)return
      put('glow-warm',x,y,s*7,s*7,0,.7)
      for(const side of [0,Math.PI]){const c=Math.cos(time*.45+side),l=s*17*Math.abs(c);if(l>2)put('ray',x+c*s*8.5,y,l,s*3.4,c<0?Math.PI:0,.25+.65*Math.abs(c))}
    }
  }
  // Butterflies wander along flowers, gulls glide over the sea.
  function visitors(f){
    const low=f.shape==='tall'?[[.24,.862],[.8,.875],[.6,.105]]:[[.13,.74],[.86,.71],[.3,.3]],unit=f.W*(f.shape==='tall'?1:.55)
    if(size===5||size===6)low.forEach(([u,v],k)=>{
      const t=time*(.23+.05*k)+k*5,[x,y]=f.at(u,v),gait=Math.sin(time*(8.5+k))
      const dx=unit*(.13*Math.sin(t)+.05*Math.sin(t*2.7+k)),dy=unit*(.045*Math.sin(t*1.9+1)+.02*Math.sin(t*4.1))+unit*.005*gait
      const b=unit*[.062,.052,.042][k],lean=.5*Math.cos(t)+.2*Math.sin(t*2.3)
      put('fly-'+[size===5?0:2,1,size===5?2:0][k],x+dx,y+dy,b*(.3+.7*Math.abs(Math.cos(time*(4.2+k*.5)))),b,lean,1)
    })
    if(size===7)for(let k=0;k<3;k++){
      const t=part(time/(46+k*13)+k*.37),[x,y]=f.at(t*1.3-.15,(f.shape==='tall'?.098:.13)+.022*k+.012*Math.sin(t*14+k)),b=unit*(.085-.018*k),flap=part(time*.12+k*.4)<.3?Math.sin(time*9)*.35:.06*Math.sin(time*1.7+k)
      put('gull',x,y,b,b*(1+flap),.07*Math.sin(t*14+k+1),1)
    }
    if(size===7||size===11)for(let k=0;k<7;k++){
      const n=time*.33+k*.618,seed=Math.floor(n)*7+k,t=part(n),a=Math.sin(Math.PI*t)**2,b=unit*(.014+.012*part(seed*.77))
      const [u,v]=f.shape==='tall'?[(size===7?0:.36)+part(seed*.618)*(size===7?1:.42),size===7?.2+.12*part(seed*.41):.198+.05*part(seed*.41)]:[(size===7?.02:.3)+part(seed*.618)*(size===7?.96:.5),(size===7?.42:.4)+(size===7?.24:.13)*part(seed*.41)]
      const [x,y]=f.at(u,v);put('glint',x,y,b*(1+a),b*(1+a),0,a*.85)
    }
    if(size===11){
      const n=time/13,t=part(n)*13,k=Math.floor(n)
      if(t<1.1){const [x,y]=f.at(.12+.45*part(k*.618),.035+.05*part(k*.37)),q=t/1.1,l=unit*.2;put('streak',x+q*unit*.3,y+q*unit*.13,l,l*.05,.41,Math.sin(Math.PI*q))}
    }
  }
  return {
    theme(n){size=n},
    gust(force){push=Math.max(push,force)},
    step(dt){
      push=.62+(push-.62)*Math.exp(-dt*.32)
      wind+=(push-wind)*(1-Math.exp(-dt*3))
      drift+=dt*wind;time+=dt
      for(const mote of motes)mote.far+=dt*wind/mote.long
    },
    // `still` leaves only what the picture cannot do without.
    paint(still){
      if(!size)return
      const {wide:w,high:h}=area(),f=frame()
      if(!still&&size!==11&&size!==8&&(h>540||h>w)){
        const sky=area().y
        for(const [high,big,alpha,at,pace,k] of [[.082,1,.92,.29,170,0],[.118,.62,.78,.71,230,1],[.068,.5,.7,.02,280,2]]){
          const b=big*(w>760?250:128)
          put('cloud-'+k,part(at+drift/pace)*(w+b*1.2)-b*.6,sky+h*high+b*.12,b,b/2,0,alpha*(size===7?.95:.9))
        }
      }
      spots[size][f.shape].forEach(([kind,u,v,s],k)=>{
        if(still&&kind!=='sails')return
        const [x,y]=f.at(u,v)
        draw[kind](f,x,y,s*f.W,k)
      })
      if(still)return
      visitors(f)
      const looks=kinds[size]
      for(const {k,big,home,far} of motes){
        const p=part(far)
        let y=p*1.11-.07,x=home,turn=p*6.63,light=Math.min(1,p*10,1-(p-.09)*.15,(1-p)*7.5)
        if(size===11||size===8&&k%2){
          // Fireflies
          const g=part(far*1.7)
          x+=.05*Math.sin(Math.min(1,g/.62)*Math.PI/2);y=.08+part(k*.29)*.86-.07*Math.min(1,g/.62)
          light=.95*Math.max(0,Math.sin(g*Math.PI))*(.55+.45*Math.cos(g*17))
          if(light>0){put('glow-pale',x*w,y*h,big*1.9,big*1.9,0,light);put('glow-pale',x*w,y*h,big*.6,big*.6,0,light)}
          continue
        }
        if(size===7){y=.96-y;turn=0;x+=.04*Math.sin(p*Math.PI*1.5)}
        else x+=.06*Math.sin(p*Math.PI*1.35)
        const flat=size===7||size===10?1:.55+.45*Math.cos(p*19+k)
        if(light>0)put(looks[k%looks.length],x*w,y*h,big*1.45*flat,big*1.45,turn,light)
      }
    }
  }
}

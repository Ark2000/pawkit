import {reduce} from './motion.js'
import {run} from './clock.js'
import {makeAir} from './air.js'
import {stamp as sprite,loaded} from './sprites.js'

// Everything in the air shares one canvas between the board and the text. Every
// shape is painted once per color and then stamped, and only the area around it
// is redrawn.
const glint=new Path2D('M0-1Q.13-.13 1 0Q.13.13 0 1Q-.13.13-1 0Q-.13-.13 0-1')
// The looks of the petals of a theme, and the color of its seeds.
const airs=[
  ['#fff2b0','air-5-0','air-5-1','air-5-2'],
  ['#ffc6d7','air-6-0','air-6-1','air-6-2'],
  ['#fff2b0','air-7-0'],
  ['#d8f0a0','air-8-0','air-8-1','air-8-2'],
  ['#ffb84d','air-9-0','air-9-1','air-9-2'],
  ['#fff2b0','air-10-0','air-10-1'],
  ['#ffe58a','air-11-0','air-11-1','air-11-2']
]
const firm=['air-7-0','air-10-0','air-10-1','air-11-0','air-11-1','air-11-2']
const between=(a,b)=>a+Math.random()*(b-a)
const pick=list=>list[Math.floor(Math.random()*list.length)]

const stamps=new Map(),fine=44
function stampOf(color){
  if(!stamps.has(color)){
    const made=document.createElement('canvas'),ctx=made.getContext('2d')
    made.width=made.height=fine*3
    ctx.translate(fine*1.5,fine*1.5);ctx.scale(fine,fine)
    ctx.fillStyle=color;ctx.fill(glint)
    stamps.set(color,made)
  }
  return stamps.get(color)
}

// The air passes behind `solid`, the frame of the board. With a canvas of its
// own in `behind` it passes behind the whole page instead.
export function makeFx(canvas,solid,behind){
  const front={ctx:canvas.getContext('2d'),used:[]},back=behind?{ctx:behind.getContext('2d'),used:[]}:front
  let ctx=front.ctx
  const meadow=document.querySelector('.meadow'),sky=makeAir(float,()=>land)
  let bits=[],last=0,drawn=0,scale=1,hold,air=airs[0],used=front.used,near=false,box,under,land
  function fit(){
    scale=Math.min(2,devicePixelRatio)
    for(const c of [canvas,behind])if(c){c.width=Math.round(innerWidth*scale);c.height=Math.round(innerHeight*scale)}
    measure()
  }
  function measure(){
    const m=meadow.getBoundingClientRect()
    land={x:m.x,y:m.y,w:m.width,h:m.height,wide:innerWidth,high:innerHeight}
    box=solid.getBoundingClientRect();under=new Path2D()
    under.roundRect(box.x,box.y,box.width,box.height+8,box.width*.06)
  }
  const wake=()=>run(draw)
  addEventListener('resize',()=>{fit();wake()});fit()
  addEventListener('scroll',()=>{measure();wake()},{passive:true})
  const watch=new ResizeObserver(()=>{measure();wake()})
  watch.observe(solid);watch.observe(meadow)
  loaded.then(wake)
  // Remember what this frame covers, so the next one can wipe just that. Marks
  // that lie close together share one area.
  function cover(x,y,r){
    const at=[x-r,y-r,x+r,y+r],own=4*r*r
    for(const u of used){
      const l=Math.min(u[0],at[0]),t=Math.min(u[1],at[1]),e=Math.max(u[2],at[2]),b=Math.max(u[3],at[3])
      if((e-l)*(b-t)>((u[2]-u[0])*(u[3]-u[1])+own)*1.1)continue
      u[0]=l;u[1]=t;u[2]=e;u[3]=b
      return
    }
    used.push(at)
  }
  function on(layer){ctx=layer.ctx;used=layer.used}
  function wipe(){
    ctx.setTransform(scale,0,0,scale,0,0)
    for(const [l,t,r,b] of used)ctx.clearRect(l-1,t-1,r-l+2,b-t+2)
    used.length=0
  }
  // Something in the air. What falls on the board is taken out afterwards.
  function float(name,x,y,w,h,turn,alpha){
    const r=Math.max(w,h)*.71
    if(x+r<0||x-r>land.wide||y+r<0||y-r>land.high)return
    if(!behind&&x-r>box.left&&x+r<box.right&&y-r>box.top&&y+r<box.bottom)return
    if(!behind&&x+r>box.left&&x-r<box.right&&y+r>box.top&&y-r<box.bottom+8)near=true
    cover(x,y,r)
    const c=turn?Math.cos(turn)*scale:scale,s=turn?Math.sin(turn)*scale:0
    ctx.setTransform(c,s,-s,c,x*scale,y*scale)
    ctx.globalAlpha=alpha
    sprite(ctx,name,-w/2,-h/2,w,h)
  }
  // When the air is full, new petals are left out. Seeds always get through.
  function add(bit){
    if(reduce||bits.length>260&&!bit.to)return
    bits.push({age:0,delay:0,life:1.4,size:8,turn:between(0,6.3),roll:0,vx:0,vy:0,drag:2.4,fall:0,sway:0,beat:between(0,6.3),...bit})
    wake()
  }
  function stamp(name,color,x,y,size,turn,alpha,squash=1){
    if(alpha<=0||y<-40||y>land.high+40)return
    const c=Math.cos(turn)*size*scale,s=Math.sin(turn)*size*scale
    cover(x,y,size*1.8)
    ctx.setTransform(c*squash,s*squash,-s,c,x*scale,y*scale)
    ctx.globalAlpha=alpha
    if(name)sprite(ctx,name,-1.22,-1.22,2.44,2.44)
    else ctx.drawImage(stampOf(color),-1.5,-1.5,3,3)
  }
  function draw(now){
    const busy=bits.length>0||!!hold
    // Drifting alone looks no smoother above 60 pictures a second.
    if(!busy&&now-drawn<13)return true
    const dt=Math.max(0,Math.min(.05,(now-last)/1000))
    last=drawn=now
    if(behind){on(front);wipe()}
    on(back);wipe()
    if(!reduce)sky.step(dt)
    near=false
    sky.paint(reduce)
    if(near){
      ctx.setTransform(scale,0,0,scale,0,0);ctx.globalAlpha=1
      ctx.globalCompositeOperation='destination-out';ctx.fill(under)
      ctx.globalCompositeOperation='source-over'
    }
    on(front)
    for(const b of bits){
      if(b.delay>0){b.delay-=dt;continue}
      b.age+=dt
      const t=b.age/b.life
      if(t>=1){b.done?.();continue}
      if(b.to){
        // A seed drifts along a high arc and leaves a little dust behind.
        const e=t*t*(3-2*t),u=1-e
        b.x=u*u*b.from[0]+2*u*e*b.over[0]+e*e*b.to[0]
        b.y=u*u*b.from[1]+2*u*e*b.over[1]+e*e*b.to[1]
        b.dust=(b.dust||0)+dt
        if(b.dust>.035){b.dust=0;add({color:b.color,x:b.x+between(-3,3),y:b.y+between(-3,3),size:between(2,4.5),life:.5,vy:12,twinkle:true})}
        stamp(null,b.color,b.x,b.y,b.size*(1+.2*Math.sin(b.age*20)),b.age*4,1)
        continue
      }
      const slow=Math.exp(-dt*b.drag)
      b.vx*=slow;b.vy=(b.vy-b.fall)*slow+b.fall
      b.x+=(b.vx+Math.sin(b.age*2.6+b.beat)*b.sway)*dt;b.y+=b.vy*dt
      b.turn+=b.roll*dt
      const grow=Math.min(1,b.age/.14),fade=b.twinkle?Math.sin(Math.PI*t):Math.min(1,(1-t)*3)
      stamp(b.name,b.color,b.x,b.y,b.size*(b.twinkle?fade:grow*(1+.35*(1-grow))),b.turn,b.twinkle?1:fade,b.flip?Math.max(.2,Math.abs(Math.cos(b.age*b.flip+b.beat))):1)
    }
    bits=bits.filter(b=>b.delay>0||b.age<b.life)
    if(hold){
      const t=Math.min(1,(now-hold.at)/hold.ms)
      if(t>0){
        cover(hold.x,hold.y,hold.r+4)
        ctx.setTransform(scale,0,0,scale,hold.x*scale,hold.y*scale)
        ctx.lineCap='round';ctx.lineWidth=5
        ctx.globalAlpha=Math.min(1,t*5)*.45;ctx.strokeStyle='#4b2f1c'
        ctx.beginPath();ctx.arc(0,0,hold.r,0,2*Math.PI);ctx.stroke()
        ctx.globalAlpha=Math.min(1,t*5);ctx.strokeStyle='#fff3c4'
        ctx.beginPath();ctx.arc(0,0,hold.r,-Math.PI/2,-Math.PI/2+t*2*Math.PI);ctx.stroke()
      }
    }
    return !reduce||bits.length>0||!!hold
  }
  const leaf=(x,y,more)=>{
    const name=pick(air.slice(1))
    add({name,x,y,flip:firm.includes(name)?0:between(1.5,3.5),roll:between(-2.4,2.4),...more})
  }
  return {
    theme(size){air=airs[size-5];sky.theme(size);measure();wake()},
    // Good news sends a breeze through everything that floats.
    gust(force){sky.gust(force)},
    // A puff of the theme's petals that float down again.
    petals(x,y,count,unit){
      for(let k=0;k<count;k++){
        const a=between(0,2*Math.PI),v=unit*between(1.4,4.2)
        leaf(x,y,{size:unit*between(.075,.15),vx:Math.cos(a)*v,vy:Math.sin(a)*v-unit*1.6,fall:unit*.95,sway:unit*.35,life:between(1.1,2.1)})
      }
    },
    sparks(x,y,count,unit,colors=['#fff8d6','#ffd23e','#ffffff']){
      for(let k=0;k<count;k++){
        const a=2*Math.PI*(k+Math.random()*.6)/count,v=unit*between(2,3.6)
        add({color:pick(colors),x,y,size:unit*between(.1,.19),vx:Math.cos(a)*v,vy:Math.sin(a)*v,drag:4,life:between(.45,.8),twinkle:true,delay:Math.random()*.05})
      }
    },
    hearts(x,y,count,unit){
      for(let k=0;k<count;k++)add({name:pick(['heart-0','heart-1','heart-2']),x:x+between(-.28,.28)*unit,y:y-unit*.2,size:unit*between(.09,.16),turn:between(-.3,.3),vx:between(-.3,.3)*unit,vy:-unit*between(1.3,2.1),fall:-unit*.5,sway:unit*.4,life:between(1,1.6),delay:k*.07})
    },
    seed(from,to,delay,done){
      if(reduce){done();return}
      const far=Math.hypot(to[0]-from[0],to[1]-from[1])
      add({color:air[0],from,to,over:[(from[0]+to[0])/2,Math.min(from[1],to[1])-60-far*.16],size:8,life:.75+far/1500,delay,done})
    },
    // Petals drifting down across the whole page.
    shower(count,seconds=2.6){
      const unit=Math.min(innerWidth,700)/11
      for(let k=0;k<count;k++)leaf(between(0,innerWidth),-20,{size:unit*between(.13,.27),fall:unit*between(1.9,3.2),vy:unit*2.4,sway:unit*.8,life:between(3.6,6),delay:Math.random()*seconds})
    },
    hold(x,y,r,wait,ms){hold={x,y,r,ms,at:performance.now()+wait};wake()},
    release(){hold=null}
  }
}

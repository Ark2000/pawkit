// Every place has its own picture. Tall windows and wide ones
// get their own composition, made in Blender by art/scenes.py and then painted
// over by an image model, see art/repaint.py.
import washes from './wash.json'
import {base} from './base.js'
const places=[
  ['雏菊草甸','Daisy Meadow','#ffc962','#ef8143'],
  ['樱花小径','Cherry Lane','#ffadbc','#c74573'],
  ['浅海灯塔','Blue Lagoon','#83e4e2','#1681a4'],
  ['蘑菇森林','Mushroom Grove','#b7e393','#438568'],
  ['枫糖山谷','Maple Valley','#ffa865','#c85528'],
  ['初雪小屋','Snow Cottage','#badfff','#506fb4'],
  ['星月湾','Moonlit Bay','#ffd571','#ffd571']
]
const $=q=>document.querySelector(q),tall=matchMedia('(max-aspect-ratio:1/1)')
let place
// Games may fetch the picture of the next place early.
export const pictureOf=(n,shape)=>base+'land/'+n+'-'+shape+'-2.webp'
export const placeName=(n,t)=>t(places[n-5][0],places[n-5][1])
// Places are numbered 5 to 11, after the board sizes of Pawpatch.
export function travel(n){
  const [,,accent,logo]=places[n-5],root=document.documentElement
  if(place===n)return
  place=n
  root.dataset.size=n
  root.style.setProperty('--accent',accent);root.style.setProperty('--logo',logo)
  $('meta[name=theme-color]').content=washes[n].tall[0]
  // The colors of the picture stand in until it has arrived.
  const land=document.createElement('div'),url=shape=>pictureOf(n,shape)
  land.className='land'
  for(const shape of ['tall','wide']){
    land.style.setProperty('--'+shape,'url('+url(shape)+')')
    land.style.setProperty('--'+shape+'-wash',washes[n][shape].join())
  }
  const earlier=[...document.querySelectorAll('.land')]
  $('.meadow').insertBefore(land,$('#garden'))
  const picture=new Image()
  picture.src=url(tall.matches?'tall':'wide')
  const show=()=>{
    if(place!==n)return
    land.classList.add('here')
    setTimeout(()=>earlier.forEach(old=>old.remove()),1400)
  }
  picture.decode().then(show,show)
}

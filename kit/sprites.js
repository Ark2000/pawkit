// The small pictures share one sheet. art/pack.py knows where each one lies.
import atlas from './atlas.json'
import {base} from './base.js'
const sheet=new Image()
let ready=false
sheet.src=base+'bits.webp'
export const loaded=sheet.decode().then(()=>{ready=true},()=>{})
// Draw a picture into a rectangle of the current transform.
export function stamp(ctx,name,x,y,w,h){
  const at=atlas[name]
  if(ready&&at)ctx.drawImage(sheet,at[0],at[1],at[2],at[3],x,y,w,h)
}

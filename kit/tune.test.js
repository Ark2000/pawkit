import assert from 'node:assert/strict'
import {scale,near,melody,voice} from './tune.js'
for(let size=5;size<=11;size++){
  assert(voice(size))
  // Notes follow the chords for the whole loop and never leave the scale.
  for(let s=0;s<96;s+=.25){
    const notes=scale(size,s)
    assert(notes.length>=10&&notes.every((m,i)=>!i||m>notes[i-1]&&m-notes[i-1]<=3))
  }
  const tune=melody(),notes=scale(size)
  let last
  for(let k=0;k<64;k++){
    const m=tune.tap(size,notes,k%3)
    assert(notes.includes(m)&&m!==last)
    last=m
  }
  // A long sweep walks one step at a time and turns around at both ends.
  tune.rest()
  let at=near(notes,tune.slide(notes,1)),low=at,high=at
  for(let k=0;k<60;k++){
    const next=notes.indexOf(tune.slide(notes,1))
    assert.equal(Math.abs(next-at),1)
    at=next;low=Math.min(low,at);high=Math.max(high,at)
  }
  assert.equal(low,0);assert.equal(high,notes.length-1)
}
console.log('Every tap stays in key for all seven themes')

// Effects are played as notes of the chord under the music, so a tap is always
// in key. Tempo and roots were measured from the shipped loops. Every root
// stands for its major pentatonic, which stays sweet over that chord.
const songs=[
  {voice:'kalimba',bpm:80,every:64,roots:[2]},
  {voice:'koto',bpm:80,every:64,roots:[0]},
  {voice:'vibes',bpm:90,every:4,roots:[9,7]},
  {voice:'marimba',bpm:90,every:72,roots:[3]},
  {voice:'guitar',bpm:80,every:64,roots:[7]},
  {voice:'musicbox',bpm:70,every:4,roots:[0,7,5,7]},
  {voice:'glass',bpm:70,every:8,roots:[5,10]}
]
// One gentle arc per theme, in steps around the middle of the range.
const phrases=[
  [0,1,2,4,3,2,1,2,0,1,3,4,5,4,2,1],
  [4,3,2,0,1,2,3,2,4,5,3,2,1,0,-1,0],
  [0,2,1,3,2,4,3,1,2,0,1,-1,0,1,2,1],
  [0,2,0,3,2,1,3,4,2,4,3,1,2,0,-1,1],
  [1,2,3,1,0,2,4,3,5,4,3,2,3,1,0,-1],
  [5,4,2,3,4,2,1,0,2,3,5,6,5,3,2,1],
  [0,1,3,5,4,3,1,2,4,6,5,3,2,4,1,0]
]
const steps=[0,2,4,7,9],low=62,high=91,middle=74
export const voice=size=>songs[size-5].voice

export function scale(size,seconds=0){
  const {bpm,every,roots}=songs[size-5]
  // Lean slightly ahead so a note on the bar line gets the new chord.
  const root=roots[Math.floor((seconds*bpm/60+.12)/every)%roots.length]
  const notes=[]
  for(let m=low;m<=high;m++)if(steps.includes((m-root+120)%12))notes.push(m)
  return notes
}
export function near(notes,pitch){
  return notes.reduce((best,m,i)=>Math.abs(m-pitch)<Math.abs(notes[best]-pitch)?i:best,0)
}

// Separate taps play the phrase. A slide runs along the scale like a harp and
// turns around at either end.
export function melody(){
  let at=0,last=middle,turn=1
  return {
    tap(size,notes,lift=0){
      const step=phrases[size-5][at++%16]
      let i=Math.max(0,Math.min(notes.length-1,near(notes,middle)+step+lift))
      if(notes[i]===last)i+=i?-1:1
      return last=notes[i]
    },
    slide(notes,way){
      let i=near(notes,last)+way*turn
      if(i<0||i>=notes.length){turn=-turn;i+=2*way*turn}
      return last=notes[i]
    },
    rest(){at=0;turn=1}
  }
}

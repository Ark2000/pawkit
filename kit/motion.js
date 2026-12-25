// The game moves unless the player switches that off in the sound panel.
// Computers with window effects turned off ask every page for less motion, so
// their wish alone would freeze the game for people who never meant to.
export let reduce=false
export function calm(on){
  reduce=on
  document.documentElement.classList.toggle('still',on)
}

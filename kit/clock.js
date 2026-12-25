// One frame loop for everything that is drawn by hand. It follows the screen
// at its full pace and stops as soon as nobody needs it.
const jobs=new Set()
let busy=false
function tick(now){
  for(const job of [...jobs]){
    jobs.delete(job)
    if(job(now))jobs.add(job)
  }
  busy=jobs.size>0
  if(busy)requestAnimationFrame(tick)
}
// `job` is called with the time on every frame until it returns something falsy.
export function run(job){
  jobs.add(job)
  if(busy)return
  busy=true
  requestAnimationFrame(tick)
}

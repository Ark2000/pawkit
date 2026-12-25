const cats=[
  ['年糕','Mochi'],['布丁','Pudding'],['橘子','Clementine'],['芝麻','Sesame'],['栗子','Chestnut'],
  ['奶茶','Latte'],['饼干','Biscuit'],['可可','Cocoa'],['豆包','Dumpling'],['麻薯','Taro'],
  ['团子','Button'],['米粒','Pebble'],['花卷','Pretzel'],['小满','Clover'],['柚子','Yuzu'],
  ['棉花','Cotton'],['汤圆','Marble'],['毛豆','Peapod'],['果冻','Jelly'],['桃酥','Shortbread'],
  ['丸子','Pippin'],['松饼','Waffle'],['核桃','Walnut'],['云朵','Cloudy'],['薯条','Chip'],
  ['蛋挞','Custard'],['花生','Peanut'],['木瓜','Papaya'],['南瓜','Pumpkin']
]
// Every cat keeps its name for good, and names never repeat within a level.
export const nameOf=(level,row,t)=>t(...cats[(level*11+row)%cats.length])

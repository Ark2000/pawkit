# Pawkit

Felt landscapes, cats, cloth and sound for small cozy games. [Look at everything](https://ark2000.github.io/pawkit/).

Used by [Pawpatch · 猫猫拼布](https://github.com/Ark2000/pawpatch), [Pawpile · 猫猫叠叠](https://github.com/Ark2000/pawpile), [Pawstuff · 猫猫塞塞](https://github.com/Ark2000/pawstuff), [Pawyarn · 猫猫绕线](https://github.com/Ark2000/pawyarn) and [Pawsaw · 猫猫拼图](https://github.com/Ark2000/pawsaw).

| Folder | Content |
| --- | --- |
| `docs/` | Pictures, music and `cloth.css`, served by GitHub Pages |
| `kit/` | The code that brings them to life: weather, particles, garden, instruments, music |
| `art/` | Blender scripts, and the same models as `.blend` files in `art/models/` |

## Use it in a game

Games load pictures and music while running, straight from this site, and bundle the code when they are built.

1. Clone this repository next to the game. `git clone --filter=blob:none --sparse https://github.com/Ark2000/pawkit && cd pawkit && git sparse-checkout set kit docs` leaves out the 300 MB of models.
2. Add `"pawkit": "file:../pawkit"` to the dependencies of the game and import what it needs, such as `import {sound} from 'pawkit/sound.js'`.
3. Link `../pawkit/cloth.css` before the style sheet of the game. Other files are at `../pawkit/...` too, because all games share one site.
4. Run `python serve.py` here and open `http://127.0.0.1:8123/<game>/`. It serves the `docs/` of every folder next to this one under the same addresses as online.

**Published files never change.** Games that are already online depend on them, and their bundles know where each picture lies on a sheet. A new or better picture gets a new name. Rules may be added to `cloth.css`, but existing ones affect every game.

## Code

| File | Content |
| --- | --- |
| `places.js` | The seven landscapes, their names and colors. Numbered 5 to 11, after the board sizes of Pawpatch |
| `air.js`, `fx.js` | Clouds, butterflies, lamps and smoke. Petals, sparks, hearts and seeds. `makeFx(canvas, frame, behind)` paints the weather on a canvas of its own when `behind` is given |
| `garden.js` | Plants that keep the score |
| `sound.js`, `voices.js`, `tune.js` | Synthesized instruments that follow the chords of the music |
| `music.js` | Two pieces for every place. One is picked at random, and they take turns after a while |
| `clock.js`, `motion.js` | One frame loop for everything, and the switch that keeps things still |
| `names.js` | Names of cats |
| `long.json` | Shapes of the long cats, head first, and their coats |
| `sprites.js`, `base.js` | The sheet of small pictures, and where this kit is served |

`tune.js` lists tempo and roots of the first loop of each place. Replacing a loop requires updating its entry. The second loop, named `-2`, has to fit the first root of its place from start to end. Run `npm test` to check that every note stays in key.

## Music

The loops named `-2` are written note by note in `art/music` and played with recordings of real instruments. In an empty folder (needs numpy, scipy, soundfile, ffmpeg and about 700 MB):

```sh
python <pawkit>/art/music/get.py             # recordings and their pitches
python <pawkit>/art/music/songs.py           # checks the scores for wrong and clashing notes
python <pawkit>/art/music/band.py meadow     # meadow-2.wav, .mp3 and .mid. Also sakura coast forest snow moon
python <pawkit>/art/music/maple.py maple-2   # the piece for the maple valley has a player of its own
```

Recordings: [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), [VCSL](https://github.com/sgossner/VCSL), [Karoryfer x bigcat cello](https://github.com/sfzinstruments/karoryfer-bigcat.cello), [D. Smolken's double bass](https://github.com/sfzinstruments/dsmolken.double-bass) and the [FreePats classical guitar](https://freepats.zenvoid.org/Guitar/acoustic-guitar.html), all CC0. The steel-string guitar in `maple-2` is [FSS from FreePats](https://freepats.zenvoid.org/Guitar/steel-acoustic-guitar.html) (GPL with an exception for compositions).

## Pictures

Each script renders with Blender (`BLENDER` overrides the path) and has a Python counterpart that packs the result. Give Blender absolute paths on Windows.

```sh
bash art/some.sh out 1 128 6-tall 6-wide     # landscapes
bash art/run.sh bits.py out/bits             # small pictures
python art/pack.py out out/bits              # docs/land, docs/plants, docs/bits.webp
bash art/run.sh board.py out/board           # pieces of the quilt
bash art/run.sh cats.py out/cats             # cats
python art/quilt.py out/board out/cats       # docs/quilt.webp
bash art/run.sh ui.py out/ui                 # cloth, buttons, hearts
python art/cloth.py out/ui out/cats          # docs/ui
bash art/run.sh tile.py out 256              # the felt tile
bash art/run.sh faces.py out/faces acorn beachball can gift hedgehog hive ladybug pumpkin sailboat squirrel yarn snail clover wagasa scallop tulip
python art/tiles.py out out/faces            # docs/tiles
python art/tiles.py out out/faces --gallery  # docs/tiles/gallery.webp, 55 faces (render every id in kit/tiles.json first)
bash art/run.sh cats.py out/heads white lilac # two more heads
bash art/run.sh long.py out/long             # long cats in 20 shapes and 9 coats
python art/longs.py out/long out/heads       # docs/long
bash art/run.sh box.py boxes.json out/box    # boxes for them, one outline and place each
bash art/run.sh jigsaw.py out 5a 1 150       # square pictures with whole cats from kitty.py, for Pawsaw
python art/jigsaws.py out ../pawsaw          # packs all 21 of them
bash art/run.sh scenes.py out 6 tall --save  # out/6-tall.blend
```

Pictures in `docs/land` that end in `-2` are a repaint that no game uses any more.

The cloth holds only light and shade, so any color can lie below it.

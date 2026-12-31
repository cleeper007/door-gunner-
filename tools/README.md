# Tools

None of this is loaded by the game, except `js/dev.js`, which only loads when you ask for it.

## Dev panel: tune the game by hand

Put `?dev` on the end of the game's address. It works on a phone too.

- **Time**: freeze it, step one frame, slow it down.
- **Go to**: any sortie, the film, or clear the sortie you are in.
- **Camera**: fly with W A S D, Q and E, and drag to look. On a phone there are buttons. *Copy this view for the studio* gives a job you can paste into `studio.js run`.
- **Set off at the crosshair**: shells, fuel, air bursts, napalm, flares, a squad.
- **Easier testing**: no damage, no overheating, napalm always ready.
- **Light**: every number behind the current light. *Copy these settings* gives the line to paste into `G.moods` in `js/world.js`.

The backquote key hides and shows it. The mouse is not captured while the panel is loaded, so the gun aims where the pointer is.

To run the game from your own computer: `python3 -m http.server 8000` in this folder, then open `http://localhost:8000/?dev`.

## Studio: pictures, tests and clips without a person

`tools/studio/studio.js` keeps the game loaded in four hidden browsers, so a picture takes seconds. It reloads when a file changes, starts itself when needed and closes after 40 idle minutes. Run it with no arguments for the full list of words.

    node tools/studio/studio.js run out "sortie:2,skip:4,shot:river" "free:night,cam:valley:-20/28/20/-60/0/60/54"
    node tools/studio/studio.js run out "sortie:1,skip:2,strip:still:6"             flicker, with numbers
    node tools/studio/studio.js run out "sortie:1,skip:5,cost:canal"                draw calls and triangles, since time measured in a container means nothing
    node tools/studio/studio.js run out job job job --sheet                         and lay every picture out on out/sheet.png
    node tools/studio/studio.js sheet big.png a.png b.png@600/620/400/225 --cols 2  any pictures side by side, @x/y/w/h zooms in
    node tools/studio/studio.js run out "sortie:1,fire,clip:burst:3"                a short film
    node tools/studio/studio.js run out "sortie:1,skip:4,fire,follow:0/13/2/9/0/0/0/42;2.5/9/.2/-12/0/0/0/34,clip:swing:2.5"   a moving camera, below
    node tools/studio/studio.js run out "touch,sortie:1,press:Fire,page:phone"      the phone layout
    node tools/studio/studio.js look                                                compare with the saved pictures
    node tools/studio/studio.js look --save                                         accept how it looks now
    node tools/studio/studio.js play --sorties 1,2 --runs 4 --skill .6              how hard is it
    node tools/studio/studio.js stop

**Moving camera, for trailer shots.** Give it timed points and film with `clip`. It runs on the same smooth curve as the opening film.

    free:haze,path:0/-20/-26/20/-60/0/60/54;1.2/-27/-17/32/-63/2/68/50;2.5/-37/-11/44/-70/4/80/46,clip:glide:2.5
    sortie:1,skip:4,aim:a:-.4/-.25,fire,follow:0/13/2.5/9/0/0/0/42;2.5/9/.2/-12/0/.2/0/34,clip:swing:2.5

- A point is `seconds/x/y/z/x/y/z/lens`: when, where the camera is, what it looks at, and how wide it sees (50 if left out). Points are split by `;` so keep the quotes round the job. Three or four are plenty.
- `path` is measured on the map, as in `cam`. A negative height means metres above the ground at that point.
- `follow` is measured in metres from our own ship: ahead, up, right (the gunner sits on the left, so a minus). It needs a `sortie` first. It hides the cabin and shows the whole Huey, with the gun turned to where `aim` points.
- The clock starts at the first picture taken, so `skip` before `clip` is free. The HUD is off, and in a sortie the ship cannot be shot down.
- `shot`, `strip` and `boom` use the moving camera too. Try a move with `strip:NAME:10:250` before filming it (a quarter of a second a picture, the longest step the game takes). `path:off` puts the camera back.

**Look book.** `book.txt` lists the pictures, `book/` holds the accepted ones. `look` prints how much each has changed and puts a before, now and difference strip in `shots/look`.

**Playtest bot.** It leads its targets, wobbles, takes time to notice people and minds the barrel. `--skill` goes from 0 (first go) to 1 (very good). It can see men through leaves, so read its numbers against each other rather than as what a person would score.

## Perf: is the gun steady, and what makes a frame slow

    node tools/perf.js gun                              rounds a minute, flashes and sound at nine frame rates. Fails if they differ
    node tools/perf.js weigh --scene 1                  triangles and draw calls, by pass and by kind of thing
    node tools/perf.js time --scene 1,4 --against main  how long a frame takes to draw, now and in another version
    node tools/perf.js cpu                              time in each part of the game code
    node tools/perf.js spikes                           every frame that stutters, and the function to blame
    node tools/perf.js try "G.post.bloom=false"         would this help? Time the view, run the code, time it again

`--scene` is a sortie from 1 to 5, `napalm`, or `film:SECONDS`. Run `time`, `cpu` and `try` with nothing else going on. Seconds here come from a processor pretending to be a graphics card, so only compare them with each other.

**What was learned with it (2026).** Drawing is the slow part; the game code is under 2 ms a frame. What counts most is how many times each pixel is painted, so near things are drawn first and the sky last: `G.ORDER` in `js/util.js` holds the order, and it halved the drawing time. Trees, grass, bloom and the river gave nothing worth having when taken out. The mirror in the river draws its own coarse ground (layer 2, `js/land.js`). Shadow trees that cannot reach the view are skipped (`js/flora.js`). The ground is the dearest thing to shade: it only fetches the soils that show, and far hills skip them all (`layIf` in `js/land.js`). A texture read inside a branch there needs `textureGrad`, with slopes measured before the branch. Lamps and flares that are out are skipped. Bloom shrinks step by step and is added back up, rather than blurring each size. Sounds the game makes up itself must be built before play, never at first use: that was a 30 ms stutter.

## Sound: check the mix when nobody can listen

    node tools/sound/listen.js out                  plays the real sound code without a sound card: a wav of each scene and how loud it is
    node tools/sound/listen.js out ak85 gun fight   only those
    python3 tools/sound/takes.py                    makes the effects again. Add names (m60 rotor rain ...) for some of them

The top of `listen.js` says what the mix aims for. Every take is repaired from the untouched recordings in git (`a65e6a0`), so change `takes.py` and run it again. No other sound may be exactly as long as an `m60` take: `perf.js gun` knows our gun by its length.

The songs were made smaller with `ffmpeg -i theme.mp3 -ac 1 -ar 22050 -b:a 64k` (it only ever plays through the helmet radio, so nothing is lost) and `ffmpeg -i opening.mp3 -c copy -t 19` (the film cuts it at 15.9 seconds).

## Preflight

    node tools/check.js            scripts that do not parse, missing files, unused files, a wrong loading bar
    node tools/check.js --fix      also packs models/*.bin and corrects the loading bar
    node tools/check.js --play     also flies all five sorties and lists any error

**What a visitor downloads.** The bakers write `models/*.bin` plain; `check.js --fix` gzips them and the game unpacks them, so always run it after a bake. Phones load the same files, but `js/util.js` halves every big map (gun, arms, aircraft, crew, leaves, cabin) before it reaches the graphics card. Graphics memory counts for more than download size there: a 2048 map with its smaller copies is 21 MB, whatever its file weighs.

## Bakers: these make the art

| Folder | Makes | Needs |
| --- | --- | --- |
| `sky/` | `tex/sky_*.webp`: scattering, volumetric clouds, cirrus | a C compiler, Python with numpy and Pillow |
| `land/` | `models/karst.bin`, `tex/gr_rock_*.webp`, `tex/gr_mud_*.webp`, `tex/gr_dirt_*.webp`: limestone towers, mud and red earth | its own README |
| `smoke/` | `tex/smoke.webp`: four lit smoke puffs | a C compiler, Pillow |
| `leaves/` | `tex/fol_*.webp` and `models/fol.json`: leaves, boughs, bark | Python with `bpy` and `opencv-python-headless` |
| `fire/` | the explosion and fire sheets, `models/fx.json` | Python, see each file |
| `crew/` | the seated gunner in our own ships | its own README |
| `men/` | the enemy soldiers, `models/men.json` | `python3 tools/men/body.py`, half a minute. Needs `pip install numpy scikit-image fast-simplification` |
| `cabin/` | `models/cabin.bin` and `tex/cb_*.webp`: the inside of our own ship | its own README |
| `camp/` | `models/camp.bin` and `tex/camp_*.webp`: houses, watchtowers, bunkers and fences | its own README |
| `sound/` | `audio/sfx/*`: repaired guns, the rotor, wind, rain, motors, hits | Python with numpy and scipy, ffmpeg |
| `ui/`, `voice/` | map, lettering, icons and the still behind the loader (`stills.py`), radio voices | Python, see each file |

Sky, for example:

    gcc -O3 -march=native -ffast-math -fopenmp tools/sky/sky.c -o /tmp/sky -lm
    /tmp/sky haze /tmp/a.f32 960 420 1 140 18 60        a quick look at one part of the sky
    python3 tools/sky/bake.py /tmp/sky tex haze         the real thing, about two minutes for each sky
    node tools/check.js --fix

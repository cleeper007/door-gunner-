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
    node tools/studio/studio.js run out "touch,sortie:1,press:Fire,page:phone"      the phone layout
    node tools/studio/studio.js run out "press:Lift off,js:new Promise(r=>setTimeout(r;;1500)),skip:4,page:film"   through the menus
    node tools/studio/studio.js run out "free:haze,plant:coco0,plant:bamboo:20"      walk up to one plant of each kind, 20 m off the second
    node tools/studio/studio.js run out "sortie:1,skip:6,man:face:4"                walk up to a soldier
    node tools/studio/studio.js run out "sortie:2,skip:6,man:b:7:crew:90"           the nearest boatman, 7 m off, from the side
    node tools/studio/studio.js run out "free:haze,calm,shimmer:t:38/-4/22/64/10/1"  what sparkles when only the camera moves
    node tools/studio/studio.js ab out "sortie:2,skip:4,shot:river"                 the last commit on the left, your files on the right
    node tools/studio/studio.js look                                                compare with the saved pictures
    node tools/studio/studio.js look --save                                         accept how it looks now
    node tools/studio/studio.js play --sorties 1,2 --runs 4 --skill .6              how hard is it
    node tools/studio/studio.js stop

**Menus.** `press:` and `key:` click like a finger does, but the game waits on real time between screens, which `skip:` does not move. After one that changes screens, let a second and a half go by with `js:new Promise(r=>setTimeout(r;;1500))` before you carry on.

**Look book.** `book.txt` lists the pictures, `book/` holds the accepted ones. `look` prints how much each has changed and puts a before, now and difference strip in `shots/look`.

**Playtest bot.** It leads its targets, wobbles, takes time to notice people and minds the barrel. `--skill` goes from 0 (first go) to 1 (very good). It can see men through leaves, so read its numbers against each other rather than as what a person would score.

## Reference photographs

`tools/ref/photos.py` finds real photographs by what is in them and lays them out on a sheet. The labels in Open Images were checked by people, so asking for a palm tree gets palm trees.

    python3 tools/ref/photos.py words paddy river                    which labels there are
    python3 tools/ref/photos.py get out 'palm tree' 'jungle+river'   a sheet for each, a+b means both in one photo
    python3 tools/ref/photos.py show out ID ID ID                    the good ones again, bigger

Keep the photos out of git and out of the game. They are for looking at.

## Preflight

    node tools/check.js            scripts that do not parse, missing files, unused files, a wrong loading bar
    node tools/check.js --fix      also corrects the loading bar
    node tools/check.js --play     also flies all five sorties and lists any error

## Bakers: these make the art

| Folder | Makes | Needs |
| --- | --- | --- |
| `sky/` | `tex/sky_*.webp`: scattering, volumetric clouds, cirrus | a C compiler, Python with numpy and Pillow |
| `smoke/` | `tex/smoke.webp`: four lit smoke puffs | a C compiler, Pillow |
| `leaves/` | `tex/fol_*.webp` and `models/fol.json`: leaves, boughs, bark | Python with `bpy` and `opencv-python-headless` |
| `fire/` | the explosion and fire sheets, `models/fx.json` | Python, see each file |
| `crew/` | the men | its own README |
| `ui/`, `voice/` | map, lettering, radio voices | Python, see each file |

Leaves: grow small and quick while shaping, then once at full size, then pack. Always pack from the pictures as they were in the last commit, not from your own last try, or they get softer every time.

    python tools/leaves/grow.py /tmp/cards 512 10 frond              ten seconds, good enough to judge a shape
    python tools/leaves/see.py /tmp/look.png /tmp/cards frond        look at it, and how much of the card is leaf
    python tools/leaves/grow.py /tmp/cards 1024 40 frond             the real thing
    python tools/leaves/pack.py /tmp/cards /tmp/was tex models/fol.json      /tmp/was holds the committed fol_*.webp

Sky, for example:

    gcc -O3 -march=native -ffast-math -fopenmp tools/sky/sky.c -o /tmp/sky -lm
    /tmp/sky haze /tmp/a.f32 960 420 1 140 18 60        a quick look at one part of the sky: yaw, pitch, width of view. tools/sky/see.py shows it
    python3 tools/sky/bake.py /tmp/sky tex haze         the real thing, about two minutes for each sky
    node tools/check.js --fix

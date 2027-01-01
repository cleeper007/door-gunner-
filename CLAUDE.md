# Guns Up

A browser game: you are the door gunner on a Huey over Vietnam in 1968. Plain scripts and three.js, no build step. `index.html` is the whole page, and GitHub Pages serves `main` as it is.

## Use these tools before writing your own

Everything is in `tools/`, and `tools/README.md` has the details. Node with Playwright and Chromium is enough for all of these. The studio starts itself.

| To | Run |
| --- | --- |
| See what a change looks like | `node tools/studio/studio.js run OUTDIR "sortie:1,skip:3,shot:name" "free:haze,cam:river:-20/28/20/-60/0/60/54"` |
| Check nothing else changed by accident | `node tools/studio/studio.js look`, and `look --save` once the change is wanted |
| Check for flicker | the studio word `strip:NAME:6` |
| Look at many pictures at once, or zoom in | add `--sheet` to a `run`, or `studio.js sheet OUT.png a.png b.png@x/y/w/h` |
| See how heavy a view is to draw | the studio word `cost:NAME` |
| Click through menus or the phone layout | the studio words `page`, `press`, `drag`, `key`, `touch` |
| Measure difficulty | `node tools/studio/studio.js play --runs 4 --skill .6` |
| Film a clip | the studio word `clip:NAME:4` |
| Check the gun is steady at any frame rate | `node tools/perf.js gun` |
| Find what makes a frame slow, or a stutter | `node tools/perf.js weigh`, `cpu` or `spikes` |
| Prove a change made drawing faster | `node tools/perf.js time --against main`, or `try "CODE"` for a quick idea |
| Check before publishing | `node tools/check.js --fix`, then `node tools/check.js --play` |
| Tune light by hand | open the game with `?dev` on the end of the address |

Run the studio with no arguments for the full list of words. Add a line to `tools/studio/book.txt` when you build something worth guarding.

- Drawing runs on the CPU here, about a second a frame, so frame rate measured in this container means nothing.
- Filming is slow: a five second 1280x720 clip took fifteen minutes. Two or three seconds at the normal size is plenty to judge motion.
- Split pictures across several jobs in one `run`. Four are taken at once. Keep any one job under about eight pictures.
- A mistake in shader code draws a black picture. The studio prints `SHADER ERROR` with the line. Never put a `//` comment inside a one-line shader string: it swallows the rest.
- Look at the pictures. Passing checks do not mean it looks right.

## Where things are

- `js/util.js` maths, file loading, the list of textures. `js/land.js` terrain, river, paddies, reflections. `js/flora.js` every plant. `js/world.js` light moods, sky, haze, rain. `js/models.js` aircraft, gun, props. `js/cabin.js` the inside of our own ship, its light and its loose bits. `js/camp.js` houses, watchtowers, bunkers, and how they burn and fall down. `js/men.js` soldiers. `js/brain.js` where enemies run, hide and come in from: `S.ward` is somebody they are after, and nobody comes closer to him than `keep`. Rounds landing near a man add to his `fear`, and enough of it stops him shooting or sends him running. `js/birds.js` egrets and high birds. `js/fx.js` smoke, explosions, tracers, picture finish. `js/audio.js` sound. `js/intro.js` opening film. `js/mission.js` story missions: the steerable flight path and the script for each one, started by `mission:` in `SORTIES`. `again:` is what a sortie turns into the second time round. Missions 2 to 5 share `story()`: a list of lines and a list of stages, each with a time limit so nobody gets stuck. `js/game.js` rules, HUD, menus. `js/dev.js` the dev panel, loaded only with `?dev`.
- `tex/` and `models/` are baked by the scripts in `tools/`. Change the script and bake again; do not paint over the result.
- `G` is the shared object. `G.debug` exposes the running game to the tools.

## House rules

- The gun is timed by the clock, not by frames: `fire(late)` in `js/game.js` and `gun()` in `js/audio.js`. Run `perf.js gun` after touching either, or the frame loop.
- Something big and near should be drawn early, so what is behind it costs nothing. Use `G.ORDER` or `G.drawFirst` in `js/util.js`. The sky comes last, so keep it a hair nearer than the farthest depth, or real graphics cards may leave it black.
- When a file in `tex/` or `models/` changes, run `node tools/check.js --fix`, or the loading bar will be wrong.
- Every material goes through `G.mat(material, hook)`, which adds the shared light and haze. Colours are linear and brighter than 1 until the last pass.
- Phones matter: keep the `touch` and low power paths working.
- Words on screen are short and plain, with no em dashes.

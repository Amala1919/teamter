# The shrine in the browser, and the light data set behind it

Scripts that turn the full shapes (`work/fushimi-inari/geo`, `out/place_*.json`, `tex`) into a light version: `work/fushimi-inari/game` (shared with Unity) and `work/fushimi-inari/web` (the page). Every step can run again when shapes change; `all.sh` runs them in order, one thread, low priority.

| step | makes |
|---|---|
| `atlas.py` | `tex/leaf_<n>.png`, `leaf.json`: twigs, fern fronds, single leaves, fallen leaves from above, on square pictures |
| `models.py` | `mesh/t_*.npz`, `models.json`: things that stand often (torii, trees, ferns, lanterns, stones), 2 to 4 levels |
| `scene.py` | `scene.json/.npz`: which model stands where; two heights of the sun; which trees throw no shadow |
| `solid.py` | `mesh/s_*.npz`, `solid.json`: everything that stands once, in squares of 26 m and one block per hall, 3 levels; soil in squares of 64 m |
| `surfaces.py` | `tex/l_*_a.png` colour + height, `l_*_n.png` normal, roughness, hollows; `layers.json` |
| `walk.py` | `walk.npz`: free distance and floor height on a 15 cm grid; `views.json`: cameras of `render/shots.py` |
| `film.py` | `light/sky_*.npz`, `lut.npy`: sky and film curve of the picture studio |
| `bake.py` | `light/day.npz`, `dusk.npz`: sky light and bounced sun, share of sun, openness, per place. Without it `light.py` puts a stand-in by formula in its place |
| `pack.py` | `web/data/`: manifest and parcels. `pack.py page` copies only the page |
| `test.cjs`, `compare.py` | pictures of the page, side by side with the path-traced ones |

Needs `simp.cjs` -> meshoptimizer 1.x for node (`MOPT`), Playwright, a local copy of three.js 0.180.0 (`THREE_DIR`) for the tests.

## Rules
- **How fine:** every connected piece is thinned for the nearest place a visitor can stand (`common.stand`, eye 1.6 m, 1080 lines at 60 degrees); `solid.BUDGET` caps the triangles of a thing, `ROUGHER` lets metal fittings, cloth and cord lose more.
- **Light:** unit 1 = 683 lx or cd/m2, as in `render/rk.py`. Blocks carry light per point. Models have a few light places on their skin (`lp`, `ln`; every point blends three of them) or, for plants, six directions on 1 or 4 heights; each copy has its own values. Stored as log2 from -9 to +5 in 8 bits; dusk is stored 64 times brighter. The sun itself is drawn at run time; beyond the shadow pictures the baked share of sun takes over.
- **Two suns:** compass 239 and 8.5 degrees high for approach and halls, 235 and 22 degrees for the hill; the page moves from one to the other between x = 70 and 98.
- **Order of baking:** shapes, then `bake.py points`, then `run`. After any change of shapes the light must be baked again; `pack.py` stops when numbers do not fit.
- **Lanterns** are always the `_on` version; their glow is switched on at dusk by `uLamp`.

**State:** `bake.py` has not been run yet (neither trial nor full); the page shows the stand-in light of `light.py`. First run: `./all.sh light page` after the shapes are final, then `./all.sh dusk page`.

## Formats of the data set (for Unity)
`mesh/*.npz`: per bucket (`solid`, `land`, `leaf`, `sign`) `pos nrm uv tint glow size(moss, wear) mat(name) t0 t1 t2 ..` (triangles per level, all on the same points); metres, x east, y north, z up, counter-clockwise outside. uv in metres for `solid`, 0..1 in the rect of `leaf.json` for `leaf`, 0..1 of the sheet for `sign`. `shapes_s/b.npz`: places of the points for each of the 16 / 12 torii shapes; `strips`: post axis and the four strips of letters. `scene.npz`: `<model>.m` 3x4 matrices, `<model>.f` text number, shape, dry, throws shadow.

## Page
`js/world.js` choice of levels, blocks, models; `glsl.js` surfaces; `shadow.js` shadow pictures, made again only when the visitor has moved on; `post.js` film; `walk.js` visitor; `main.js` start, camera, photographs in parts; `ui.js`, `audio.js`. Quality levels: table `Q` in `world.js`. In the browser console `__test.view({spot:'bend'})`, `__test.stats()`.

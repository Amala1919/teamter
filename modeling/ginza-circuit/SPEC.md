# Ginza street circuit: working agreement

A closed 2,308 m racing lap on real streets of central Tokyo (Ginza, Kyobashi, Kajibashi, Marunouchi, Hibiya, Yurakucho), as a game asset for Unity and a scene that runs in the browser.
**Scene:** late November, blue hour, 17:05, the rain stopped twenty minutes ago; wet asphalt, puddles, shop light on everything. It is the evening before the race: the track is built, streets are closed, no people and no traffic. First person at 1.6 m eye height, and from a car at 1.1 m, so anything within 15 m of the track is seen close up. Target: a photograph, not a model.

## Rules for everyone
- World: metres, **x east, y north, z up**, z = height above sea level (streets at 2 to 4.5 m). Course coordinates: `s` metres along the lap, `d` metres to the LEFT. Use `core.py` (`Course`, `ground`, `surface`, `fronts`, `Mesh`, `place`). Read it first. Do not change core.py or this file; ask main.
- `out/course.npz` rows per metre: c t n z curv hwL hwR (track edge) barL barR (barrier line) kerbL kerbR (kerb) pit. The lap runs anticlockwise. Map with s marks: `out/track.png`.
- Corners (s of the apex): T1 548 left 91 deg (Kyobashi), T2 991 left 117 deg (Kajibashi), T3 1250 right 55 deg, T4 1442 left 91 deg, T5 1674 left 69 deg (Hibiya), T6 2165 left 94 deg (Ginza 4-chome). Start line s=0 on Chuo-dori. Bends at 360 and 800 to 850. Narrow lane past the glass hall s 1000 to 1240. Tree-lined Naka-dori s 1450 to 1660. Pit lane on the LEFT of Harumi-dori s 1925 to 2138: pit wall at hwL+1.0, lane 3.5 to 9.5 m left of the centre line, garages on the pavement behind the kerb. Railway viaduct crosses the course near s 905 to 960 and s 1770 to 1830, the elevated motorway near s 370 and s 1905.
- `out/fronts.json`: 213 building fronts that the course sees: id, b (building), p0 -> p1 (ground line, outside is to the right of p0->p1, normal n), len, z0 (pavement), z1 (top), s, side, dist.
- **Real things:** building masses, streets, place names and traffic signs follow reality. Shops, brands, logos, adverts, sponsors and characters are ALL invented (Japanese and Latin names). No real company names, logos or product looks, none that read like a real one.
- Units of work go to files of your own folder; generated data goes to `../work/ginza-circuit/` (`OUT`), never into git. Do not commit or push; main does.
- Machine: 4 cores, 15 GB, shared by 6 workers. Use at most 1 thread for long jobs (Cycles: `scene.render.threads_mode='FIXED'; threads=1`, short tests 2). Keep single commands under a minute where possible, longer ones in the background with a log. Stop only processes you started. No installs without need (npm and pip registries work).
- Python: `python3 script.py` (numpy, scipy, shapely, pillow, trimesh, bpy 5.3 are there; blender = `import bpy`). Look at what you make: render small pictures and read them; fix what looks wrong; repeat. Say honestly in your report what you did not check.
- Code comments short, English. No model names or personal data in files.

## Mesh hand-over (core.Mesh)
Buckets `solid` (uv in metres, mat = layer below), `glass` (one room opening per quad, mat `room:<name>`, uv 0..1, size m), `sign` (lit or printed sheet), `leaf` (cut-out cards). One-sided, counter-clockwise outside. Smooth things need their own normals. Real geometry for everything that sticks out or in more than 2 cm near the track; textures for the rest. No z-fighting: layers at least 6 mm apart. No open backs that the player can see.

## Solid layers (tex/materials.json; tile = metres covered by the 1024 px picture)
Ground: asphalt 3, asphalt_new 3, paving_granite 2.4, paving_tile 1.2, paving_sett 1.5, kerb_granite 1.2, tactile 0.6, grate 0.5, concrete 3, line_white 1.0, line_yellow 1.0
Walls: stone_light 2.4, stone_dark 2.4, stone_warm 2.4, granite_rough 1.5, tile_white 1.0, tile_brown 1.2, terracotta 1.2, brick_red 1.2, plaster 3, concrete_board 2.4, concrete_panel 2, metal_panel 2.4, metal_dark 1.2, metal_perf 0.6, louver 0.6, glass_dark 2
Things: steel_paint 1 (white, for tint), steel_rust 2, galvanized 0.8, chrome 1, brass 1, plastic 1 (white, for tint), rubber 0.5, wood 1.5, fabric 0.6 (white, for tint), corrugated 1, roof 4, kerb_paint 1 (white, for tint), tarp 1 (white, for tint), bark 1
Distant buildings, one picture = 4 windows wide x 4 floors high (12.8 x 14.4 m): far_office, far_strip, far_grid, far_glass, far_tile, far_back (mask channel = window pane, the renderer lights them at random)
Files: `<name>_a.jpg` 1024 sRGB colour (no baked light), `<name>_n.jpg` 1024 linear 4:4:4 (R normal x, G normal y (OpenGL, up = green), B roughness when DRY), `<name>_m.jpg` 512 linear (R ambient occlusion, G height, B metal or window mask). All tile. materials.json: {name:{tile, metal, height_mm, porous (0..1 how much rain darkens it), group}}.
Tint: albedo x tint, tint up to 2 allowed. Use few distinct tints per material (Unity turns each pair into one material); pick them from a short list in your code.

## Sheets
`tex/signs.json`: {sheet:{file, px, items:{name:{uv:[u0,v0,u1,v1], w, h (metres), kind}}}}, v up. Sheets: `shop` (fascias, vertical blade signs, small plates), `road` (traffic signs, blue direction boards, signal lenses, plates), `race` (sponsor boards, distance boards, numbers, banners, start gantry), `ads` (posters, lit billboards, LED pictures). `tex/rooms.json`: {name:{uv (in the sheet rooms), w, h, depth, kind: shop|shop_big|cafe|office|office_dark|home|lobby|store, light:[r,g,b]}}; picture = room seen straight on from the window plane, prepared for parallax. `tex/leaves.json`: same form as signs (ginkgo, zelkova, katsura, hedge, ivy, litter).

## Brightness
One unit of emitted radiance = 100 cd/m2. Zenith sky 0.15 to 0.25, western horizon about 1; lit offices 1 to 2.5, shop windows 3 to 7, lit signs 2 to 8, bare lamps and floodlights 20 and more. Colour temperature: shops 2,700 to 4,000 K with some cool white, offices 4,000 to 5,000 K, sky blue.

## Lights
Things that give light: `glow` on faces, plus a list `lights` = [{pos, color:[r,g,b], power (watt, Blender point/spot meaning), radius, dir?, angle? (degrees, full cone), kind}] written as JSON beside your mesh. They are baked into light maps by main; the renderer draws a halo for kind `lamp`, `flood`, `signal`.

## Time (Japan time)
First usable version by 01:50, finished by 03:30. `TZ=Asia/Tokyo date` tells the time. Better a complete simple version early, then improve.

## City data (../work/ginza-circuit/data/*.pkl, from PLATEAU, already in our metres)
`{bldg,tran,frn,brid}_<square>.pkl` = dict(objs=[{id, kind, attr, polys:[[lod, surface, function, ring (n,3), holes, polygon id, ring id], ...]}], tex={ring id:(image path, uv)}). bldg covers 420 m around the course, frn (street furniture) and brid (viaducts) 90 m. Pictures lie beside the .gml files listed in `data/urls.txt` (`<folder of the gml>/<image path>`); they are aerial photos with real signs in them: use them only to look up colours and window patterns, never ship them.

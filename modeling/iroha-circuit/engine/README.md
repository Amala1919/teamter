# Iroha in the page: data and drawing plan

The page is the same engine as Ginza (`../../ginza-circuit/engine`), started with another data folder. `GINZA_WORK=<...>/work/iroha-circuit` makes its `pack.py` read this course. New here:

## Files of `pack_land.py` (`web/data/land/`, index `land.json`)
- `terrain`, `far`: height grids. gzip of all low bytes, then all high bytes, of a u16 grid; undo with `u[y][x] = r + u[y][x-1] + u[y-1][x] - u[y-1][x-1]` (mod 65536), `z = zmin + u/65535*(zmax-zmin)`; row 0 = south, x = x0 + col*step. terrain 1562 x 1215 cells of 2.5 m, far about 30 m cells out to 15 km.
- `near`: u8 distance to the road in units of 2 m, one per 10 m cell.
- `forest`, `undergrowth`: n plants, `stride` byte columns stored one after the other: x lo/hi, y lo/hi, z lo/hi (u16 over `lo`..`hi`), yaw/256 turns, size/100, kind, tier. Sorted by squares; `cells` = [cx, cy, tier, first, count], square of 80 m from `lo`. `kinds` = kind -> names in props/lib (choose by hash of the index).
- `field`: four u8 planes, row 0 = NORTH, 5 m cells, centre of the south-west cell = x0,y0. r: metres above ground up to which mountains take the sun, g: the same with trees, both (v/255)^2*160; b: share of sky seen from the ground; a: height of the trees (v/255)^2*40.
- `ground/{road,edge,wall,rail,bank}_*.npz` and `structures/*.npz` are ordinary meshes (about 0.8 M + 0.2 M triangles) and go through the usual mesh packer. `terr_*` and `far_*` are NOT packed: the page builds them from the grids.

## Drawing plan
1. Terrain: squares of 160 m, steps 2.5 / 5 / 10 / 20 m by distance, skirts of 3 m; leave out faces with a corner nearer than half width + 3.2 m to the centre line (rows with `bridge` or `tunnel` do not count), the bank strips fill that. Material by slope and noise: leaf_litter, rock where steep (normal z < 0.6, projected from the side), grass_dry and gravel in patches, canopy / forest_far beyond the trees (distance > 260 m), tinted by height and large noise, raised by the layer's height.
2. Sun: direction, colour, strength in sky.json (real units, 1 = 100 cd/m2; exposure about 0.0022 in the sun, up to 3 times that in the shade, slow adaptation). Shadows: 3 cascades (12 / 45 / 170 m, 2048 each) from road furniture, trees tier 0 and 1; beyond that and for the mountains the light field: `lit = smoothstep(-1, 1.5, height above ground - r)`, trees `mix(0.25, 1, smoothstep(-2, 4, height above ground - g))`. Leaves let light through (warm glow against the sun).
3. Shade: sky colour by normal from the sky panorama (irradiance as SH) x b x ambient occlusion, plus bounce from the lit slope opposite (warm, about 6 % of the sun).
4. Trees: tier 0 full near 45 m, @1 to 140 m, crossed cards beyond; tier 1 @1 to 90 m; tier 2 cards. Dithered change-over. Wind small.
5. Air: mist in the valley (denser below 950 m and over the river, height fog), aerial perspective blue-grey away from the sun, golden towards it, light shafts through the trees (screen-space radial or shadow-map march at half size).
6. Road: dry asphalt with damp patches in the shade, leaves along the edges, hoar on the grass optional.
7. Tunnels: no sun, no sky; lamps of `structures/*.json`, exposure adapts.

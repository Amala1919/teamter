# Iroha mountain circuit: working agreement

Second course, same tools as `../ginza-circuit` (read its `SPEC.md` first: units, axes, mesh hand-over, layers, sheets, brightness, lights and machine rules all hold here). Only what differs is written here.
**Course:** the two one-way roads of Nikko's Irohazaka joined into one lap of 15,841 m: up the second slope (s 700 to 7,200, 20 lettered bends), through the Akechidaira tunnels (s 7,395 to 7,450 and 7,495 to 8,430), past the lake town (s 9,000 to 9,900), down the first slope (s 10,400 to 14,800, 28 lettered bends), back along the river (s 15,000 to 15,841). 865 to 1,304 m above sea level.
**Scene:** late October, 06:50, the morning of the race. Peak of the autumn colours, clear sky after a cold night, sun just over the ridge (compass 112 deg, 13 deg high: long low gold light, blue shade), thin mist in the valley, damp road with dry tracks in the shade, dry where the sun has been. No people, no traffic. First person at 1.6 m, from a car at 1.1 m. Target: a photograph.

- `import paths` in this folder sets the work folder (`../work/iroha-circuit`) and then `from core import *` works as in Ginza (`Course`, `ground`, `Mesh`, `place`). Course rows also have `tunnel` and `bridge` (0/1). World origin 36.737 N 139.514 E, x east, y north.
- `out/track.png` map with s marks; `out/bends.json` the 48 bends that carry the letters of the iroha poem (kana, no, s, apex, a, b, side L/R, deg, r, z); `out/sides.npz` railL, railR (guard rail there, one value per 2 m of s), `out/ground.npz` z, kind (0 slope, 1 road, 2 shoulder), wallL, wallR (height of the retaining wall per metre), dem.
- Cross-section from the centre line: road to hw (`hwL`/`hwR`, 3.55 m, wider in bends), gutter to hw+0.62, gravel to hw+1.5; wall face from hw+1.42 leaning back .22 per metre of height; guard rail beam at hw+0.95; slope from hw+2.2 on. Things that stand beside the road: at hw+0.7 to hw+1.3 in front of walls, hw+1.4 to hw+2.0 behind the rail.
- `ground(xy)` is the slope outside hw+3; between hw+1.5 and hw+3 use the road height minus 0 to 0.3 m.
- Real things: road shape, terrain, place names, the letter signs' idea and traffic signs. Shops, brands, sponsors, characters: all invented.

## New layers (same files and form as in Ginza, written to `../work/iroha-circuit/tex/`; tile in metres)
leaf_litter 3 (beech and maple leaves on dark soil, twigs), rock 5 (andesite cliff, columnar cracks, lichen), gravel 1.5, stone_wall 3 (concrete-block masonry laid diagonally, 30 cm blocks, moss in the joints, weep holes), crib 6 (sprayed concrete grid frames 1.5 m with grass and stones between), guardrail 1 (white painted steel, chalky, rust at the bolts), grass_dry 2, moss_rock 2, forest_far 80 (canopy seen from the air in autumn colours: rust, gold, ochre, bare grey, dark green conifers; strong height), canopy 12 (the same from closer)
Sheets for `leaf`: maple_red, maple_orange, beech_gold, oak_rust, birch_yellow, larch_gold, cedar_green, bare_twigs, bush_red, bush_yellow, fern_brown, kumazasa (green bamboo grass with pale edge), susuki (pampas grass), litter_cards; and one sheet `tree_far` with 16 whole trees seen from the side for far cards (with soft baked shading, light from the left).
Signs sheet `iroha`: 48 letter boards (white hiragana on a brown wooden board, number and height below), chevron boards (red on white, yellow on black), brown place boards (明智平, 黒髪平, 中禅寺湖, 華厳滝, 馬返), height marks each 100 m, bend signs, start gantry IROHA MOUNTAIN CIRCUIT / いろは峠サーキット 15,841 m; sponsors come from Ginza's sheet `race`.

## Time
Written when known. `TZ=Asia/Tokyo date`.

# Fushimi Inari: working agreement

The shrine at the foot of Mt Inari in Kyoto, from the great approach through the tower gate and the main halls, up the steps and through the tunnels of vermilion torii to the inner hall (Okusha).
First aim: **pictures so beautiful that they look almost too good for a photograph** (path traced, 4K). Second: the same place to walk through in the browser and in Unity.
The rules of the client come first: `/home/user/basyo/guide/00_instructions.md` (everything real close up, no plain one-colour surfaces, look at your own pictures, never claim what was not done). Numbers come from `../guide/` (20 buildings, 30 materials, 40 light, 60 nature). Facts about this place: `../work/fushimi-inari/refs/ARCH.md` and `TORII.md` with photos beside them (to look at only, never to copy into textures).

**Scene:** last week of November. It rained until four in the morning; now the air is clear above and thin mist hangs between the trees. Evergreen forest (camphor, chinquapin, oak, cedar, cypress, bamboo further up) with single maples in full red and orange. Nobody is there yet: stone freshly swept, leaves only where the wind leaves them. Three lights are made from one model:
| name | when | light |
|---|---|---|
| `asa` | 07:40 | sun 9 to 14 deg high from the east-south-east (compass 125), gold, long shafts through mist, wet stone |
| `hiru` | 15:10 | sun 18 deg, compass 228, clear blue sky: the gate faces west and glows |
| `yoi` | 17:10 | blue hour, lanterns lit, wet stone mirrors them |

## Frame
- Metres, **x east, y north, z up** (sea level; the gate stands at the origin on about 40 m). `from kit import *` gives `Mesh`, `place`, `ground(xy)`, `Line`, folders and the geometry kit; read `fi.py` and `kit.py` first. Do not change them, `render/`, or this file; ask main.
- Hand-over = `core.Mesh`: buckets `solid`, `sign` (printed sheets), `leaf`. One-sided faces, counter-clockwise outside, smooth normals of your own on round things. uv in METRES for `solid`, 0..1 in the sheet for `sign` and `leaf`. Wood grain runs along **v**. Nothing closer than 4 mm to another surface in the same plane.
- `tint` colour factor (keep to a few values), `glow` light given off (1 = 683 cd/m2), `size`=(moss, wear) per vertex: 1 normal, 0 none, up to 3 heavy. Put moss where water stays, wear where hands and feet go.
- `save('folder/name', mesh, **facts)` writes `work/fushimi-inari/geo/folder/name.npz`. Things that occur many times are made once around their own origin (foot of the thing at 0,0,0, front towards **-y**) and placed by `out/place_<who>.json`: `[{"geo":"folder/name","m":[12 numbers, 3 rows of a 4x4],"dry":0|1, ...}]`.
- Detail: these models are seen from 1 m away in 4K. Round edges (`block`, `plate` with bevel 3 to 10 mm), round posts with 48 sides, real joints, real thickness. Do not save triangles on what stands near a path (a torii may have 6,000, a hall 1,500,000); a separate light version comes later, so build with a parameter `q` (1 = full, .3 = light) where it is easy.
- `check(mesh, name)` must report 0 faces turned the wrong way.

- Halls are built in their own frame: origin in the middle of the plan at ground height, front towards **-y** (so x runs to the right for somebody who arrives), one file per hall (`halls/gate`, ...) plus parts that repeat as own files. `site/plan.py` (`HALLS`, `at(name)`) turns and places them; sizes there are measured over the eaves on the aerial photo (within about .5 m).

## Looking
`python3 render/look.py <geo name> <out.png> [az=30 el=15 dist=auto mm=50 at=x,y,z light=asa|hiru|yoi spp=24 w=800 h=600]` renders one thing on a grey floor with a 1.60 m grey figure beside it. Read the picture, fix what looks wrong, repeat. **Memory: every script that imports bpy must first call `from seat import seat; seat(GB)` (render/seat.py) with the most it will need (look.py takes 2, a whole scene 7; stay below 2.5 for your own viewers: fewer triangles, small textures with `S.render.use_simplify=True; S.cycles.texture_limit_render='1024'`).** Jobs that skip this get killed, or kill those of others. Use 1 thread (default) and small pictures; the machine has 4 cores and 15 GB for everybody. Long jobs in the background with a log. Stop only processes you started.

## Surfaces (`tex/materials.json`, pictures in `work/fushimi-inari/tex/`)
`name: {"tile":[w,h] metres, "a","n","r","h": files, "iso": may be turned (no direction), "metal","coat","coat_rough","porous","moss" 0..1 how gladly moss grows,"dirt" 0..1,"micro" mm of fine relief,"macro","vary"}`. Colours are linear-correct sRGB files without shading; normals OpenGL (green = up).
shu_new, shu_mid, shu_old (vermilion paint on round and flat wood: fresh and glossy / a few years old / faded towards pink, cracked), sumi (black lacquer sleeve, glossy), sumi_old (black top beam, tarred cloth look, dull), footing (white concrete ring), wood_hinoki (new), wood_old (silver grey), wood_dark (stained brown), wood_floor, hiwada (cypress bark roof seen from above), hiwada_cut (its thick cut edge), copper_green, copper_brown, kawara, plaster, granite_pave (single slab face), granite_rough (split), granite_old (weathered, lichen), granite_smooth (fine, statues), concrete_old, gravel_white, gravel_brown, soil (trodden path), litter (forest floor with leaves), moss, gold, bronze, iron, rope, paper, cloth_red, cloth_white, cloth_purple, bark_sugi, bark_hinoki, bark_kusu, bark_shii, bark_momiji, bamboo
Sheets (`signs.json`, `leaves.json`): `{sheet: {"file","px":[w,h],"items":{name:{"uv":[u0,v0,u1,v1],"w","h" metres}}, "alpha":true|false, "strips":[columns,rows]}}`, v up.

## Invented and real
Real: shape of the ground, places and sizes of the halls, place names, the words 奉納. **Invented: every donor, company, person, phone number and advert on torii, lanterns, flags and plaques.** No real names, none that read like a known company.

## Files
Scripts in this folder (committed by main only; you do not use git), all results in `../work/fushimi-inari/` (never committed). Short comments in English. No model names, no personal data, no absolute paths in files.

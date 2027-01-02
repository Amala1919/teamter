# Real wherever one takes a picture

New aim of the client (2 Jan): browser version and Unity package, **and a picture taken anywhere must look like a photograph**. So far only the views of the photo quiz were brought to that level. `render/survey.py` takes pictures at places, directions, heights and lenses drawn by lot; what they show decides the order of work. No lamp, screen or exchange per picture; everything is the shared model.

**Cut down the same day by the client: only the part from the stairs behind the main hall (x 72) over the terrace, the hill way with the thick torii, the fork and both tunnels to the square of the inner hall.** Everything west of it stays as it was for the photo quiz and is not part of the browser version or the Unity package; it may only be seen from far, looking back from the top of the stairs.

## What the first lot showed (seed 11, work/.../survey/a)
| place | weak because |
|---|---|
| approach | setts all the same pillow; nothing beside the lane but bare earth; no car park, no walls in front of it, no town; south side had trees where the car park is |
| front of the gate | the world ends after 200 m: horizon like a sea; black end faces of the wall |
| courts | gravel white and even (the real one is **dark grey**, crossed by lanes of granite slabs); steps of 25 cm at the border of surfaces; buildings round the court missing; a sprig floats in the air |
| behind the main hall | leaf carpet without undergrowth, sky between the trunks, no hill behind |
| stairs (good) | bare banks left and right |
| square of the inner hall | black floor under the hall, one even gravel (real: tan, sandy, with a lane of slabs), no stone wall, no racks, tents, signs |
| tunnels | colours from yellow to pink side by side (mended since) |

## Where one can stand
The public ways only, closed by what closes them in reality (walls, fences, ropes, hedges, kerbs with planting): approach, place in front of the gate, courts, way north of the halls, stairs, hill way, both tunnels, square of the inner hall. Not the wood, not the car park.

## Who does what
| part | files | worker |
|---|---|---|
| ground kinds, land meshes, survey, far hills, packages | `site/zones.py`, `site/floor.py`, `render/survey.py`, `web/` | main |
| tunnels, thick torii on the hill, stairs, paving, floor materials | `torii/`, `stone/`, `tex/` | surfaces |
| wood, undergrowth, banks, edge of the wood at the squares | `nature/` | plants |
| inner square, terrace with the Tamayama shrine, houses and things along the way | `precinct/`, `halls/`, `props/` | buildings |

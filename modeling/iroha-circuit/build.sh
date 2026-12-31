#!/bin/bash
# build.sh <course|tex|ground|structures|props|light|web|unity|all>   -> ../work/iroha-circuit   (Ginza's tex and props first: this course takes sheets, layers and race things from them)
# Written down from the steps that were run one by one; the whole chain has not been run in one go.
set -euo pipefail; cd "$(dirname "$0")"; export GINZA_WORK="$PWD/../work/iroha-circuit"
course() { python3 course/road.py; python3 course/dem.py; python3 course/track.py; python3 course/bends.py; python3 ../ginza-circuit/course/line.py; }
tex() { (cd tex && for f in layers_iroha trees leaves_iroha decals_iroha signs_iroha signs_rest signs_goods signs_shopfit sky_morning; do python3 $f.py; done); }
ground() { for f in terrain road slope forest; do python3 ground/$f.py; done; }
structures() { (cd structures && bash build.sh); }
props() { (cd props && python3 sheet_spray.py && python3 trees.py && python3 under.py all && python3 road.py && python3 race.py && python3 sheet_way.py && python3 place.py && python3 audit.py); }
light() { python3 bake/morning.py; }
web() { python3 engine/pack.py; }
unity() { for w in tints ground landmark props land tables; do python3 unity/export.py $w; done; }
if [ "${1:-}" = all ]; then for s in course tex ground structures props light web unity; do echo "== $s"; $s; done; else "${1:?usage: build.sh <step>}"; fi

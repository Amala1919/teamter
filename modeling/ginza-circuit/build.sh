#!/bin/bash
# build.sh <course|tex|ground|landmark|facade|props|light|web|unity|all>   -> ../work/ginza-circuit
# Written down from the steps that were run one by one; the whole chain has not been run in one go. ground runs twice: the pit markings need the garages from props.
set -euo pipefail; cd "$(dirname "$0")"
course() { python3 course/fetch.py; python3 course/plan.py; python3 course/centre.py; python3 course/track.py; python3 course/line.py; }
# FONTS = folder with the unpacked @fontsource packages named in tex/FONTS.md
tex() { (cd tex && { [ -z "${FONTS:-}" ] || python3 fonts.py "$FONTS"; } && for f in layers far posters signs rooms_layout rooms leaves sky; do python3 $f.py; done && python3 rooms.py --sheet); }
ground() { python3 ground/make.py; python3 ground/ring.py; python3 bake/faces.py '../work/ginza-circuit/ground/*.npz'; }
facade() { (cd facade && sh all.sh); }
landmark() { (cd landmark && sh build.sh); }
props() { (cd props && python3 build.py && python3 place.py); }
light() { bake/bakeall.sh 4; }
web() { python3 engine/pack.py; }
unity() { for w in tints ground fronts landmark back props solid tables; do python3 unity/export.py $w; done; python3 unity/check.py; }
if [ "${1:-}" = all ]; then for s in course tex ground landmark facade props ground light web unity; do echo "== $s"; $s; done; else "${1:?usage: build.sh <step>}"; fi

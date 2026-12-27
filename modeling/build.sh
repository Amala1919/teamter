#!/bin/bash
# build.sh <car> [parts|check|mesh|glb|overlay|all] [part names]
#   parts    write the Partdown part files            (Python only)
#   check    build the whole car and list problems    (needs CAD)
#   mesh     export one STL per part, or only the parts named (needs CAD)
#   glb      merge the STLs into one coloured GLB
#   overlay  lay the model over the four-view drawing (needs the drawing)
# CAD is the command that runs the 3D Builds build tool, see README.md.
# crz-gt300, vemac-rd350r, ts010 and rolling-houses are built straight into game files and need no CAD:
#   parts    build it: FBX with three detail levels, textures, GLB
#   check    read the FBX back and measure it
#   overlay  lay the model over the four-view drawing or the photographs (needs them)
#   viewer   files for the web viewer (vemac-rd350r, ts010, rolling-houses)
set -euo pipefail
cd "$(dirname "$0")"
car=${1:?usage: build.sh <car> [step] [part names]}; step=${2:-parts}; only=("${@:3}")
[ -f "$car/paths.py" ] || { echo "no such car: $car" >&2; exit 1; }
cd "$car"
W=$(python3 -c 'import paths; print(paths.W)')
if [ "$car" = crz-gt300 ]; then
  case $step in
    parts) python3 make.py ;;
    check) python3 check.py ;;
    overlay) printf '%s\n' side front rear top | xargs -P 4 -I{} python3 compare.py {} ;;
    all) python3 make.py; python3 check.py; printf '%s\n' side front rear top | xargs -P 4 -I{} python3 compare.py {} ;;
    *) echo "unknown step for $car: $step" >&2; exit 1 ;;
  esac
  exit
fi
if [ "$car" = rolling-houses ]; then
  # exteriors, rooms and the crew are baked two at a time with two threads each
  bake() { printf '%s\n' "kettle ext 4096" "kettle int 4096" "lantern ext 4096" "lantern int 4096" "crew ext 2048" | T=2 xargs -P 2 -I{} sh -c 'python3 bake.py {}'; }
  make() { printf '%s\n' kettle lantern cargo | xargs -P 2 -I{} python3 make.py {}; python3 crew_make.py; cp readme_unity.txt "$W"ROLLING_HOUSES/README.txt; }
  check() { python3 uvcheck.py; for m in kettle lantern crew; do python3 flips.py $m; done; python3 motioncheck.py; python3 crewcheck.py; printf '%s\n' Yuwakashimaru Yobinto RH_Cargo | xargs -P 2 -I{} python3 check.py {}; }
  case $step in
    parts) bake; make ;;
    check) check ;;
    viewer) python3 viewer.py "$W"viewer ;;
    all) bake; make; check; python3 viewer.py "$W"viewer ;;
    *) echo "unknown step for $car: $step" >&2; exit 1 ;;
  esac
  exit
fi
if [ "$car" = vemac-rd350r ] || [ "$car" = ts010 ]; then
  photos() { if [ "$car" = ts010 ]; then printf '%s\n' J M T F S; else printf '%s\n' A B C D E; fi; }
  overlay() { [ -f "$W"cams.pkl ] || python3 photos.py; photos | xargs -P 4 -I{} python3 compare.py glb {}; }
  case $step in
    parts) python3 make.py ;;
    check) python3 ../kit/check.py ;;
    overlay) overlay ;;
    viewer) python3 ../kit/viewer.py "$W"viewer ;;
    all) python3 make.py; python3 ../kit/check.py; overlay; python3 ../kit/viewer.py "$W"viewer ;;
    *) echo "unknown step for $car: $step" >&2; exit 1 ;;
  esac
  exit
fi
need_cad() { [ -n "${CAD:-}" ] || { echo "set CAD to the 3D Builds build command (see README.md)" >&2; exit 1; }; }

parts() {
  if [ "$car" = gt300 ]; then
    for s in build build2 build3 prune asm; do echo "$s"; python3 $s.py > /dev/null; done
  else
    for s in build_side build_main build_det; do echo "$s"; python3 $s.py > /dev/null; done
  fi
  echo "$(ls "$W"project/*.part.txt | wc -l) parts in ${W}project"
}
check() {
  need_cad
  $CAD "$W"project --picture "$W"look.png --view iso,right --minutes 20 > "$W"build.log 2>&1 || true
  grep -E '^ERROR|OVERLAP|Errors:' "$W"build.log | cut -c1-240 | sort -u || true
}
mesh() {
  need_cad
  # exported from a copy that has no assembly, so that each part stands alone
  rm -rf "$W"ex; mkdir -p "$W"ex/project; cp "$W"project/*.part.txt "$W"ex/project/
  export W
  { if [ ${#only[@]} -gt 0 ]; then printf '%s\n' "${only[@]}"; else ls "$W"ex/project | sed 's/\.part\.txt$//'; fi; } | xargs -P 4 -I{} sh -c \
    'rm -f "$W"stl/{}.stl; $CAD "$W"ex/project --only {}.part --stl "$W"stl/{}.stl > "$W"ex/{}.log 2>&1 || true; [ -s "$W"stl/{}.stl ] || echo "FAIL {}"'
}
glb() { python3 mkglb.py; }
overlay() {
  if [ -f render.cjs ]; then node render.cjs "$W$car.glb" "$W"ov/ ids; fi
  python3 overlay.py
}
case $step in
  parts|check|mesh|glb|overlay) $step ;;
  all) parts; check; mesh; glb; overlay ;;
  *) echo "unknown step: $step" >&2; exit 1 ;;
esac

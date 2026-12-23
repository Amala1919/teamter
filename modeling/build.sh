#!/bin/bash
# build.sh <car> [parts|check|mesh|glb|overlay|all] [part names]
#   parts    write the Partdown part files            (Python only)
#   check    build the whole car and list problems    (needs CAD)
#   mesh     export one STL per part, or only the parts named (needs CAD)
#   glb      merge the STLs into one coloured GLB
#   overlay  lay the model over the four-view drawing (needs the drawing)
# CAD is the command that runs the 3D Builds build tool, see README.md.
set -euo pipefail
cd "$(dirname "$0")"
car=${1:?usage: build.sh <car> [step] [part names]}; step=${2:-parts}; only=("${@:3}")
[ -f "$car/paths.py" ] || { echo "no such car: $car" >&2; exit 1; }
cd "$car"
W=$(python3 -c 'import paths; print(paths.W)')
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

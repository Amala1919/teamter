#!/bin/sh
# all structures -> ../../work/iroha-circuit/structures/ (built aside, then moved in one go)
set -eu
cd "$(dirname "$0")"; O=$(cd ../../work/iroha-circuit && pwd)/structures; export LMDIR="$O/stage"; mkdir -p "$LMDIR"
for s in tunnel bridges town station falls clear; do python3 $s.py; done
python3 -c "import iro, tints; tints.main(.17, .2)"
python3 check.py
mv -f "$LMDIR"/*.npz "$LMDIR"/*.json "$O"/
rm -f "$LMDIR"/.keep_town "$LMDIR"/.keep_spots "$LMDIR"/.keep_station "$LMDIR"/.keep_falls "$LMDIR"/lake.info; rmdir "$LMDIR"

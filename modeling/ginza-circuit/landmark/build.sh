#!/bin/sh
# all landmark files -> ../../work/ginza-circuit/landmark/ (built aside, then moved in one go)
set -eu
cd "$(dirname "$0")"; O=$(cd ../../work/ginza-circuit && pwd)/landmark; export LMDIR="$O/stage"; mkdir -p "$LMDIR"
for s in clock blocks hall rail road cull tints check; do python3 $s.py; done
mv -f "$LMDIR"/optional/* "$O"/optional/; mv -f "$LMDIR"/*.npz "$LMDIR"/*.json "$O"/
rmdir "$LMDIR"/optional "$LMDIR"

#!/bin/sh
# whole light calculation: bakeall.sh <threads> [steps] ; samples per step below; log in work/ginza-circuit/light/bake.log
cd "$(dirname "$0")"; L=${GINZA_WORK:-../../work/ginza-circuit}/light; export THREADS=$1; mkdir -p $L/snap; S=${2:-"copy pts_sky atlas_sky pts_lamp atlas_lamp env finish"}
one() { case $1 in
copy) for d in ground facade/fronts facade/back landmark props/lib; do rm -rf $L/snap/$d; mkdir -p $L/snap/$d; cp $L/../$d/*.npz $L/../$d/*.json $L/snap/$d/ 2>/dev/null; done; cp $L/../props/placed.json $L/snap/props/; python3 light.py plan;;
pts_sky) SPP=8 python3 light.py points sky;; pts_lamp) SPP=10 python3 light.py points lamp;;
atlas_sky) SPP=5 python3 light.py atlas sky;; atlas_lamp) SPP=5 python3 light.py atlas lamp;;
env) ESPP=5 python3 light.py env sky 0 1 && ESPP=6 python3 light.py env lamp 0 1;;
finish) python3 light.py finish;; esac; }
( for s in $S; do one $s || { echo "ERROR in $s"; exit 1; }; done; echo ALL DONE ) 2>&1 | grep --line-buffered -E " s |DONE|rror|line " > $L/bake.log

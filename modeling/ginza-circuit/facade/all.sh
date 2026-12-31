#!/bin/bash
# whole facade folder: wall heights, fronts, buildings behind, second sides, checks. Set FACADE=<folder> to build somewhere else (copy extra, tops, seen, double .json there first).
# twoside_landmark.py also changes work/landmark (files done before are skipped; run it again after the landmarks are rebuilt)
# seen.json comes from seen.py, double.json from "ray.py x.png scan=11"; both need embreex and only have to be made again when the shapes change
cd "$(dirname "$0")" && export OPENBLAS_NUM_THREADS=1 && python3 tops.py && python3 make.py && python3 back.py && python3 twoside.py && python3 twoside_landmark.py && python3 check.py && python3 check2.py

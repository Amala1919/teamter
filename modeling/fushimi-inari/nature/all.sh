#!/bin/bash
# makes every plant: about 6 minutes with one thread
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1
python3 veins.py
python3 trees.py shii_a shii_b shii_c kashi_a kashi_b kashi_c kusu_a kusu_b kusu_c under_a under_b under_c
for c in red orange gold green; do python3 trees.py momiji_${c}_a momiji_${c}_b momiji_${c}_c; done
python3 small.py
python3 strips.py make
python3 trees.py young_a young_b
python3 conifers.py sugi_a sugi_b sugi_c hinoki_a hinoki_b hinoki_c bamboo_a bamboo_b bamboo_c

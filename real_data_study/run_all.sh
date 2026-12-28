#!/bin/bash
# Rebuild everything. Needs raw/m5x/sales_train_evaluation.csv, raw/frn/train.parquet and raw/SupplyGraph (see README.md).
set -e; cd "$(dirname "$0")"; mkdir -p out paper/figures
gcc -O3 -march=native -shared -fPIC -o src/sim.so src/sim.c -lm
for s in m5 checks tune test_main per_run recheck sens extra more bound relci real_stockouts real_orders figs figdata figs2 supp paper; do echo "== $s"; python3 src/$s.py; done

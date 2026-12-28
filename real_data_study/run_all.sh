#!/bin/bash
# Rebuild everything. Needs raw/m5x/sales_train_evaluation.csv, raw/frn/train.parquet and raw/SupplyGraph (see README.md); src/get_firms.py downloads the customs records.
set -e; cd "$(dirname "$0")"; mkdir -p out paper/figures
gcc -O3 -march=native -shared -fPIC -o src/sim.so src/sim.c -lm
for s in m5 checks tune test_main per_run recheck sens extra more bound relci real_stockouts real_orders get_firms firms recheck_firms sourced premium_sourced short figs figdata figs2 figs3 supp paper; do echo "== $s"; python3 src/$s.py; done
python3 src/revision.py --retune

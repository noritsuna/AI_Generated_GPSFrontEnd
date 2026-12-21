#!/bin/bash
D=$HOME/pdk/gf180mcuD/libs.tech/klayout/tech/drc/gf180mcu.drc
OUT=/tmp/claude-1000/s/130916660168/scratchpad/drc
for g in "$@"; do
  b=$(basename $g .gds)
  for mt in 11K 30K; do
    klayout -b -r $D -rd input=$g -rd report=$OUT/${b}_$mt.lyrdb -rd metal_level=5LM -rd metal_top=$mt -rd mim_option=B -rd "decks=all,-antenna,-density,-cup" -rd workers=4 -rd threads=1 > $OUT/${b}_$mt.log 2>&1
    n=$(grep -c "<item>" $OUT/${b}_$mt.lyrdb)
    echo "$b $mt items=$n rc=$?"
  done
done
echo ALLDONE

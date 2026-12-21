#!/bin/bash
export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
cd $(dirname $0)
(python3 s11.py tt 1.048 min 500 1000 2000 4000 8000 16000 > s11_tt_min.out 2>&1; python3 s11.py tt 1.048 max 10 20 40 80 160 320 > s11_tt_max.out 2>&1) &
printf "%s\n" "1" "5" "10" "20" "50" "1 20 30" "1 50 30" "1 50 100" | xargs -P 3 -I{} sh -c 'python3 s10.py tt {} >> s10_tt.out 2>&1'
wait; echo done > s1011.done

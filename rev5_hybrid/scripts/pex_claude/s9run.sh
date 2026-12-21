#!/bin/bash
# all three corners of the whole-macro transient, detached
export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
cd $(dirname $0)
python3 s9.py tt 1 min > s9_tt.out 2>&1 &
python3 s9.py ss 3 min > s9_ss.out 2>&1 &
python3 s9.py ff 0 min > s9_ff.out 2>&1 &
wait; echo done > s9.done

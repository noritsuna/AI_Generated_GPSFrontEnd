#!/bin/bash
# bandgap start-up Monte Carlo: present circuit and the start-up change, corners x ramp times
export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
cd $(dirname $0)
(python3 bgr_mc.py tt 3.3 27 40 > bgr_mc_orig_tt.out 2>&1; python3 bgr_mc.py ss 3.0 -40 20 > bgr_mc_orig_ssc.out 2>&1; python3 bgr_mc.py ff 3.6 125 20 > bgr_mc_orig_ffh.out 2>&1) &
(FIX=1 python3 bgr_mc.py tt 3.3 27 40 > bgr_mc_fix_tt.out 2>&1; FIX=1 python3 bgr_mc.py tt 3.3 27 20 10e-3 > bgr_mc_fix_tt_slow.out 2>&1) &
(FIX=1 python3 bgr_mc.py ss 3.0 -40 30 > bgr_mc_fix_ssc.out 2>&1; FIX=1 python3 bgr_mc.py ss 3.0 125 30 > bgr_mc_fix_ssh.out 2>&1; FIX=1 python3 bgr_mc.py ss 3.0 -40 15 10e-3 > bgr_mc_fix_ssc_slow.out 2>&1) &
(FIX=1 python3 bgr_mc.py ff 3.6 -40 30 > bgr_mc_fix_ffc.out 2>&1; FIX=1 python3 bgr_mc.py ff 3.6 125 30 > bgr_mc_fix_ffh.out 2>&1; FIX=1 python3 bgr_mc.py ff 3.6 125 15 10e-3 > bgr_mc_fix_ffh_slow.out 2>&1) &
wait; rm -f bgm_*.spice bgm_*.log; echo done > bgr_mc.done

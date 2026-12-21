#!/bin/bash
# Re-verification after the crossover fix (2026-12-13): official DRC on all regenerated GDS, then README 4.2 EM for vco_oct_sym_3t
export PATH="$HOME/tools/openEMS/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/tools/openEMS/lib:$LD_LIBRARY_PATH"
PY="$HOME/tools/openEMS/venv/bin/python3"
I=$HOME/GPS/inductor
L=$I/verify_20261212/after_fix_logs; mkdir -p $L
( $PY $I/drc_check.py $I/out/vco_oct_sym_3t.gds $I/out/test_oct_sym_2t.gds $I/out/test_oct_sym_4t.gds $I/out/test_sq_sym_3t.gds \
     $I/teg_7pad/teg7p_cal_open_short.gds $I/teg_7pad/*/*.gds --metal-top 30K,11K > $L/drc.log 2>&1; echo "DRC rc=$?" ) &
( cd $I/out
  $PY $I/sim_openems.py $I/out/vco_oct_sym_3t.json --mode diff --metal-option 30k --f-stop 12.0 --f-target 3.15 > $L/em_30k_diff.log 2>&1; echo "em_30k_diff rc=$?"
  $PY $I/sim_openems.py $I/out/vco_oct_sym_3t.json --mode diff --metal-option 11k --f-stop 12.0 --f-target 3.15 > $L/em_11k_diff.log 2>&1; echo "em_11k_diff rc=$?"
  $PY $I/sim_openems.py $I/out/vco_oct_sym_3t.json --mode 2port --metal-option 30k --f-stop 20.0 --f-target 3.15 > $L/em_30k_2port.log 2>&1; echo "em_30k_2port rc=$?" ) &
wait
echo ALLDONE

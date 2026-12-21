#!/bin/bash
export PATH="$HOME/tools/openEMS/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/tools/openEMS/lib:$LD_LIBRARY_PATH"
PY="$HOME/tools/openEMS/venv/bin/python3"
O=/tmp/claude-1000/s/130916660168/scratchpad/em
F=/home/noritsuna/GPS/inductor/verify_20261212/fix
cd $O
run(){ tag=$1; shift; $PY $HOME/GPS/inductor/sim_openems.py "$@" --out-dir $O --tag $tag > $O/$tag.log 2>&1; echo "$tag rc=$?"; }
run vco11k_full_orig $F/vco3t_orig.json --mode 2port --metal-option 11k --f-stop 20 --f-target 3.143 --mesh-cell 2.0 &
run vco11k_full_fix  $F/vco3t_fix.json  --mode 2port --metal-option 11k --f-stop 20 --f-target 3.143 --mesh-cell 2.0 &
run vco30k_full_fix  $F/vco3t_fix.json  --mode 2port --metal-option 30k --f-stop 20 --f-target 3.143 --mesh-cell 2.0 &
wait
run lna30k_m2 $HOME/GPS/inductor/out/lna_oct_single_3t.json --mode 2port --metal-option 30k --f-stop 20 --f-target 1.575 --mesh-cell 2.0
while pgrep -f "[t]ag vco30k_full_orig" >/dev/null; do sleep 10; done
echo ALLDONE

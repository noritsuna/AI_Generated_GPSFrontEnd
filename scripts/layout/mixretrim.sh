#!/bin/sh
# set gen_cells.LO_TRIM to "$1" (python dict text), regenerate schematics / netlists, rebuild + extract the mixer, print the LO pin loads
cd $HOME/GPS_v2 && export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
python3 - "$1" <<'P'
import re,sys
f="scripts/gen_cells.py"; s=open(f).read()
s,n=re.subn(r"^LO_TRIM = \{.*\}$","LO_TRIM = "+sys.argv[1].replace("'",'"'),s,flags=re.M); assert n==1
open(f,"w").write(s)
P
python3 scripts/gen_cells.py | tail -1
(cd scripts && python3 -c "
import run
for n in ('tb_mixer','tb_full','gnss_afe_analog'): run.netlist(n)")
cd scripts/layout && python3 -u build_all.py mixer_iq 2>&1 | tail -1
python3 -c "import lvs, pexsim; lvs.pex('mixer_iq', pexsim.MAG)" > /dev/null 2>&1
python3 lo_trim.py --nopex 2>&1 | tail -3
echo RETRIM_DONE

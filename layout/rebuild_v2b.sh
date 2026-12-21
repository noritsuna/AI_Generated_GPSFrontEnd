#!/bin/bash
# v2 mesh / CBPF rework: cbpf_c (notch fill) -> if_iq (re-using the finished sub-blocks) -> top macro with the new mesh
export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
cd $HOME/GPS_v2/scripts/layout
python3 build_all.py cbpf_c > ../../layout/v2b_cbpf_c.log 2>&1
grep -q "cbpf_c .*DRC=0 LVS=OK" ../../layout/v2b_cbpf_c.log || { echo "cbpf_c failed" > ../../layout/v2b_done; exit 1; }
REUSE=vgac,vgab,vgab_fix,vgac_fix,cbpf_a,cbpf_b,cbpf_c,bias_iq python3 build_all.py if_iq > ../../layout/v2b_if_iq.log 2>&1
grep -q "if_iq .*DRC=0 LVS=OK" ../../layout/v2b_if_iq.log || { echo "if_iq failed" > ../../layout/v2b_done; exit 1; }
CORE_H=1585000 SIDE=7000 python3 top_build.py > ../../layout/v2b_top.log 2>&1
echo "top done" > ../../layout/v2b_done

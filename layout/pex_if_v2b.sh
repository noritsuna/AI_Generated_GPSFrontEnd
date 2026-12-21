#!/bin/bash
# IF block after the CBPF wiring change: PEX again, then the IF chain at the three gain settings (as doc/v2/ifiq_pex_*.log)
export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
cd $HOME/GPS_v2/scripts/v2
python3 pex_v2.py if_iq > ../../doc/v2/pex_v2b.log 2>&1
for g in 000 111 333; do
  IFIQ_PEX=1 python3 ifiq_ac.py tt_tt_tt_27_3.3_6_$g > ../../doc/v2/ifiq_pexb_$g.log 2>&1
done
echo done > ../../layout/pex_if_v2b.done

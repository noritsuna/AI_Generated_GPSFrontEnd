#!/bin/sh
cd $HOME/GPS_v2/scripts/layout && export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
CORE_H=1585000 SIDE=7000 python3 -u top_build.py > ../../layout/top_build_v2e.log 2>&1; echo "top_build exit $?"
CORE_H=1585000 SIDE=7000 python3 -u top_wires.py > ../../layout/top_wires_v2e.log 2>&1; echo "top_wires exit $?"
python3 -u export_macro.py > ../../layout/export_v2e.log 2>&1; echo "export exit $?"
python3 -u mslot_check.py > ../../layout/mslot_v2e.log 2>&1; echo "mslot exit $?"
echo TOP_DONE

#!/bin/bash
cd $HOME/GPS_v2/scripts/layout
GRID=0.5 RSH5=0.049 ENTRY=pins python3 ir_drop.py ../../layout/gds/gnss_afe_analog.gds ../../layout/block_currents_v2.json > ../../layout/review/em_v2/ir_drop_v2c_g05.log 2>&1
cp -p ../../layout/ir_drop.json ../../layout/review/em_v2/ir_drop_v2c_g05.json
GRID=0.5 RSH5=0.049 ENTRY=pins python3 ir_drop.py ../../layout/gds/gnss_afe_analog.gds ../../layout/block_currents_v2max.json > ../../layout/review/em_v2/ir_drop_v2cmax_g05.log 2>&1
cp -p ../../layout/review/em_v2/ir_drop_v2c_g05.json ../../layout/ir_drop.json
echo done > ../../layout/ir_g05.done

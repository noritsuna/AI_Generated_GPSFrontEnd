#!/bin/bash
# top macro with power_mesh2 (gap sharing) -> export -> IR drop / EM at typical and maximum currents
export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
cd $HOME/GPS_v2/scripts/layout
rm -f ../../layout/v2c_done
CORE_H=1585000 SIDE=7000 python3 top_build.py > ../../layout/v2c_top.log 2>&1
if grep -q "DRC 0 " ../../layout/v2c_top.log && grep -q "LVS OK" ../../layout/v2c_top.log; then
  python3 export_macro.py > ../../layout/v2c_export.log 2>&1
  GRID=1.0 RSH5=0.049 ENTRY=pins PROFILE=100 python3 ir_drop.py ../../layout/gds/gnss_afe_analog.gds ../../layout/block_currents_v2.json > ../../layout/review/em_v2/ir_drop_v2c.log 2>&1
  cp -p ../../layout/ir_drop.json ../../layout/review/em_v2/ir_drop_v2c.json
  GRID=1.0 RSH5=0.049 ENTRY=pins python3 ir_drop.py ../../layout/gds/gnss_afe_analog.gds ../../layout/block_currents_v2max.json > ../../layout/review/em_v2/ir_drop_v2cmax.log 2>&1
  cp -p ../../layout/ir_drop.json ../../layout/review/em_v2/ir_drop_v2cmax.json
  cp -p ../../layout/review/em_v2/ir_drop_v2c.json ../../layout/ir_drop.json
  echo ok > ../../layout/v2c_done
else
  echo failed > ../../layout/v2c_done
fi

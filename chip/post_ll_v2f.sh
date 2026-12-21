#!/bin/bash
# after LibreLane (the v2e macro (mixer tail bias from a replica, realistic junction areas in the schematics) -> chip/final_v2): gate-level SPI test, macro-in-chip XOR, GDS-based LVS of the macro, precheck
export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
cd $HOME/GPS_v2/chip/cocotb && nix-shell ../shell.nix --run "GL=1 FINAL=final_v2 SLOT=0p5x0p5 python3 gnss_spi_tb.py" > $HOME/GPS_v2/doc/v2/gl_spi_v2f.log 2>&1
cd $HOME/GPS_v2/scripts/review && FINAL=final_v2 python3 final_gds.py > $HOME/GPS_v2/layout/review/final_v2/gds_v2f.log 2>&1
bash $HOME/GPS_v2/layout/review/final_v2/gdslvs/run.sh > $HOME/GPS_v2/layout/review/final_v2/gdslvs/run_v2f.log 2>&1
cd $HOME/GPS_v2/layout/review/final_v2/gdslvs && sed 's/\bVDD\b/VDDA/g' ref.spice > ref_vdda_auto.spice
netgen -batch lvs "gds.lvs.spice gnss_afe_analog" "ref_vdda_auto.spice gnss_afe_analog" $PDK_ROOT/$PDK/libs.tech/netgen/gf180mcuD_setup.tcl lvs_vdda.rpt > netgen_vdda.log 2>&1
echo "gl/xor/lvs done" > $HOME/GPS_v2/chip/post_ll_v2f.step1
mkdir -p $HOME/GPS_v2/chip/precheck_v2f && cd $HOME/GPS_v2/chip/precheck_v2f && nix-shell $HOME/tools/gf180mcu-precheck/shell.nix --run "PDK_ROOT=$HOME/pdk PDK=gf180mcuD python3 $HOME/tools/gf180mcu-precheck/precheck.py --input ../final_v2/gds/chip_top.gds --slot 0p5x0p5" > precheck.log 2>&1
echo "exit $?" > $HOME/GPS_v2/chip/post_ll_v2f.done

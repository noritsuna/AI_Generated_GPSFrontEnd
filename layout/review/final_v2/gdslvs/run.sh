#!/bin/bash
# GDS-based LVS of the analog macro cut out of the final chip GDS (see scripts/review/final_gds.py)
cd /home/noritsuna/GPS_v2/layout/review/final_v2/gdslvs
export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
date
$HOME/opt/magic/bin/magic -dnull -noconsole > magic.log 2>&1 <<'T'
gds read macro_from_chip.gds
load gnss_afe_analog
select top cell
extract all
ext2spice lvs
ext2spice -o gds.lvs.spice
quit -noprompt
T
date
cd /home/noritsuna/GPS_v2/scripts/layout && python3 - <<'P'
import lvs, re
d = "/home/noritsuna/GPS_v2/layout/review/final_v2/gdslvs"
ref = lvs.ref_netlist("gnss_afe_analog", d + "/ref.spice")
print(open(ref).read().count("\n"), "reference lines")
P
cd /home/noritsuna/GPS_v2/layout/review/final_v2/gdslvs
netgen -batch lvs "gds.lvs.spice gnss_afe_analog" "ref.spice gnss_afe_analog" $PDK_ROOT/$PDK/libs.tech/netgen/gf180mcuD_setup.tcl lvs.rpt > netgen.log 2>&1
date
grep -n "Final result\|Property errors\|match uniquely\|Number of devices\|Number of nets" lvs.rpt | tail -8
# v2: the macro GDS names the analog supply VDDA (export_macro.py), the schematic VDD: ref_vdda.spice = ref.spice with the top-level net renamed,
# then the netgen line above with ref_vdda.spice (done by hand on 2026-11-20; with ref.spice the netlists match and only this pin name differs)

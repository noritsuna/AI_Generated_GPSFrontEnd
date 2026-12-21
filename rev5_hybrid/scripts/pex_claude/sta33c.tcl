# STA of the final 0p5x1 chip with the 3.3 V libraries (usage: sta -exit sta33.tcl; env CORNER SC IO SPEF SDC)
set P $::env(HOME)/pdk/gf180mcuD/libs.ref
set C /home/noritsuna/GPS/rev5_hybrid/chip
read_liberty $P/gf180mcu_fd_sc_mcu7t5v0/lib/gf180mcu_fd_sc_mcu7t5v0__$::env(SC).lib
read_liberty $P/gf180mcu_fd_io/lib/gf180mcu_fd_io__$::env(IO).lib
foreach ip {qrcode_id shuttle_id project_id marker logo} {
    set f $C/ip/gf180mcu_ws_ip__$ip/lib/gf180mcu_ws_ip__$ip.lib
    if {[file exists $f]} { read_liberty $f }
}
read_verilog $C/final_r5_0p5x1/nl/chip_top.nl.v
link_design chip_top
read_spef $C/final_r5_0p5x1/spef/$::env(SPEF)/chip_top.$::env(SPEF).spef
read_sdc $::env(SDC)
puts "=== CORNER $::env(CORNER)"
puts "worst setup slack [sta::format_time [sta::worst_slack_cmd max] 4]  tns [sta::format_time [sta::total_negative_slack_cmd max] 4]"
puts "worst hold slack  [sta::format_time [sta::worst_slack_cmd min] 4]  tns [sta::format_time [sta::total_negative_slack_cmd min] 4]"
report_checks -path_delay max -to [get_ports {bidir_PAD[5]}] -format full -digits 2
report_checks -path_delay max -through [get_pins {inputs[1].pad/Y}] -group_path_count 1 -format end -unconstrained
report_checks -path_delay max -to [get_ports {bidir_PAD[0] bidir_PAD[4]}] -format end -digits 2
report_checks -path_delay min -group_path_count 2 -format end -digits 2
puts "--- slew / cap"
report_check_types -max_slew -max_capacitance -violators

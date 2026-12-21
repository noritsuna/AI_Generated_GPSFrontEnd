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
report_check_types -max_slew -max_capacitance -violators > viol_$::env(CORNER).rpt
report_checks -path_delay max -group_path_count 3 -format full_clock_expanded -fields {slew cap} > setup_$::env(CORNER).rpt
report_checks -path_delay min -group_path_count 3 -format full_clock_expanded > hold_$::env(CORNER).rpt
foreach clk [all_clocks] {
    set n [get_name $clk]
    set ps [find_timing_paths -path_delay max -group_path_count 1 -path_group $n]
    set ph [find_timing_paths -path_delay min -group_path_count 1 -path_group $n]
    set ss "-"; set hs "-"
    foreach p $ps { set ss [sta::format_time [$p slack] 3] }
    foreach p $ph { set hs [sta::format_time [$p slack] 3] }
    puts "  clock $n: setup $ss  hold $hs"
}

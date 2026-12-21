#!/bin/sh
# RTL simulation of the digital core with a behavioural macro (chip/tb/tb_core_rtl.sv).  log: doc/v2/rtl_core.log
IV=/nix/store/nifnxfn7bcwpzxnyfbis5pdbd738pxjc-iverilog-13.0/bin
cd "$(dirname "$0")/../../chip" || exit 1
$IV/iverilog -g2012 -o tb/core.vvp tb/tb_core_rtl.sv src/chip_core.sv && $IV/vvp -n tb/core.vvp

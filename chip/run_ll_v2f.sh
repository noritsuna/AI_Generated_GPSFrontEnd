#!/bin/bash
# LibreLane for the v2 macro with the reworked supply mesh and the v2e macro (mixer tail bias from a replica); chip/final (v1 tape-out) is write-protected while it runs
cd $HOME/GPS_v2/chip
nix-shell --run "make librelane PDK_ROOT=$HOME/pdk" > librelane_v2f.log 2>&1
echo "exit $?" > librelane_v2f.done

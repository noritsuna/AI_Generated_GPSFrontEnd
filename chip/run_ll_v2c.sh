#!/bin/bash
# LibreLane for the v2 macro with the reworked supply mesh and the v2c top-level wiring (IF outputs off the bias lines); chip/final (v1 tape-out) is write-protected while it runs
cd $HOME/GPS_v2/chip
nix-shell --run "make librelane PDK_ROOT=$HOME/pdk" > librelane_v2c.log 2>&1
echo "exit $?" > librelane_v2c.done

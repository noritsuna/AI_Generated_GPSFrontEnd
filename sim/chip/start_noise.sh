#!/bin/sh
# v2: starts the four noise runs of chip_spice.py once the three core_spice.py runs have ended (the machine is full before)
cd "$(dirname "$0")/../core" || exit 1
until [ -f tt27_3v3_10M.end ] && [ -f ss125_3v0_10M.end ] && [ -f ff_m40_3v465_10M.end ]; do sleep 60; done
cd ../../scripts/layout && PDK_ROOT=$HOME/pdk PDK=gf180mcuD python3 chip_spice.py run nz_ser ns_ser nz_ref cw_ref > ../../sim/chip/start_noise.log 2>&1

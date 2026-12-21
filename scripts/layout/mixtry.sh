#!/bin/sh
# rebuild the mixer, extract, measure the DC with an ideal LO (mix_leak.py) and print the LO coupling balance.  usage: mixtry.sh <tag>
cd "$(dirname "$0")"; S=../../sim/mix_leak/try; mkdir -p $S
python3 build_all.py mixer_iq 2>&1 | tail -1 | cut -c1-160
python3 -c "import lvs, pexsim; lvs.pex('mixer_iq', pexsim.MAG)" > /dev/null 2>&1
cp ../../layout/mag/mixer_iq.pex.spice $S/mixer_iq.$1.spice
HALF=IQ python3 mix_leak.py $1=$S/mixer_iq.$1.spice 2>&1 | sed 's/switching: //; s/common.*out DC/DC/' | cut -c1-90

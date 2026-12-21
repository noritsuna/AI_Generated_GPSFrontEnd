addpath /home/noritsuna/GPS/rev5_hybrid_gmfix/layout/mag
load adc2b_r5
select top cell
flatten adc2b_r5_flat_new
load adc2b_r5_flat_new
select top cell
extract do capacitance
extract do coupling
extract halo 2um
extract do resistance
extract all
ext2sim labels on
ext2sim
extresist tolerance 10
extresist ignore VDD
extresist ignore VSS
extresist all
ext2spice lvs
ext2spice format ngspice
ext2spice cthresh 0.01
ext2spice rthresh 0.01
ext2spice extresist on
ext2spice subcircuit top on
ext2spice hierarchy off
ext2spice -o /home/noritsuna/GPS/audit_20261211/adc_pex/adc2b_r5_fresh.pex.spice
quit -noprompt

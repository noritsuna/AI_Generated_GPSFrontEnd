v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {tb_ifiq: v2 IF chain, complex response and noise} 100 80 0 0 0.6 0.6 {}
C {devices/vsource.sym} 200 300 0 0 {name=VDD value="3.3" savecurrent=false}
N 200 270 200 250 {lab=vdd}
C {devices/lab_pin.sym} 200 250 0 0 {name=l1 sig_type=std_logic lab=vdd}
N 200 330 200 350 {lab=0}
C {devices/lab_pin.sym} 200 350 0 0 {name=l2 sig_type=std_logic lab=0}
C {bias_gen.sym} 460 300 0 0 {name=XB }
N 560 270 580 270 {lab=nb}
C {devices/lab_pin.sym} 580 270 0 1 {name=l3 sig_type=std_logic lab=nb}
N 560 290 580 290 {lab=pb}
C {devices/lab_pin.sym} 580 290 0 1 {name=l4 sig_type=std_logic lab=pb}
N 560 310 580 310 {lab=vdd}
C {devices/lab_pin.sym} 580 310 0 1 {name=l5 sig_type=std_logic lab=vdd}
N 560 330 580 330 {lab=0}
C {devices/lab_pin.sym} 580 330 0 1 {name=l6 sig_type=std_logic lab=0}
C {devices/vsource.sym} 720 300 0 0 {name=VIP value="dc 2.1 ac 0.5" savecurrent=false}
N 720 270 720 250 {lab=iip}
C {devices/lab_pin.sym} 720 250 0 0 {name=l7 sig_type=std_logic lab=iip}
N 720 330 720 350 {lab=0}
C {devices/lab_pin.sym} 720 350 0 0 {name=l8 sig_type=std_logic lab=0}
C {devices/vsource.sym} 980 300 0 0 {name=VIN value="dc 2.1 ac 0.5 180" savecurrent=false}
N 980 270 980 250 {lab=iin}
C {devices/lab_pin.sym} 980 250 0 0 {name=l9 sig_type=std_logic lab=iin}
N 980 330 980 350 {lab=0}
C {devices/lab_pin.sym} 980 350 0 0 {name=l10 sig_type=std_logic lab=0}
C {devices/vsource.sym} 1240 300 0 0 {name=VQP value="dc 2.1 ac 0" savecurrent=false}
N 1240 270 1240 250 {lab=iqp}
C {devices/lab_pin.sym} 1240 250 0 0 {name=l11 sig_type=std_logic lab=iqp}
N 1240 330 1240 350 {lab=0}
C {devices/lab_pin.sym} 1240 350 0 0 {name=l12 sig_type=std_logic lab=0}
C {devices/vsource.sym} 1500 300 0 0 {name=VQN value="dc 2.1 ac 0" savecurrent=false}
N 1500 270 1500 250 {lab=iqn}
C {devices/lab_pin.sym} 1500 250 0 0 {name=l13 sig_type=std_logic lab=iqn}
N 1500 330 1500 350 {lab=0}
C {devices/lab_pin.sym} 1500 350 0 0 {name=l14 sig_type=std_logic lab=0}
C {devices/vsource.sym} 200 500 0 0 {name=VG1A value="0" savecurrent=false}
N 200 470 200 450 {lab=g1a}
C {devices/lab_pin.sym} 200 450 0 0 {name=l15 sig_type=std_logic lab=g1a}
N 200 530 200 550 {lab=0}
C {devices/lab_pin.sym} 200 550 0 0 {name=l16 sig_type=std_logic lab=0}
C {devices/vsource.sym} 460 500 0 0 {name=VG1B value="0" savecurrent=false}
N 460 470 460 450 {lab=g1b}
C {devices/lab_pin.sym} 460 450 0 0 {name=l17 sig_type=std_logic lab=g1b}
N 460 530 460 550 {lab=0}
C {devices/lab_pin.sym} 460 550 0 0 {name=l18 sig_type=std_logic lab=0}
C {devices/vsource.sym} 720 500 0 0 {name=VG2A value="0" savecurrent=false}
N 720 470 720 450 {lab=g2a}
C {devices/lab_pin.sym} 720 450 0 0 {name=l19 sig_type=std_logic lab=g2a}
N 720 530 720 550 {lab=0}
C {devices/lab_pin.sym} 720 550 0 0 {name=l20 sig_type=std_logic lab=0}
C {devices/vsource.sym} 980 500 0 0 {name=VG2B value="0" savecurrent=false}
N 980 470 980 450 {lab=g2b}
C {devices/lab_pin.sym} 980 450 0 0 {name=l21 sig_type=std_logic lab=g2b}
N 980 530 980 550 {lab=0}
C {devices/lab_pin.sym} 980 550 0 0 {name=l22 sig_type=std_logic lab=0}
C {devices/vsource.sym} 1240 500 0 0 {name=VG3A value="0" savecurrent=false}
N 1240 470 1240 450 {lab=g3a}
C {devices/lab_pin.sym} 1240 450 0 0 {name=l23 sig_type=std_logic lab=g3a}
N 1240 530 1240 550 {lab=0}
C {devices/lab_pin.sym} 1240 550 0 0 {name=l24 sig_type=std_logic lab=0}
C {devices/vsource.sym} 1500 500 0 0 {name=VG3B value="0" savecurrent=false}
N 1500 470 1500 450 {lab=g3b}
C {devices/lab_pin.sym} 1500 450 0 0 {name=l25 sig_type=std_logic lab=g3b}
N 1500 530 1500 550 {lab=0}
C {devices/lab_pin.sym} 1500 550 0 0 {name=l26 sig_type=std_logic lab=0}
C {devices/vsource.sym} 200 700 0 0 {name=VT0 value="0" savecurrent=false}
N 200 670 200 650 {lab=t0}
C {devices/lab_pin.sym} 200 650 0 0 {name=l27 sig_type=std_logic lab=t0}
N 200 730 200 750 {lab=0}
C {devices/lab_pin.sym} 200 750 0 0 {name=l28 sig_type=std_logic lab=0}
C {devices/vsource.sym} 460 700 0 0 {name=VT1 value="3.3" savecurrent=false}
N 460 670 460 650 {lab=t1}
C {devices/lab_pin.sym} 460 650 0 0 {name=l29 sig_type=std_logic lab=t1}
N 460 730 460 750 {lab=0}
C {devices/lab_pin.sym} 460 750 0 0 {name=l30 sig_type=std_logic lab=0}
C {devices/vsource.sym} 720 700 0 0 {name=VT2 value="3.3" savecurrent=false}
N 720 670 720 650 {lab=t2}
C {devices/lab_pin.sym} 720 650 0 0 {name=l31 sig_type=std_logic lab=t2}
N 720 730 720 750 {lab=0}
C {devices/lab_pin.sym} 720 750 0 0 {name=l32 sig_type=std_logic lab=0}
C {devices/vsource.sym} 980 700 0 0 {name=VT3 value="0" savecurrent=false}
N 980 670 980 650 {lab=t3}
C {devices/lab_pin.sym} 980 650 0 0 {name=l33 sig_type=std_logic lab=t3}
N 980 730 980 750 {lab=0}
C {devices/lab_pin.sym} 980 750 0 0 {name=l34 sig_type=std_logic lab=0}
C {if_iq.sym} 1240 760 0 0 {name=XIF }
N 1140 610 1120 610 {lab=iip}
C {devices/lab_pin.sym} 1120 610 0 0 {name=l35 sig_type=std_logic lab=iip}
N 1140 630 1120 630 {lab=iin}
C {devices/lab_pin.sym} 1120 630 0 0 {name=l36 sig_type=std_logic lab=iin}
N 1140 650 1120 650 {lab=iqp}
C {devices/lab_pin.sym} 1120 650 0 0 {name=l37 sig_type=std_logic lab=iqp}
N 1140 670 1120 670 {lab=iqn}
C {devices/lab_pin.sym} 1120 670 0 0 {name=l38 sig_type=std_logic lab=iqn}
N 1140 690 1120 690 {lab=g1a}
C {devices/lab_pin.sym} 1120 690 0 0 {name=l39 sig_type=std_logic lab=g1a}
N 1140 710 1120 710 {lab=g1b}
C {devices/lab_pin.sym} 1120 710 0 0 {name=l40 sig_type=std_logic lab=g1b}
N 1140 730 1120 730 {lab=g2a}
C {devices/lab_pin.sym} 1120 730 0 0 {name=l41 sig_type=std_logic lab=g2a}
N 1140 750 1120 750 {lab=g2b}
C {devices/lab_pin.sym} 1120 750 0 0 {name=l42 sig_type=std_logic lab=g2b}
N 1140 770 1120 770 {lab=g3a}
C {devices/lab_pin.sym} 1120 770 0 0 {name=l43 sig_type=std_logic lab=g3a}
N 1140 790 1120 790 {lab=g3b}
C {devices/lab_pin.sym} 1120 790 0 0 {name=l44 sig_type=std_logic lab=g3b}
N 1140 810 1120 810 {lab=pb}
C {devices/lab_pin.sym} 1120 810 0 0 {name=l45 sig_type=std_logic lab=pb}
N 1140 830 1120 830 {lab=nb}
C {devices/lab_pin.sym} 1120 830 0 0 {name=l46 sig_type=std_logic lab=nb}
N 1140 850 1120 850 {lab=t0}
C {devices/lab_pin.sym} 1120 850 0 0 {name=l47 sig_type=std_logic lab=t0}
N 1140 870 1120 870 {lab=t1}
C {devices/lab_pin.sym} 1120 870 0 0 {name=l48 sig_type=std_logic lab=t1}
N 1140 890 1120 890 {lab=t2}
C {devices/lab_pin.sym} 1120 890 0 0 {name=l49 sig_type=std_logic lab=t2}
N 1140 910 1120 910 {lab=t3}
C {devices/lab_pin.sym} 1120 910 0 0 {name=l50 sig_type=std_logic lab=t3}
N 1340 610 1360 610 {lab=oip}
C {devices/lab_pin.sym} 1360 610 0 1 {name=l51 sig_type=std_logic lab=oip}
N 1340 630 1360 630 {lab=oin}
C {devices/lab_pin.sym} 1360 630 0 1 {name=l52 sig_type=std_logic lab=oin}
N 1340 650 1360 650 {lab=oqp}
C {devices/lab_pin.sym} 1360 650 0 1 {name=l53 sig_type=std_logic lab=oqp}
N 1340 670 1360 670 {lab=oqn}
C {devices/lab_pin.sym} 1360 670 0 1 {name=l54 sig_type=std_logic lab=oqn}
N 1340 690 1360 690 {lab=vdd}
C {devices/lab_pin.sym} 1360 690 0 1 {name=l55 sig_type=std_logic lab=vdd}
N 1340 710 1360 710 {lab=0}
C {devices/lab_pin.sym} 1360 710 0 1 {name=l56 sig_type=std_logic lab=0}
C {devices/capa.sym} 1500 700 0 0 {name=CLOIP value=100f footprint=1206 device=capacitor m=1}
N 1500 670 1500 650 {lab=oip}
C {devices/lab_pin.sym} 1500 650 0 0 {name=l57 sig_type=std_logic lab=oip}
N 1500 730 1500 750 {lab=0}
C {devices/lab_pin.sym} 1500 750 0 0 {name=l58 sig_type=std_logic lab=0}
C {devices/capa.sym} 200 1020 0 0 {name=CLOIN value=100f footprint=1206 device=capacitor m=1}
N 200 990 200 970 {lab=oin}
C {devices/lab_pin.sym} 200 970 0 0 {name=l59 sig_type=std_logic lab=oin}
N 200 1050 200 1070 {lab=0}
C {devices/lab_pin.sym} 200 1070 0 0 {name=l60 sig_type=std_logic lab=0}
C {devices/capa.sym} 460 1020 0 0 {name=CLOQP value=100f footprint=1206 device=capacitor m=1}
N 460 990 460 970 {lab=oqp}
C {devices/lab_pin.sym} 460 970 0 0 {name=l61 sig_type=std_logic lab=oqp}
N 460 1050 460 1070 {lab=0}
C {devices/lab_pin.sym} 460 1070 0 0 {name=l62 sig_type=std_logic lab=0}
C {devices/capa.sym} 720 1020 0 0 {name=CLOQN value=100f footprint=1206 device=capacitor m=1}
N 720 990 720 970 {lab=oqn}
C {devices/lab_pin.sym} 720 970 0 0 {name=l63 sig_type=std_logic lab=oqn}
N 720 1050 720 1070 {lab=0}
C {devices/lab_pin.sym} 720 1070 0 0 {name=l64 sig_type=std_logic lab=0}
C {devices/code_shown.sym} 1860 300 0 0 {name=MODELS format="tcleval( @value )" only_toplevel=true value=".include $::180MCU_MODELS/design.ngspice
.lib $::180MCU_MODELS/sm141064.ngspice typical
.lib $::180MCU_MODELS/sm141064.ngspice res_typical
.lib $::180MCU_MODELS/sm141064.ngspice mimcap_typical"}
C {devices/code_shown.sym} 1860 700 0 0 {name=SIM only_toplevel=true value=".control
set num_threads=1
op
echo RES op nbif=$&v(xif.nbif) a1=$&v(xif.a1ip) f=$&v(xif.fip) out=$&v(oip) idd=$&i(VDD) nbv=$&v(xif.nbv) pcm=$&v(xif.pcm) a3=$&v(xif.a3ip) ro=$&v(xif.xbv.ro) vref=$&v(xif.xbv.vref)
ac lin 600 0.05e6 30e6
wrdata ifiq_ac.data v(oip)-v(oin) v(oqp)-v(oqn) v(xif.fip)-v(xif.fin) v(xif.fqp)-v(xif.fqn)
noise v(oip,oin) VIP lin 300 0.1e6 30e6
setplot noise1
wrdata ifiq_noise.data onoise_spectrum
.endc"}
C {devices/title.sym} 160 1510 0 0 {name=l_title author="GNSS AFE / GF180MCU"}

v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {complex pole C: RIN 12.25, RF 24.67, RC 28.55 um (W 1 um)} 100 80 0 0 0.6 0.6 {}
T {I integrator} 100 190 0 0 0.4 0.4 {layer=8}
T {Q integrator} 100 590 0 0 0.4 0.4 {layer=8}
C {devices/ipin.sym} -100 300 0 0 {name=p0 lab=XIP}
C {devices/ipin.sym} -100 330 0 0 {name=p1 lab=XIN}
C {devices/ipin.sym} -100 360 0 0 {name=p2 lab=XQP}
C {devices/ipin.sym} -100 390 0 0 {name=p3 lab=XQN}
C {devices/ipin.sym} -100 420 0 0 {name=p4 lab=VCR}
C {devices/ipin.sym} -100 450 0 0 {name=p5 lab=PB}
C {devices/ipin.sym} -100 480 0 0 {name=p6 lab=NB}
C {devices/ipin.sym} -100 510 0 0 {name=p7 lab=T0}
C {devices/ipin.sym} -100 540 0 0 {name=p8 lab=T1}
C {devices/ipin.sym} -100 570 0 0 {name=p9 lab=T2}
C {devices/ipin.sym} -100 600 0 0 {name=p10 lab=T3}
C {devices/opin.sym} -100 630 0 0 {name=p11 lab=YIP}
C {devices/opin.sym} -100 660 0 0 {name=p12 lab=YIN}
C {devices/opin.sym} -100 690 0 0 {name=p13 lab=YQP}
C {devices/opin.sym} -100 720 0 0 {name=p14 lab=YQN}
C {devices/iopin.sym} -100 750 0 0 {name=p15 lab=VDD}
C {devices/iopin.sym} -100 780 0 0 {name=p16 lab=VSS}
C {opamp_fd.sym} 200 300 0 0 {name=XAI }
N 100 260 80 260 {lab=gIp}
C {devices/lab_pin.sym} 80 260 0 0 {name=l1 sig_type=std_logic lab=gIp}
N 100 280 80 280 {lab=gIn}
C {devices/lab_pin.sym} 80 280 0 0 {name=l2 sig_type=std_logic lab=gIn}
N 100 300 80 300 {lab=VCR}
C {devices/lab_pin.sym} 80 300 0 0 {name=l3 sig_type=std_logic lab=VCR}
N 100 320 80 320 {lab=PB}
C {devices/lab_pin.sym} 80 320 0 0 {name=l4 sig_type=std_logic lab=PB}
N 100 340 80 340 {lab=NB}
C {devices/lab_pin.sym} 80 340 0 0 {name=l5 sig_type=std_logic lab=NB}
N 300 260 320 260 {lab=YIP}
C {devices/lab_pin.sym} 320 260 0 1 {name=l6 sig_type=std_logic lab=YIP}
N 300 280 320 280 {lab=YIN}
C {devices/lab_pin.sym} 320 280 0 1 {name=l7 sig_type=std_logic lab=YIN}
N 300 300 320 300 {lab=VDD}
C {devices/lab_pin.sym} 320 300 0 1 {name=l8 sig_type=std_logic lab=VDD}
N 300 320 320 320 {lab=VSS}
C {devices/lab_pin.sym} 320 320 0 1 {name=l9 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 300 0 0 {name=RIIP W=1u L=12.25u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 330 460 350 {lab=gIn}
C {devices/lab_pin.sym} 460 350 0 0 {name=l10 sig_type=std_logic lab=gIn}
N 460 270 460 250 {lab=XIP}
C {devices/lab_pin.sym} 460 250 0 0 {name=l11 sig_type=std_logic lab=XIP}
N 440 300 420 300 {lab=VSS}
C {devices/lab_pin.sym} 420 300 0 0 {name=l12 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 720 300 0 0 {name=RFIP W=1u L=24.67u model=ppolyf_u_1k spiceprefix=X m=1}
N 720 330 720 350 {lab=gIn}
C {devices/lab_pin.sym} 720 350 0 0 {name=l13 sig_type=std_logic lab=gIn}
N 720 270 720 250 {lab=YIP}
C {devices/lab_pin.sym} 720 250 0 0 {name=l14 sig_type=std_logic lab=YIP}
N 700 300 680 300 {lab=VSS}
C {devices/lab_pin.sym} 680 300 0 0 {name=l15 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 980 300 0 0 {name=RCIP W=1u L=28.55u model=ppolyf_u_1k spiceprefix=X m=1}
N 980 330 980 350 {lab=gIn}
C {devices/lab_pin.sym} 980 350 0 0 {name=l16 sig_type=std_logic lab=gIn}
N 980 270 980 250 {lab=YQP}
C {devices/lab_pin.sym} 980 250 0 0 {name=l17 sig_type=std_logic lab=YQP}
N 960 300 940 300 {lab=VSS}
C {devices/lab_pin.sym} 940 300 0 0 {name=l18 sig_type=std_logic lab=VSS}
C {cbank.sym} 1240 300 0 0 {name=XCIP }
N 1340 270 1360 270 {lab=gIn}
C {devices/lab_pin.sym} 1360 270 0 1 {name=l19 sig_type=std_logic lab=gIn}
N 1340 290 1360 290 {lab=YIP}
C {devices/lab_pin.sym} 1360 290 0 1 {name=l20 sig_type=std_logic lab=YIP}
N 1140 270 1120 270 {lab=T0}
C {devices/lab_pin.sym} 1120 270 0 0 {name=l21 sig_type=std_logic lab=T0}
N 1140 290 1120 290 {lab=T1}
C {devices/lab_pin.sym} 1120 290 0 0 {name=l22 sig_type=std_logic lab=T1}
N 1140 310 1120 310 {lab=T2}
C {devices/lab_pin.sym} 1120 310 0 0 {name=l23 sig_type=std_logic lab=T2}
N 1140 330 1120 330 {lab=T3}
C {devices/lab_pin.sym} 1120 330 0 0 {name=l24 sig_type=std_logic lab=T3}
N 1340 310 1360 310 {lab=VSS}
C {devices/lab_pin.sym} 1360 310 0 1 {name=l25 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 1500 300 0 0 {name=RIIN W=1u L=12.25u model=ppolyf_u_1k spiceprefix=X m=1}
N 1500 330 1500 350 {lab=gIp}
C {devices/lab_pin.sym} 1500 350 0 0 {name=l26 sig_type=std_logic lab=gIp}
N 1500 270 1500 250 {lab=XIN}
C {devices/lab_pin.sym} 1500 250 0 0 {name=l27 sig_type=std_logic lab=XIN}
N 1480 300 1460 300 {lab=VSS}
C {devices/lab_pin.sym} 1460 300 0 0 {name=l28 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 500 0 0 {name=RFIN W=1u L=24.67u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 530 200 550 {lab=gIp}
C {devices/lab_pin.sym} 200 550 0 0 {name=l29 sig_type=std_logic lab=gIp}
N 200 470 200 450 {lab=YIN}
C {devices/lab_pin.sym} 200 450 0 0 {name=l30 sig_type=std_logic lab=YIN}
N 180 500 160 500 {lab=VSS}
C {devices/lab_pin.sym} 160 500 0 0 {name=l31 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 500 0 0 {name=RCIN W=1u L=28.55u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 530 460 550 {lab=gIp}
C {devices/lab_pin.sym} 460 550 0 0 {name=l32 sig_type=std_logic lab=gIp}
N 460 470 460 450 {lab=YQN}
C {devices/lab_pin.sym} 460 450 0 0 {name=l33 sig_type=std_logic lab=YQN}
N 440 500 420 500 {lab=VSS}
C {devices/lab_pin.sym} 420 500 0 0 {name=l34 sig_type=std_logic lab=VSS}
C {cbank.sym} 720 500 0 0 {name=XCIN }
N 820 470 840 470 {lab=gIp}
C {devices/lab_pin.sym} 840 470 0 1 {name=l35 sig_type=std_logic lab=gIp}
N 820 490 840 490 {lab=YIN}
C {devices/lab_pin.sym} 840 490 0 1 {name=l36 sig_type=std_logic lab=YIN}
N 620 470 600 470 {lab=T0}
C {devices/lab_pin.sym} 600 470 0 0 {name=l37 sig_type=std_logic lab=T0}
N 620 490 600 490 {lab=T1}
C {devices/lab_pin.sym} 600 490 0 0 {name=l38 sig_type=std_logic lab=T1}
N 620 510 600 510 {lab=T2}
C {devices/lab_pin.sym} 600 510 0 0 {name=l39 sig_type=std_logic lab=T2}
N 620 530 600 530 {lab=T3}
C {devices/lab_pin.sym} 600 530 0 0 {name=l40 sig_type=std_logic lab=T3}
N 820 510 840 510 {lab=VSS}
C {devices/lab_pin.sym} 840 510 0 1 {name=l41 sig_type=std_logic lab=VSS}
C {opamp_fd.sym} 200 700 0 0 {name=XAQ }
N 100 660 80 660 {lab=gQp}
C {devices/lab_pin.sym} 80 660 0 0 {name=l42 sig_type=std_logic lab=gQp}
N 100 680 80 680 {lab=gQn}
C {devices/lab_pin.sym} 80 680 0 0 {name=l43 sig_type=std_logic lab=gQn}
N 100 700 80 700 {lab=VCR}
C {devices/lab_pin.sym} 80 700 0 0 {name=l44 sig_type=std_logic lab=VCR}
N 100 720 80 720 {lab=PB}
C {devices/lab_pin.sym} 80 720 0 0 {name=l45 sig_type=std_logic lab=PB}
N 100 740 80 740 {lab=NB}
C {devices/lab_pin.sym} 80 740 0 0 {name=l46 sig_type=std_logic lab=NB}
N 300 660 320 660 {lab=YQP}
C {devices/lab_pin.sym} 320 660 0 1 {name=l47 sig_type=std_logic lab=YQP}
N 300 680 320 680 {lab=YQN}
C {devices/lab_pin.sym} 320 680 0 1 {name=l48 sig_type=std_logic lab=YQN}
N 300 700 320 700 {lab=VDD}
C {devices/lab_pin.sym} 320 700 0 1 {name=l49 sig_type=std_logic lab=VDD}
N 300 720 320 720 {lab=VSS}
C {devices/lab_pin.sym} 320 720 0 1 {name=l50 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 700 0 0 {name=RIQP W=1u L=12.25u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 730 460 750 {lab=gQn}
C {devices/lab_pin.sym} 460 750 0 0 {name=l51 sig_type=std_logic lab=gQn}
N 460 670 460 650 {lab=XQP}
C {devices/lab_pin.sym} 460 650 0 0 {name=l52 sig_type=std_logic lab=XQP}
N 440 700 420 700 {lab=VSS}
C {devices/lab_pin.sym} 420 700 0 0 {name=l53 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 720 700 0 0 {name=RFQP W=1u L=24.67u model=ppolyf_u_1k spiceprefix=X m=1}
N 720 730 720 750 {lab=gQn}
C {devices/lab_pin.sym} 720 750 0 0 {name=l54 sig_type=std_logic lab=gQn}
N 720 670 720 650 {lab=YQP}
C {devices/lab_pin.sym} 720 650 0 0 {name=l55 sig_type=std_logic lab=YQP}
N 700 700 680 700 {lab=VSS}
C {devices/lab_pin.sym} 680 700 0 0 {name=l56 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 980 700 0 0 {name=RCQP W=1u L=28.55u model=ppolyf_u_1k spiceprefix=X m=1}
N 980 730 980 750 {lab=gQn}
C {devices/lab_pin.sym} 980 750 0 0 {name=l57 sig_type=std_logic lab=gQn}
N 980 670 980 650 {lab=YIN}
C {devices/lab_pin.sym} 980 650 0 0 {name=l58 sig_type=std_logic lab=YIN}
N 960 700 940 700 {lab=VSS}
C {devices/lab_pin.sym} 940 700 0 0 {name=l59 sig_type=std_logic lab=VSS}
C {cbank.sym} 1240 700 0 0 {name=XCQP }
N 1340 670 1360 670 {lab=gQn}
C {devices/lab_pin.sym} 1360 670 0 1 {name=l60 sig_type=std_logic lab=gQn}
N 1340 690 1360 690 {lab=YQP}
C {devices/lab_pin.sym} 1360 690 0 1 {name=l61 sig_type=std_logic lab=YQP}
N 1140 670 1120 670 {lab=T0}
C {devices/lab_pin.sym} 1120 670 0 0 {name=l62 sig_type=std_logic lab=T0}
N 1140 690 1120 690 {lab=T1}
C {devices/lab_pin.sym} 1120 690 0 0 {name=l63 sig_type=std_logic lab=T1}
N 1140 710 1120 710 {lab=T2}
C {devices/lab_pin.sym} 1120 710 0 0 {name=l64 sig_type=std_logic lab=T2}
N 1140 730 1120 730 {lab=T3}
C {devices/lab_pin.sym} 1120 730 0 0 {name=l65 sig_type=std_logic lab=T3}
N 1340 710 1360 710 {lab=VSS}
C {devices/lab_pin.sym} 1360 710 0 1 {name=l66 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 1500 700 0 0 {name=RIQN W=1u L=12.25u model=ppolyf_u_1k spiceprefix=X m=1}
N 1500 730 1500 750 {lab=gQp}
C {devices/lab_pin.sym} 1500 750 0 0 {name=l67 sig_type=std_logic lab=gQp}
N 1500 670 1500 650 {lab=XQN}
C {devices/lab_pin.sym} 1500 650 0 0 {name=l68 sig_type=std_logic lab=XQN}
N 1480 700 1460 700 {lab=VSS}
C {devices/lab_pin.sym} 1460 700 0 0 {name=l69 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 900 0 0 {name=RFQN W=1u L=24.67u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 930 200 950 {lab=gQp}
C {devices/lab_pin.sym} 200 950 0 0 {name=l70 sig_type=std_logic lab=gQp}
N 200 870 200 850 {lab=YQN}
C {devices/lab_pin.sym} 200 850 0 0 {name=l71 sig_type=std_logic lab=YQN}
N 180 900 160 900 {lab=VSS}
C {devices/lab_pin.sym} 160 900 0 0 {name=l72 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 900 0 0 {name=RCQN W=1u L=28.55u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 930 460 950 {lab=gQp}
C {devices/lab_pin.sym} 460 950 0 0 {name=l73 sig_type=std_logic lab=gQp}
N 460 870 460 850 {lab=YIP}
C {devices/lab_pin.sym} 460 850 0 0 {name=l74 sig_type=std_logic lab=YIP}
N 440 900 420 900 {lab=VSS}
C {devices/lab_pin.sym} 420 900 0 0 {name=l75 sig_type=std_logic lab=VSS}
C {cbank.sym} 720 900 0 0 {name=XCQN }
N 820 870 840 870 {lab=gQp}
C {devices/lab_pin.sym} 840 870 0 1 {name=l76 sig_type=std_logic lab=gQp}
N 820 890 840 890 {lab=YQN}
C {devices/lab_pin.sym} 840 890 0 1 {name=l77 sig_type=std_logic lab=YQN}
N 620 870 600 870 {lab=T0}
C {devices/lab_pin.sym} 600 870 0 0 {name=l78 sig_type=std_logic lab=T0}
N 620 890 600 890 {lab=T1}
C {devices/lab_pin.sym} 600 890 0 0 {name=l79 sig_type=std_logic lab=T1}
N 620 910 600 910 {lab=T2}
C {devices/lab_pin.sym} 600 910 0 0 {name=l80 sig_type=std_logic lab=T2}
N 620 930 600 930 {lab=T3}
C {devices/lab_pin.sym} 600 930 0 0 {name=l81 sig_type=std_logic lab=T3}
N 820 910 840 910 {lab=VSS}
C {devices/lab_pin.sym} 840 910 0 1 {name=l82 sig_type=std_logic lab=VSS}
C {devices/title.sym} 160 1400 0 0 {name=l_title author="GNSS AFE / GF180MCU"}

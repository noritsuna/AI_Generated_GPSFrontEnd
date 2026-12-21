v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {complex band-pass filter: 3 poles (Butterworth), 4.092 +- 3 MHz, gain 6 dB, order ACB} 100 80 0 0 0.6 0.6 {}
T {reference of the common-mode loops: (2 x 0.36 + 1) / 3 VDD (see opamp_fd), output level 0.36 VDD = the VGA output level} 100 190 0 0 0.4 0.4 {layer=8}
C {devices/ipin.sym} -100 300 0 0 {name=p0 lab=XIP}
C {devices/ipin.sym} -100 330 0 0 {name=p1 lab=XIN}
C {devices/ipin.sym} -100 360 0 0 {name=p2 lab=XQP}
C {devices/ipin.sym} -100 390 0 0 {name=p3 lab=XQN}
C {devices/ipin.sym} -100 420 0 0 {name=p4 lab=PB}
C {devices/ipin.sym} -100 450 0 0 {name=p5 lab=NB}
C {devices/ipin.sym} -100 480 0 0 {name=p6 lab=T0}
C {devices/ipin.sym} -100 510 0 0 {name=p7 lab=T1}
C {devices/ipin.sym} -100 540 0 0 {name=p8 lab=T2}
C {devices/ipin.sym} -100 570 0 0 {name=p9 lab=T3}
C {devices/opin.sym} -100 600 0 0 {name=p10 lab=YIP}
C {devices/opin.sym} -100 630 0 0 {name=p11 lab=YIN}
C {devices/opin.sym} -100 660 0 0 {name=p12 lab=YQP}
C {devices/opin.sym} -100 690 0 0 {name=p13 lab=YQN}
C {devices/iopin.sym} -100 720 0 0 {name=p14 lab=VDD}
C {devices/iopin.sym} -100 750 0 0 {name=p15 lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 300 0 0 {name=RCA W=1u L=42.7u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 330 200 350 {lab=vcr}
C {devices/lab_pin.sym} 200 350 0 0 {name=l1 sig_type=std_logic lab=vcr}
N 200 270 200 250 {lab=VDD}
C {devices/lab_pin.sym} 200 250 0 0 {name=l2 sig_type=std_logic lab=VDD}
N 180 300 160 300 {lab=VSS}
C {devices/lab_pin.sym} 160 300 0 0 {name=l3 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 620 300 0 0 {name=RCB W=1u L=57.3u model=ppolyf_u_1k spiceprefix=X m=1}
N 620 330 620 350 {lab=VSS}
C {devices/lab_pin.sym} 620 350 0 0 {name=l4 sig_type=std_logic lab=VSS}
N 620 270 620 250 {lab=vcr}
C {devices/lab_pin.sym} 620 250 0 0 {name=l5 sig_type=std_logic lab=vcr}
N 600 300 580 300 {lab=VSS}
C {devices/lab_pin.sym} 580 300 0 0 {name=l6 sig_type=std_logic lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 1040 300 0 0 {name=CCM W=30e-6 L=30e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 1040 270 1040 250 {lab=vcr}
C {devices/lab_pin.sym} 1040 250 0 0 {name=l7 sig_type=std_logic lab=vcr}
N 1040 330 1040 350 {lab=VSS}
C {devices/lab_pin.sym} 1040 350 0 0 {name=l8 sig_type=std_logic lab=VSS}
C {cbpf_a.sym} 200 510 0 0 {name=XS0 }
N 100 410 80 410 {lab=XIP}
C {devices/lab_pin.sym} 80 410 0 0 {name=l9 sig_type=std_logic lab=XIP}
N 100 430 80 430 {lab=XIN}
C {devices/lab_pin.sym} 80 430 0 0 {name=l10 sig_type=std_logic lab=XIN}
N 100 450 80 450 {lab=XQP}
C {devices/lab_pin.sym} 80 450 0 0 {name=l11 sig_type=std_logic lab=XQP}
N 100 470 80 470 {lab=XQN}
C {devices/lab_pin.sym} 80 470 0 0 {name=l12 sig_type=std_logic lab=XQN}
N 100 490 80 490 {lab=vcr}
C {devices/lab_pin.sym} 80 490 0 0 {name=l13 sig_type=std_logic lab=vcr}
N 100 510 80 510 {lab=PB}
C {devices/lab_pin.sym} 80 510 0 0 {name=l14 sig_type=std_logic lab=PB}
N 100 530 80 530 {lab=NB}
C {devices/lab_pin.sym} 80 530 0 0 {name=l15 sig_type=std_logic lab=NB}
N 100 550 80 550 {lab=T0}
C {devices/lab_pin.sym} 80 550 0 0 {name=l16 sig_type=std_logic lab=T0}
N 100 570 80 570 {lab=T1}
C {devices/lab_pin.sym} 80 570 0 0 {name=l17 sig_type=std_logic lab=T1}
N 100 590 80 590 {lab=T2}
C {devices/lab_pin.sym} 80 590 0 0 {name=l18 sig_type=std_logic lab=T2}
N 100 610 80 610 {lab=T3}
C {devices/lab_pin.sym} 80 610 0 0 {name=l19 sig_type=std_logic lab=T3}
N 300 410 320 410 {lab=s1ip}
C {devices/lab_pin.sym} 320 410 0 1 {name=l20 sig_type=std_logic lab=s1ip}
N 300 430 320 430 {lab=s1in}
C {devices/lab_pin.sym} 320 430 0 1 {name=l21 sig_type=std_logic lab=s1in}
N 300 450 320 450 {lab=s1qp}
C {devices/lab_pin.sym} 320 450 0 1 {name=l22 sig_type=std_logic lab=s1qp}
N 300 470 320 470 {lab=s1qn}
C {devices/lab_pin.sym} 320 470 0 1 {name=l23 sig_type=std_logic lab=s1qn}
N 300 490 320 490 {lab=VDD}
C {devices/lab_pin.sym} 320 490 0 1 {name=l24 sig_type=std_logic lab=VDD}
N 300 510 320 510 {lab=VSS}
C {devices/lab_pin.sym} 320 510 0 1 {name=l25 sig_type=std_logic lab=VSS}
C {cbpf_c.sym} 620 510 0 0 {name=XS1 }
N 520 410 500 410 {lab=s1ip}
C {devices/lab_pin.sym} 500 410 0 0 {name=l26 sig_type=std_logic lab=s1ip}
N 520 430 500 430 {lab=s1in}
C {devices/lab_pin.sym} 500 430 0 0 {name=l27 sig_type=std_logic lab=s1in}
N 520 450 500 450 {lab=s1qp}
C {devices/lab_pin.sym} 500 450 0 0 {name=l28 sig_type=std_logic lab=s1qp}
N 520 470 500 470 {lab=s1qn}
C {devices/lab_pin.sym} 500 470 0 0 {name=l29 sig_type=std_logic lab=s1qn}
N 520 490 500 490 {lab=vcr}
C {devices/lab_pin.sym} 500 490 0 0 {name=l30 sig_type=std_logic lab=vcr}
N 520 510 500 510 {lab=PB}
C {devices/lab_pin.sym} 500 510 0 0 {name=l31 sig_type=std_logic lab=PB}
N 520 530 500 530 {lab=NB}
C {devices/lab_pin.sym} 500 530 0 0 {name=l32 sig_type=std_logic lab=NB}
N 520 550 500 550 {lab=T0}
C {devices/lab_pin.sym} 500 550 0 0 {name=l33 sig_type=std_logic lab=T0}
N 520 570 500 570 {lab=T1}
C {devices/lab_pin.sym} 500 570 0 0 {name=l34 sig_type=std_logic lab=T1}
N 520 590 500 590 {lab=T2}
C {devices/lab_pin.sym} 500 590 0 0 {name=l35 sig_type=std_logic lab=T2}
N 520 610 500 610 {lab=T3}
C {devices/lab_pin.sym} 500 610 0 0 {name=l36 sig_type=std_logic lab=T3}
N 720 410 740 410 {lab=s2ip}
C {devices/lab_pin.sym} 740 410 0 1 {name=l37 sig_type=std_logic lab=s2ip}
N 720 430 740 430 {lab=s2in}
C {devices/lab_pin.sym} 740 430 0 1 {name=l38 sig_type=std_logic lab=s2in}
N 720 450 740 450 {lab=s2qp}
C {devices/lab_pin.sym} 740 450 0 1 {name=l39 sig_type=std_logic lab=s2qp}
N 720 470 740 470 {lab=s2qn}
C {devices/lab_pin.sym} 740 470 0 1 {name=l40 sig_type=std_logic lab=s2qn}
N 720 490 740 490 {lab=VDD}
C {devices/lab_pin.sym} 740 490 0 1 {name=l41 sig_type=std_logic lab=VDD}
N 720 510 740 510 {lab=VSS}
C {devices/lab_pin.sym} 740 510 0 1 {name=l42 sig_type=std_logic lab=VSS}
C {cbpf_b.sym} 1040 510 0 0 {name=XS2 }
N 940 410 920 410 {lab=s2ip}
C {devices/lab_pin.sym} 920 410 0 0 {name=l43 sig_type=std_logic lab=s2ip}
N 940 430 920 430 {lab=s2in}
C {devices/lab_pin.sym} 920 430 0 0 {name=l44 sig_type=std_logic lab=s2in}
N 940 450 920 450 {lab=s2qp}
C {devices/lab_pin.sym} 920 450 0 0 {name=l45 sig_type=std_logic lab=s2qp}
N 940 470 920 470 {lab=s2qn}
C {devices/lab_pin.sym} 920 470 0 0 {name=l46 sig_type=std_logic lab=s2qn}
N 940 490 920 490 {lab=vcr}
C {devices/lab_pin.sym} 920 490 0 0 {name=l47 sig_type=std_logic lab=vcr}
N 940 510 920 510 {lab=PB}
C {devices/lab_pin.sym} 920 510 0 0 {name=l48 sig_type=std_logic lab=PB}
N 940 530 920 530 {lab=NB}
C {devices/lab_pin.sym} 920 530 0 0 {name=l49 sig_type=std_logic lab=NB}
N 940 550 920 550 {lab=T0}
C {devices/lab_pin.sym} 920 550 0 0 {name=l50 sig_type=std_logic lab=T0}
N 940 570 920 570 {lab=T1}
C {devices/lab_pin.sym} 920 570 0 0 {name=l51 sig_type=std_logic lab=T1}
N 940 590 920 590 {lab=T2}
C {devices/lab_pin.sym} 920 590 0 0 {name=l52 sig_type=std_logic lab=T2}
N 940 610 920 610 {lab=T3}
C {devices/lab_pin.sym} 920 610 0 0 {name=l53 sig_type=std_logic lab=T3}
N 1140 410 1160 410 {lab=YIP}
C {devices/lab_pin.sym} 1160 410 0 1 {name=l54 sig_type=std_logic lab=YIP}
N 1140 430 1160 430 {lab=YIN}
C {devices/lab_pin.sym} 1160 430 0 1 {name=l55 sig_type=std_logic lab=YIN}
N 1140 450 1160 450 {lab=YQP}
C {devices/lab_pin.sym} 1160 450 0 1 {name=l56 sig_type=std_logic lab=YQP}
N 1140 470 1160 470 {lab=YQN}
C {devices/lab_pin.sym} 1160 470 0 1 {name=l57 sig_type=std_logic lab=YQN}
N 1140 490 1160 490 {lab=VDD}
C {devices/lab_pin.sym} 1160 490 0 1 {name=l58 sig_type=std_logic lab=VDD}
N 1140 510 1160 510 {lab=VSS}
C {devices/lab_pin.sym} 1160 510 0 1 {name=l59 sig_type=std_logic lab=VSS}
C {devices/title.sym} 160 1140 0 0 {name=l_title author="GNSS AFE / GF180MCU"}

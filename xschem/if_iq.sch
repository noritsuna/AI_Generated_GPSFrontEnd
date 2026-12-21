v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {IF chain v2 (I and Q): VGA1 - complex band-pass 4.092 +- 3 MHz (calibrated) - VGA2 - VGA3 - VGA4..5 (fixed)} 100 80 0 0 0.6 0.6 {}
T {I channel} 100 600 0 0 0.4 0.4 {layer=8}
T {Q channel} 100 800 0 0 0.4 0.4 {layer=8}
C {devices/ipin.sym} -100 300 0 0 {name=p0 lab=INIP}
C {devices/ipin.sym} -100 330 0 0 {name=p1 lab=ININ}
C {devices/ipin.sym} -100 360 0 0 {name=p2 lab=INQP}
C {devices/ipin.sym} -100 390 0 0 {name=p3 lab=INQN}
C {devices/ipin.sym} -100 420 0 0 {name=p4 lab=G1A}
C {devices/ipin.sym} -100 450 0 0 {name=p5 lab=G1B}
C {devices/ipin.sym} -100 480 0 0 {name=p6 lab=G2A}
C {devices/ipin.sym} -100 510 0 0 {name=p7 lab=G2B}
C {devices/ipin.sym} -100 540 0 0 {name=p8 lab=G3A}
C {devices/ipin.sym} -100 570 0 0 {name=p9 lab=G3B}
C {devices/ipin.sym} -100 600 0 0 {name=p10 lab=PB}
C {devices/ipin.sym} -100 630 0 0 {name=p11 lab=NB}
C {devices/ipin.sym} -100 660 0 0 {name=p12 lab=T0}
C {devices/ipin.sym} -100 690 0 0 {name=p13 lab=T1}
C {devices/ipin.sym} -100 720 0 0 {name=p14 lab=T2}
C {devices/ipin.sym} -100 750 0 0 {name=p15 lab=T3}
C {devices/opin.sym} -100 780 0 0 {name=p16 lab=OUTIP}
C {devices/opin.sym} -100 810 0 0 {name=p17 lab=OUTIN}
C {devices/opin.sym} -100 840 0 0 {name=p18 lab=OUTQP}
C {devices/opin.sym} -100 870 0 0 {name=p19 lab=OUTQN}
C {devices/iopin.sym} -100 900 0 0 {name=p20 lab=VDD}
C {devices/iopin.sym} -100 930 0 0 {name=p21 lab=VSS}
C {bias_iq.sym} 200 300 0 0 {name=XB }
N 100 250 80 250 {lab=PB}
C {devices/lab_pin.sym} 80 250 0 0 {name=l1 sig_type=std_logic lab=PB}
N 100 270 80 270 {lab=NB}
C {devices/lab_pin.sym} 80 270 0 0 {name=l2 sig_type=std_logic lab=NB}
N 300 250 320 250 {lab=nbif}
C {devices/lab_pin.sym} 320 250 0 1 {name=l3 sig_type=std_logic lab=nbif}
N 300 270 320 270 {lab=pbif}
C {devices/lab_pin.sym} 320 270 0 1 {name=l4 sig_type=std_logic lab=pbif}
N 300 290 320 290 {lab=nbv}
C {devices/lab_pin.sym} 320 290 0 1 {name=l5 sig_type=std_logic lab=nbv}
N 300 310 320 310 {lab=pcm}
C {devices/lab_pin.sym} 320 310 0 1 {name=l6 sig_type=std_logic lab=pcm}
N 300 330 320 330 {lab=VDD}
C {devices/lab_pin.sym} 320 330 0 1 {name=l7 sig_type=std_logic lab=VDD}
N 300 350 320 350 {lab=VSS}
C {devices/lab_pin.sym} 320 350 0 1 {name=l8 sig_type=std_logic lab=VSS}
C {vgac.sym} 600 300 0 0 {name=XV1I }
N 500 250 480 250 {lab=INIP}
C {devices/lab_pin.sym} 480 250 0 0 {name=l9 sig_type=std_logic lab=INIP}
N 500 270 480 270 {lab=ININ}
C {devices/lab_pin.sym} 480 270 0 0 {name=l10 sig_type=std_logic lab=ININ}
N 500 290 480 290 {lab=G1A}
C {devices/lab_pin.sym} 480 290 0 0 {name=l11 sig_type=std_logic lab=G1A}
N 500 310 480 310 {lab=G1B}
C {devices/lab_pin.sym} 480 310 0 0 {name=l12 sig_type=std_logic lab=G1B}
N 500 330 480 330 {lab=nbv}
C {devices/lab_pin.sym} 480 330 0 0 {name=l13 sig_type=std_logic lab=nbv}
N 500 350 480 350 {lab=pcm}
C {devices/lab_pin.sym} 480 350 0 0 {name=l14 sig_type=std_logic lab=pcm}
N 700 250 720 250 {lab=a1ip}
C {devices/lab_pin.sym} 720 250 0 1 {name=l15 sig_type=std_logic lab=a1ip}
N 700 270 720 270 {lab=a1in}
C {devices/lab_pin.sym} 720 270 0 1 {name=l16 sig_type=std_logic lab=a1in}
N 700 290 720 290 {lab=VDD}
C {devices/lab_pin.sym} 720 290 0 1 {name=l17 sig_type=std_logic lab=VDD}
N 700 310 720 310 {lab=VSS}
C {devices/lab_pin.sym} 720 310 0 1 {name=l18 sig_type=std_logic lab=VSS}
C {vgac.sym} 1000 300 0 0 {name=XV1Q }
N 900 250 880 250 {lab=INQP}
C {devices/lab_pin.sym} 880 250 0 0 {name=l19 sig_type=std_logic lab=INQP}
N 900 270 880 270 {lab=INQN}
C {devices/lab_pin.sym} 880 270 0 0 {name=l20 sig_type=std_logic lab=INQN}
N 900 290 880 290 {lab=G1A}
C {devices/lab_pin.sym} 880 290 0 0 {name=l21 sig_type=std_logic lab=G1A}
N 900 310 880 310 {lab=G1B}
C {devices/lab_pin.sym} 880 310 0 0 {name=l22 sig_type=std_logic lab=G1B}
N 900 330 880 330 {lab=nbv}
C {devices/lab_pin.sym} 880 330 0 0 {name=l23 sig_type=std_logic lab=nbv}
N 900 350 880 350 {lab=pcm}
C {devices/lab_pin.sym} 880 350 0 0 {name=l24 sig_type=std_logic lab=pcm}
N 1100 250 1120 250 {lab=a1qp}
C {devices/lab_pin.sym} 1120 250 0 1 {name=l25 sig_type=std_logic lab=a1qp}
N 1100 270 1120 270 {lab=a1qn}
C {devices/lab_pin.sym} 1120 270 0 1 {name=l26 sig_type=std_logic lab=a1qn}
N 1100 290 1120 290 {lab=VDD}
C {devices/lab_pin.sym} 1120 290 0 1 {name=l27 sig_type=std_logic lab=VDD}
N 1100 310 1120 310 {lab=VSS}
C {devices/lab_pin.sym} 1120 310 0 1 {name=l28 sig_type=std_logic lab=VSS}
C {cbpf.sym} 200 520 0 0 {name=XF }
N 100 430 80 430 {lab=a1ip}
C {devices/lab_pin.sym} 80 430 0 0 {name=l29 sig_type=std_logic lab=a1ip}
N 100 450 80 450 {lab=a1in}
C {devices/lab_pin.sym} 80 450 0 0 {name=l30 sig_type=std_logic lab=a1in}
N 100 470 80 470 {lab=a1qp}
C {devices/lab_pin.sym} 80 470 0 0 {name=l31 sig_type=std_logic lab=a1qp}
N 100 490 80 490 {lab=a1qn}
C {devices/lab_pin.sym} 80 490 0 0 {name=l32 sig_type=std_logic lab=a1qn}
N 100 510 80 510 {lab=pbif}
C {devices/lab_pin.sym} 80 510 0 0 {name=l33 sig_type=std_logic lab=pbif}
N 100 530 80 530 {lab=nbif}
C {devices/lab_pin.sym} 80 530 0 0 {name=l34 sig_type=std_logic lab=nbif}
N 100 550 80 550 {lab=T0}
C {devices/lab_pin.sym} 80 550 0 0 {name=l35 sig_type=std_logic lab=T0}
N 100 570 80 570 {lab=T1}
C {devices/lab_pin.sym} 80 570 0 0 {name=l36 sig_type=std_logic lab=T1}
N 100 590 80 590 {lab=T2}
C {devices/lab_pin.sym} 80 590 0 0 {name=l37 sig_type=std_logic lab=T2}
N 100 610 80 610 {lab=T3}
C {devices/lab_pin.sym} 80 610 0 0 {name=l38 sig_type=std_logic lab=T3}
N 300 430 320 430 {lab=fip}
C {devices/lab_pin.sym} 320 430 0 1 {name=l39 sig_type=std_logic lab=fip}
N 300 450 320 450 {lab=fin}
C {devices/lab_pin.sym} 320 450 0 1 {name=l40 sig_type=std_logic lab=fin}
N 300 470 320 470 {lab=fqp}
C {devices/lab_pin.sym} 320 470 0 1 {name=l41 sig_type=std_logic lab=fqp}
N 300 490 320 490 {lab=fqn}
C {devices/lab_pin.sym} 320 490 0 1 {name=l42 sig_type=std_logic lab=fqn}
N 300 510 320 510 {lab=VDD}
C {devices/lab_pin.sym} 320 510 0 1 {name=l43 sig_type=std_logic lab=VDD}
N 300 530 320 530 {lab=VSS}
C {devices/lab_pin.sym} 320 530 0 1 {name=l44 sig_type=std_logic lab=VSS}
C {vgab.sym} 200 730 0 0 {name=XV2I }
N 100 690 80 690 {lab=fip}
C {devices/lab_pin.sym} 80 690 0 0 {name=l45 sig_type=std_logic lab=fip}
N 100 710 80 710 {lab=fin}
C {devices/lab_pin.sym} 80 710 0 0 {name=l46 sig_type=std_logic lab=fin}
N 100 730 80 730 {lab=G2A}
C {devices/lab_pin.sym} 80 730 0 0 {name=l47 sig_type=std_logic lab=G2A}
N 100 750 80 750 {lab=G2B}
C {devices/lab_pin.sym} 80 750 0 0 {name=l48 sig_type=std_logic lab=G2B}
N 100 770 80 770 {lab=nbv}
C {devices/lab_pin.sym} 80 770 0 0 {name=l49 sig_type=std_logic lab=nbv}
N 300 690 320 690 {lab=a2ip}
C {devices/lab_pin.sym} 320 690 0 1 {name=l50 sig_type=std_logic lab=a2ip}
N 300 710 320 710 {lab=a2in}
C {devices/lab_pin.sym} 320 710 0 1 {name=l51 sig_type=std_logic lab=a2in}
N 300 730 320 730 {lab=VDD}
C {devices/lab_pin.sym} 320 730 0 1 {name=l52 sig_type=std_logic lab=VDD}
N 300 750 320 750 {lab=VSS}
C {devices/lab_pin.sym} 320 750 0 1 {name=l53 sig_type=std_logic lab=VSS}
C {vgab.sym} 600 730 0 0 {name=XV3I }
N 500 690 480 690 {lab=a2ip}
C {devices/lab_pin.sym} 480 690 0 0 {name=l54 sig_type=std_logic lab=a2ip}
N 500 710 480 710 {lab=a2in}
C {devices/lab_pin.sym} 480 710 0 0 {name=l55 sig_type=std_logic lab=a2in}
N 500 730 480 730 {lab=G3A}
C {devices/lab_pin.sym} 480 730 0 0 {name=l56 sig_type=std_logic lab=G3A}
N 500 750 480 750 {lab=G3B}
C {devices/lab_pin.sym} 480 750 0 0 {name=l57 sig_type=std_logic lab=G3B}
N 500 770 480 770 {lab=nbv}
C {devices/lab_pin.sym} 480 770 0 0 {name=l58 sig_type=std_logic lab=nbv}
N 700 690 720 690 {lab=a3ip}
C {devices/lab_pin.sym} 720 690 0 1 {name=l59 sig_type=std_logic lab=a3ip}
N 700 710 720 710 {lab=a3in}
C {devices/lab_pin.sym} 720 710 0 1 {name=l60 sig_type=std_logic lab=a3in}
N 700 730 720 730 {lab=VDD}
C {devices/lab_pin.sym} 720 730 0 1 {name=l61 sig_type=std_logic lab=VDD}
N 700 750 720 750 {lab=VSS}
C {devices/lab_pin.sym} 720 750 0 1 {name=l62 sig_type=std_logic lab=VSS}
C {vgab_fix.sym} 1000 720 0 0 {name=XV4I }
N 900 690 880 690 {lab=a3ip}
C {devices/lab_pin.sym} 880 690 0 0 {name=l63 sig_type=std_logic lab=a3ip}
N 900 710 880 710 {lab=a3in}
C {devices/lab_pin.sym} 880 710 0 0 {name=l64 sig_type=std_logic lab=a3in}
N 900 730 880 730 {lab=nbv}
C {devices/lab_pin.sym} 880 730 0 0 {name=l65 sig_type=std_logic lab=nbv}
N 1100 690 1120 690 {lab=a4ip}
C {devices/lab_pin.sym} 1120 690 0 1 {name=l66 sig_type=std_logic lab=a4ip}
N 1100 710 1120 710 {lab=a4in}
C {devices/lab_pin.sym} 1120 710 0 1 {name=l67 sig_type=std_logic lab=a4in}
N 1100 730 1120 730 {lab=VDD}
C {devices/lab_pin.sym} 1120 730 0 1 {name=l68 sig_type=std_logic lab=VDD}
N 1100 750 1120 750 {lab=VSS}
C {devices/lab_pin.sym} 1120 750 0 1 {name=l69 sig_type=std_logic lab=VSS}
C {vgac_fix.sym} 1400 720 0 0 {name=XV5I }
N 1300 690 1280 690 {lab=a4ip}
C {devices/lab_pin.sym} 1280 690 0 0 {name=l70 sig_type=std_logic lab=a4ip}
N 1300 710 1280 710 {lab=a4in}
C {devices/lab_pin.sym} 1280 710 0 0 {name=l71 sig_type=std_logic lab=a4in}
N 1300 730 1280 730 {lab=nbv}
C {devices/lab_pin.sym} 1280 730 0 0 {name=l72 sig_type=std_logic lab=nbv}
N 1300 750 1280 750 {lab=pcm}
C {devices/lab_pin.sym} 1280 750 0 0 {name=l73 sig_type=std_logic lab=pcm}
N 1500 690 1520 690 {lab=OUTIP}
C {devices/lab_pin.sym} 1520 690 0 1 {name=l74 sig_type=std_logic lab=OUTIP}
N 1500 710 1520 710 {lab=OUTIN}
C {devices/lab_pin.sym} 1520 710 0 1 {name=l75 sig_type=std_logic lab=OUTIN}
N 1500 730 1520 730 {lab=VDD}
C {devices/lab_pin.sym} 1520 730 0 1 {name=l76 sig_type=std_logic lab=VDD}
N 1500 750 1520 750 {lab=VSS}
C {devices/lab_pin.sym} 1520 750 0 1 {name=l77 sig_type=std_logic lab=VSS}
C {vgab.sym} 200 910 0 0 {name=XV2Q }
N 100 870 80 870 {lab=fqp}
C {devices/lab_pin.sym} 80 870 0 0 {name=l78 sig_type=std_logic lab=fqp}
N 100 890 80 890 {lab=fqn}
C {devices/lab_pin.sym} 80 890 0 0 {name=l79 sig_type=std_logic lab=fqn}
N 100 910 80 910 {lab=G2A}
C {devices/lab_pin.sym} 80 910 0 0 {name=l80 sig_type=std_logic lab=G2A}
N 100 930 80 930 {lab=G2B}
C {devices/lab_pin.sym} 80 930 0 0 {name=l81 sig_type=std_logic lab=G2B}
N 100 950 80 950 {lab=nbv}
C {devices/lab_pin.sym} 80 950 0 0 {name=l82 sig_type=std_logic lab=nbv}
N 300 870 320 870 {lab=a2qp}
C {devices/lab_pin.sym} 320 870 0 1 {name=l83 sig_type=std_logic lab=a2qp}
N 300 890 320 890 {lab=a2qn}
C {devices/lab_pin.sym} 320 890 0 1 {name=l84 sig_type=std_logic lab=a2qn}
N 300 910 320 910 {lab=VDD}
C {devices/lab_pin.sym} 320 910 0 1 {name=l85 sig_type=std_logic lab=VDD}
N 300 930 320 930 {lab=VSS}
C {devices/lab_pin.sym} 320 930 0 1 {name=l86 sig_type=std_logic lab=VSS}
C {vgab.sym} 600 910 0 0 {name=XV3Q }
N 500 870 480 870 {lab=a2qp}
C {devices/lab_pin.sym} 480 870 0 0 {name=l87 sig_type=std_logic lab=a2qp}
N 500 890 480 890 {lab=a2qn}
C {devices/lab_pin.sym} 480 890 0 0 {name=l88 sig_type=std_logic lab=a2qn}
N 500 910 480 910 {lab=G3A}
C {devices/lab_pin.sym} 480 910 0 0 {name=l89 sig_type=std_logic lab=G3A}
N 500 930 480 930 {lab=G3B}
C {devices/lab_pin.sym} 480 930 0 0 {name=l90 sig_type=std_logic lab=G3B}
N 500 950 480 950 {lab=nbv}
C {devices/lab_pin.sym} 480 950 0 0 {name=l91 sig_type=std_logic lab=nbv}
N 700 870 720 870 {lab=a3qp}
C {devices/lab_pin.sym} 720 870 0 1 {name=l92 sig_type=std_logic lab=a3qp}
N 700 890 720 890 {lab=a3qn}
C {devices/lab_pin.sym} 720 890 0 1 {name=l93 sig_type=std_logic lab=a3qn}
N 700 910 720 910 {lab=VDD}
C {devices/lab_pin.sym} 720 910 0 1 {name=l94 sig_type=std_logic lab=VDD}
N 700 930 720 930 {lab=VSS}
C {devices/lab_pin.sym} 720 930 0 1 {name=l95 sig_type=std_logic lab=VSS}
C {vgab_fix.sym} 1000 910 0 0 {name=XV4Q }
N 900 880 880 880 {lab=a3qp}
C {devices/lab_pin.sym} 880 880 0 0 {name=l96 sig_type=std_logic lab=a3qp}
N 900 900 880 900 {lab=a3qn}
C {devices/lab_pin.sym} 880 900 0 0 {name=l97 sig_type=std_logic lab=a3qn}
N 900 920 880 920 {lab=nbv}
C {devices/lab_pin.sym} 880 920 0 0 {name=l98 sig_type=std_logic lab=nbv}
N 1100 880 1120 880 {lab=a4qp}
C {devices/lab_pin.sym} 1120 880 0 1 {name=l99 sig_type=std_logic lab=a4qp}
N 1100 900 1120 900 {lab=a4qn}
C {devices/lab_pin.sym} 1120 900 0 1 {name=l100 sig_type=std_logic lab=a4qn}
N 1100 920 1120 920 {lab=VDD}
C {devices/lab_pin.sym} 1120 920 0 1 {name=l101 sig_type=std_logic lab=VDD}
N 1100 940 1120 940 {lab=VSS}
C {devices/lab_pin.sym} 1120 940 0 1 {name=l102 sig_type=std_logic lab=VSS}
C {vgac_fix.sym} 1400 910 0 0 {name=XV5Q }
N 1300 880 1280 880 {lab=a4qp}
C {devices/lab_pin.sym} 1280 880 0 0 {name=l103 sig_type=std_logic lab=a4qp}
N 1300 900 1280 900 {lab=a4qn}
C {devices/lab_pin.sym} 1280 900 0 0 {name=l104 sig_type=std_logic lab=a4qn}
N 1300 920 1280 920 {lab=nbv}
C {devices/lab_pin.sym} 1280 920 0 0 {name=l105 sig_type=std_logic lab=nbv}
N 1300 940 1280 940 {lab=pcm}
C {devices/lab_pin.sym} 1280 940 0 0 {name=l106 sig_type=std_logic lab=pcm}
N 1500 880 1520 880 {lab=OUTQP}
C {devices/lab_pin.sym} 1520 880 0 1 {name=l107 sig_type=std_logic lab=OUTQP}
N 1500 900 1520 900 {lab=OUTQN}
C {devices/lab_pin.sym} 1520 900 0 1 {name=l108 sig_type=std_logic lab=OUTQN}
N 1500 920 1520 920 {lab=VDD}
C {devices/lab_pin.sym} 1520 920 0 1 {name=l109 sig_type=std_logic lab=VDD}
N 1500 940 1520 940 {lab=VSS}
C {devices/lab_pin.sym} 1520 940 0 1 {name=l110 sig_type=std_logic lab=VSS}
C {devices/title.sym} 160 1430 0 0 {name=l_title author="GNSS AFE / GF180MCU"}

v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {tb_rccal: RC calibration replica, all 16 codes in parallel} 100 80 0 0 0.6 0.6 {}
C {devices/vsource.sym} 200 300 0 0 {name=VDD value="3.3" savecurrent=false}
N 200 270 200 250 {lab=vdd}
C {devices/lab_pin.sym} 200 250 0 0 {name=l1 sig_type=std_logic lab=vdd}
N 200 330 200 350 {lab=0}
C {devices/lab_pin.sym} 200 350 0 0 {name=l2 sig_type=std_logic lab=0}
C {devices/vsource.sym} 460 300 0 0 {name=VEN value="pulse(0 3.3 20n 0.2n 0.2n 1 2)" savecurrent=false}
N 460 270 460 250 {lab=en}
C {devices/lab_pin.sym} 460 250 0 0 {name=l3 sig_type=std_logic lab=en}
N 460 330 460 350 {lab=0}
C {devices/lab_pin.sym} 460 350 0 0 {name=l4 sig_type=std_logic lab=0}
C {devices/vsource.sym} 720 300 0 0 {name=VCK value="pulse(0 3.3 508.7586n 0.2n 0.2n 1 2)" savecurrent=false}
N 720 270 720 250 {lab=ck}
C {devices/lab_pin.sym} 720 250 0 0 {name=l5 sig_type=std_logic lab=ck}
N 720 330 720 350 {lab=0}
C {devices/lab_pin.sym} 720 350 0 0 {name=l6 sig_type=std_logic lab=0}
C {rc_cal.sym} 980 300 0 0 {name=XC0 }
N 880 250 860 250 {lab=en}
C {devices/lab_pin.sym} 860 250 0 0 {name=l7 sig_type=std_logic lab=en}
N 880 270 860 270 {lab=ck}
C {devices/lab_pin.sym} 860 270 0 0 {name=l8 sig_type=std_logic lab=ck}
N 880 290 860 290 {lab=0}
C {devices/lab_pin.sym} 860 290 0 0 {name=l9 sig_type=std_logic lab=0}
N 880 310 860 310 {lab=0}
C {devices/lab_pin.sym} 860 310 0 0 {name=l10 sig_type=std_logic lab=0}
N 880 330 860 330 {lab=0}
C {devices/lab_pin.sym} 860 330 0 0 {name=l11 sig_type=std_logic lab=0}
N 880 350 860 350 {lab=0}
C {devices/lab_pin.sym} 860 350 0 0 {name=l12 sig_type=std_logic lab=0}
N 1080 250 1100 250 {lab=o0}
C {devices/lab_pin.sym} 1100 250 0 1 {name=l13 sig_type=std_logic lab=o0}
N 1080 270 1100 270 {lab=vdd}
C {devices/lab_pin.sym} 1100 270 0 1 {name=l14 sig_type=std_logic lab=vdd}
N 1080 290 1100 290 {lab=0}
C {devices/lab_pin.sym} 1100 290 0 1 {name=l15 sig_type=std_logic lab=0}
C {devices/capa.sym} 1240 300 0 0 {name=CO0 value=20f footprint=1206 device=capacitor m=1}
N 1240 270 1240 250 {lab=o0}
C {devices/lab_pin.sym} 1240 250 0 0 {name=l16 sig_type=std_logic lab=o0}
N 1240 330 1240 350 {lab=0}
C {devices/lab_pin.sym} 1240 350 0 0 {name=l17 sig_type=std_logic lab=0}
C {rc_cal.sym} 1500 300 0 0 {name=XC1 }
N 1400 250 1380 250 {lab=en}
C {devices/lab_pin.sym} 1380 250 0 0 {name=l18 sig_type=std_logic lab=en}
N 1400 270 1380 270 {lab=ck}
C {devices/lab_pin.sym} 1380 270 0 0 {name=l19 sig_type=std_logic lab=ck}
N 1400 290 1380 290 {lab=vdd}
C {devices/lab_pin.sym} 1380 290 0 0 {name=l20 sig_type=std_logic lab=vdd}
N 1400 310 1380 310 {lab=0}
C {devices/lab_pin.sym} 1380 310 0 0 {name=l21 sig_type=std_logic lab=0}
N 1400 330 1380 330 {lab=0}
C {devices/lab_pin.sym} 1380 330 0 0 {name=l22 sig_type=std_logic lab=0}
N 1400 350 1380 350 {lab=0}
C {devices/lab_pin.sym} 1380 350 0 0 {name=l23 sig_type=std_logic lab=0}
N 1600 250 1620 250 {lab=o1}
C {devices/lab_pin.sym} 1620 250 0 1 {name=l24 sig_type=std_logic lab=o1}
N 1600 270 1620 270 {lab=vdd}
C {devices/lab_pin.sym} 1620 270 0 1 {name=l25 sig_type=std_logic lab=vdd}
N 1600 290 1620 290 {lab=0}
C {devices/lab_pin.sym} 1620 290 0 1 {name=l26 sig_type=std_logic lab=0}
C {devices/capa.sym} 200 500 0 0 {name=CO1 value=20f footprint=1206 device=capacitor m=1}
N 200 470 200 450 {lab=o1}
C {devices/lab_pin.sym} 200 450 0 0 {name=l27 sig_type=std_logic lab=o1}
N 200 530 200 550 {lab=0}
C {devices/lab_pin.sym} 200 550 0 0 {name=l28 sig_type=std_logic lab=0}
C {rc_cal.sym} 460 500 0 0 {name=XC2 }
N 360 450 340 450 {lab=en}
C {devices/lab_pin.sym} 340 450 0 0 {name=l29 sig_type=std_logic lab=en}
N 360 470 340 470 {lab=ck}
C {devices/lab_pin.sym} 340 470 0 0 {name=l30 sig_type=std_logic lab=ck}
N 360 490 340 490 {lab=0}
C {devices/lab_pin.sym} 340 490 0 0 {name=l31 sig_type=std_logic lab=0}
N 360 510 340 510 {lab=vdd}
C {devices/lab_pin.sym} 340 510 0 0 {name=l32 sig_type=std_logic lab=vdd}
N 360 530 340 530 {lab=0}
C {devices/lab_pin.sym} 340 530 0 0 {name=l33 sig_type=std_logic lab=0}
N 360 550 340 550 {lab=0}
C {devices/lab_pin.sym} 340 550 0 0 {name=l34 sig_type=std_logic lab=0}
N 560 450 580 450 {lab=o2}
C {devices/lab_pin.sym} 580 450 0 1 {name=l35 sig_type=std_logic lab=o2}
N 560 470 580 470 {lab=vdd}
C {devices/lab_pin.sym} 580 470 0 1 {name=l36 sig_type=std_logic lab=vdd}
N 560 490 580 490 {lab=0}
C {devices/lab_pin.sym} 580 490 0 1 {name=l37 sig_type=std_logic lab=0}
C {devices/capa.sym} 720 500 0 0 {name=CO2 value=20f footprint=1206 device=capacitor m=1}
N 720 470 720 450 {lab=o2}
C {devices/lab_pin.sym} 720 450 0 0 {name=l38 sig_type=std_logic lab=o2}
N 720 530 720 550 {lab=0}
C {devices/lab_pin.sym} 720 550 0 0 {name=l39 sig_type=std_logic lab=0}
C {rc_cal.sym} 980 500 0 0 {name=XC3 }
N 880 450 860 450 {lab=en}
C {devices/lab_pin.sym} 860 450 0 0 {name=l40 sig_type=std_logic lab=en}
N 880 470 860 470 {lab=ck}
C {devices/lab_pin.sym} 860 470 0 0 {name=l41 sig_type=std_logic lab=ck}
N 880 490 860 490 {lab=vdd}
C {devices/lab_pin.sym} 860 490 0 0 {name=l42 sig_type=std_logic lab=vdd}
N 880 510 860 510 {lab=vdd}
C {devices/lab_pin.sym} 860 510 0 0 {name=l43 sig_type=std_logic lab=vdd}
N 880 530 860 530 {lab=0}
C {devices/lab_pin.sym} 860 530 0 0 {name=l44 sig_type=std_logic lab=0}
N 880 550 860 550 {lab=0}
C {devices/lab_pin.sym} 860 550 0 0 {name=l45 sig_type=std_logic lab=0}
N 1080 450 1100 450 {lab=o3}
C {devices/lab_pin.sym} 1100 450 0 1 {name=l46 sig_type=std_logic lab=o3}
N 1080 470 1100 470 {lab=vdd}
C {devices/lab_pin.sym} 1100 470 0 1 {name=l47 sig_type=std_logic lab=vdd}
N 1080 490 1100 490 {lab=0}
C {devices/lab_pin.sym} 1100 490 0 1 {name=l48 sig_type=std_logic lab=0}
C {devices/capa.sym} 1240 500 0 0 {name=CO3 value=20f footprint=1206 device=capacitor m=1}
N 1240 470 1240 450 {lab=o3}
C {devices/lab_pin.sym} 1240 450 0 0 {name=l49 sig_type=std_logic lab=o3}
N 1240 530 1240 550 {lab=0}
C {devices/lab_pin.sym} 1240 550 0 0 {name=l50 sig_type=std_logic lab=0}
C {rc_cal.sym} 1500 500 0 0 {name=XC4 }
N 1400 450 1380 450 {lab=en}
C {devices/lab_pin.sym} 1380 450 0 0 {name=l51 sig_type=std_logic lab=en}
N 1400 470 1380 470 {lab=ck}
C {devices/lab_pin.sym} 1380 470 0 0 {name=l52 sig_type=std_logic lab=ck}
N 1400 490 1380 490 {lab=0}
C {devices/lab_pin.sym} 1380 490 0 0 {name=l53 sig_type=std_logic lab=0}
N 1400 510 1380 510 {lab=0}
C {devices/lab_pin.sym} 1380 510 0 0 {name=l54 sig_type=std_logic lab=0}
N 1400 530 1380 530 {lab=vdd}
C {devices/lab_pin.sym} 1380 530 0 0 {name=l55 sig_type=std_logic lab=vdd}
N 1400 550 1380 550 {lab=0}
C {devices/lab_pin.sym} 1380 550 0 0 {name=l56 sig_type=std_logic lab=0}
N 1600 450 1620 450 {lab=o4}
C {devices/lab_pin.sym} 1620 450 0 1 {name=l57 sig_type=std_logic lab=o4}
N 1600 470 1620 470 {lab=vdd}
C {devices/lab_pin.sym} 1620 470 0 1 {name=l58 sig_type=std_logic lab=vdd}
N 1600 490 1620 490 {lab=0}
C {devices/lab_pin.sym} 1620 490 0 1 {name=l59 sig_type=std_logic lab=0}
C {devices/capa.sym} 200 700 0 0 {name=CO4 value=20f footprint=1206 device=capacitor m=1}
N 200 670 200 650 {lab=o4}
C {devices/lab_pin.sym} 200 650 0 0 {name=l60 sig_type=std_logic lab=o4}
N 200 730 200 750 {lab=0}
C {devices/lab_pin.sym} 200 750 0 0 {name=l61 sig_type=std_logic lab=0}
C {rc_cal.sym} 460 700 0 0 {name=XC5 }
N 360 650 340 650 {lab=en}
C {devices/lab_pin.sym} 340 650 0 0 {name=l62 sig_type=std_logic lab=en}
N 360 670 340 670 {lab=ck}
C {devices/lab_pin.sym} 340 670 0 0 {name=l63 sig_type=std_logic lab=ck}
N 360 690 340 690 {lab=vdd}
C {devices/lab_pin.sym} 340 690 0 0 {name=l64 sig_type=std_logic lab=vdd}
N 360 710 340 710 {lab=0}
C {devices/lab_pin.sym} 340 710 0 0 {name=l65 sig_type=std_logic lab=0}
N 360 730 340 730 {lab=vdd}
C {devices/lab_pin.sym} 340 730 0 0 {name=l66 sig_type=std_logic lab=vdd}
N 360 750 340 750 {lab=0}
C {devices/lab_pin.sym} 340 750 0 0 {name=l67 sig_type=std_logic lab=0}
N 560 650 580 650 {lab=o5}
C {devices/lab_pin.sym} 580 650 0 1 {name=l68 sig_type=std_logic lab=o5}
N 560 670 580 670 {lab=vdd}
C {devices/lab_pin.sym} 580 670 0 1 {name=l69 sig_type=std_logic lab=vdd}
N 560 690 580 690 {lab=0}
C {devices/lab_pin.sym} 580 690 0 1 {name=l70 sig_type=std_logic lab=0}
C {devices/capa.sym} 720 700 0 0 {name=CO5 value=20f footprint=1206 device=capacitor m=1}
N 720 670 720 650 {lab=o5}
C {devices/lab_pin.sym} 720 650 0 0 {name=l71 sig_type=std_logic lab=o5}
N 720 730 720 750 {lab=0}
C {devices/lab_pin.sym} 720 750 0 0 {name=l72 sig_type=std_logic lab=0}
C {rc_cal.sym} 980 700 0 0 {name=XC6 }
N 880 650 860 650 {lab=en}
C {devices/lab_pin.sym} 860 650 0 0 {name=l73 sig_type=std_logic lab=en}
N 880 670 860 670 {lab=ck}
C {devices/lab_pin.sym} 860 670 0 0 {name=l74 sig_type=std_logic lab=ck}
N 880 690 860 690 {lab=0}
C {devices/lab_pin.sym} 860 690 0 0 {name=l75 sig_type=std_logic lab=0}
N 880 710 860 710 {lab=vdd}
C {devices/lab_pin.sym} 860 710 0 0 {name=l76 sig_type=std_logic lab=vdd}
N 880 730 860 730 {lab=vdd}
C {devices/lab_pin.sym} 860 730 0 0 {name=l77 sig_type=std_logic lab=vdd}
N 880 750 860 750 {lab=0}
C {devices/lab_pin.sym} 860 750 0 0 {name=l78 sig_type=std_logic lab=0}
N 1080 650 1100 650 {lab=o6}
C {devices/lab_pin.sym} 1100 650 0 1 {name=l79 sig_type=std_logic lab=o6}
N 1080 670 1100 670 {lab=vdd}
C {devices/lab_pin.sym} 1100 670 0 1 {name=l80 sig_type=std_logic lab=vdd}
N 1080 690 1100 690 {lab=0}
C {devices/lab_pin.sym} 1100 690 0 1 {name=l81 sig_type=std_logic lab=0}
C {devices/capa.sym} 1240 700 0 0 {name=CO6 value=20f footprint=1206 device=capacitor m=1}
N 1240 670 1240 650 {lab=o6}
C {devices/lab_pin.sym} 1240 650 0 0 {name=l82 sig_type=std_logic lab=o6}
N 1240 730 1240 750 {lab=0}
C {devices/lab_pin.sym} 1240 750 0 0 {name=l83 sig_type=std_logic lab=0}
C {rc_cal.sym} 1500 700 0 0 {name=XC7 }
N 1400 650 1380 650 {lab=en}
C {devices/lab_pin.sym} 1380 650 0 0 {name=l84 sig_type=std_logic lab=en}
N 1400 670 1380 670 {lab=ck}
C {devices/lab_pin.sym} 1380 670 0 0 {name=l85 sig_type=std_logic lab=ck}
N 1400 690 1380 690 {lab=vdd}
C {devices/lab_pin.sym} 1380 690 0 0 {name=l86 sig_type=std_logic lab=vdd}
N 1400 710 1380 710 {lab=vdd}
C {devices/lab_pin.sym} 1380 710 0 0 {name=l87 sig_type=std_logic lab=vdd}
N 1400 730 1380 730 {lab=vdd}
C {devices/lab_pin.sym} 1380 730 0 0 {name=l88 sig_type=std_logic lab=vdd}
N 1400 750 1380 750 {lab=0}
C {devices/lab_pin.sym} 1380 750 0 0 {name=l89 sig_type=std_logic lab=0}
N 1600 650 1620 650 {lab=o7}
C {devices/lab_pin.sym} 1620 650 0 1 {name=l90 sig_type=std_logic lab=o7}
N 1600 670 1620 670 {lab=vdd}
C {devices/lab_pin.sym} 1620 670 0 1 {name=l91 sig_type=std_logic lab=vdd}
N 1600 690 1620 690 {lab=0}
C {devices/lab_pin.sym} 1620 690 0 1 {name=l92 sig_type=std_logic lab=0}
C {devices/capa.sym} 200 900 0 0 {name=CO7 value=20f footprint=1206 device=capacitor m=1}
N 200 870 200 850 {lab=o7}
C {devices/lab_pin.sym} 200 850 0 0 {name=l93 sig_type=std_logic lab=o7}
N 200 930 200 950 {lab=0}
C {devices/lab_pin.sym} 200 950 0 0 {name=l94 sig_type=std_logic lab=0}
C {rc_cal.sym} 460 900 0 0 {name=XC8 }
N 360 850 340 850 {lab=en}
C {devices/lab_pin.sym} 340 850 0 0 {name=l95 sig_type=std_logic lab=en}
N 360 870 340 870 {lab=ck}
C {devices/lab_pin.sym} 340 870 0 0 {name=l96 sig_type=std_logic lab=ck}
N 360 890 340 890 {lab=0}
C {devices/lab_pin.sym} 340 890 0 0 {name=l97 sig_type=std_logic lab=0}
N 360 910 340 910 {lab=0}
C {devices/lab_pin.sym} 340 910 0 0 {name=l98 sig_type=std_logic lab=0}
N 360 930 340 930 {lab=0}
C {devices/lab_pin.sym} 340 930 0 0 {name=l99 sig_type=std_logic lab=0}
N 360 950 340 950 {lab=vdd}
C {devices/lab_pin.sym} 340 950 0 0 {name=l100 sig_type=std_logic lab=vdd}
N 560 850 580 850 {lab=o8}
C {devices/lab_pin.sym} 580 850 0 1 {name=l101 sig_type=std_logic lab=o8}
N 560 870 580 870 {lab=vdd}
C {devices/lab_pin.sym} 580 870 0 1 {name=l102 sig_type=std_logic lab=vdd}
N 560 890 580 890 {lab=0}
C {devices/lab_pin.sym} 580 890 0 1 {name=l103 sig_type=std_logic lab=0}
C {devices/capa.sym} 720 900 0 0 {name=CO8 value=20f footprint=1206 device=capacitor m=1}
N 720 870 720 850 {lab=o8}
C {devices/lab_pin.sym} 720 850 0 0 {name=l104 sig_type=std_logic lab=o8}
N 720 930 720 950 {lab=0}
C {devices/lab_pin.sym} 720 950 0 0 {name=l105 sig_type=std_logic lab=0}
C {rc_cal.sym} 980 900 0 0 {name=XC9 }
N 880 850 860 850 {lab=en}
C {devices/lab_pin.sym} 860 850 0 0 {name=l106 sig_type=std_logic lab=en}
N 880 870 860 870 {lab=ck}
C {devices/lab_pin.sym} 860 870 0 0 {name=l107 sig_type=std_logic lab=ck}
N 880 890 860 890 {lab=vdd}
C {devices/lab_pin.sym} 860 890 0 0 {name=l108 sig_type=std_logic lab=vdd}
N 880 910 860 910 {lab=0}
C {devices/lab_pin.sym} 860 910 0 0 {name=l109 sig_type=std_logic lab=0}
N 880 930 860 930 {lab=0}
C {devices/lab_pin.sym} 860 930 0 0 {name=l110 sig_type=std_logic lab=0}
N 880 950 860 950 {lab=vdd}
C {devices/lab_pin.sym} 860 950 0 0 {name=l111 sig_type=std_logic lab=vdd}
N 1080 850 1100 850 {lab=o9}
C {devices/lab_pin.sym} 1100 850 0 1 {name=l112 sig_type=std_logic lab=o9}
N 1080 870 1100 870 {lab=vdd}
C {devices/lab_pin.sym} 1100 870 0 1 {name=l113 sig_type=std_logic lab=vdd}
N 1080 890 1100 890 {lab=0}
C {devices/lab_pin.sym} 1100 890 0 1 {name=l114 sig_type=std_logic lab=0}
C {devices/capa.sym} 1240 900 0 0 {name=CO9 value=20f footprint=1206 device=capacitor m=1}
N 1240 870 1240 850 {lab=o9}
C {devices/lab_pin.sym} 1240 850 0 0 {name=l115 sig_type=std_logic lab=o9}
N 1240 930 1240 950 {lab=0}
C {devices/lab_pin.sym} 1240 950 0 0 {name=l116 sig_type=std_logic lab=0}
C {rc_cal.sym} 1500 900 0 0 {name=XC10 }
N 1400 850 1380 850 {lab=en}
C {devices/lab_pin.sym} 1380 850 0 0 {name=l117 sig_type=std_logic lab=en}
N 1400 870 1380 870 {lab=ck}
C {devices/lab_pin.sym} 1380 870 0 0 {name=l118 sig_type=std_logic lab=ck}
N 1400 890 1380 890 {lab=0}
C {devices/lab_pin.sym} 1380 890 0 0 {name=l119 sig_type=std_logic lab=0}
N 1400 910 1380 910 {lab=vdd}
C {devices/lab_pin.sym} 1380 910 0 0 {name=l120 sig_type=std_logic lab=vdd}
N 1400 930 1380 930 {lab=0}
C {devices/lab_pin.sym} 1380 930 0 0 {name=l121 sig_type=std_logic lab=0}
N 1400 950 1380 950 {lab=vdd}
C {devices/lab_pin.sym} 1380 950 0 0 {name=l122 sig_type=std_logic lab=vdd}
N 1600 850 1620 850 {lab=o10}
C {devices/lab_pin.sym} 1620 850 0 1 {name=l123 sig_type=std_logic lab=o10}
N 1600 870 1620 870 {lab=vdd}
C {devices/lab_pin.sym} 1620 870 0 1 {name=l124 sig_type=std_logic lab=vdd}
N 1600 890 1620 890 {lab=0}
C {devices/lab_pin.sym} 1620 890 0 1 {name=l125 sig_type=std_logic lab=0}
C {devices/capa.sym} 200 1100 0 0 {name=CO10 value=20f footprint=1206 device=capacitor m=1}
N 200 1070 200 1050 {lab=o10}
C {devices/lab_pin.sym} 200 1050 0 0 {name=l126 sig_type=std_logic lab=o10}
N 200 1130 200 1150 {lab=0}
C {devices/lab_pin.sym} 200 1150 0 0 {name=l127 sig_type=std_logic lab=0}
C {rc_cal.sym} 460 1100 0 0 {name=XC11 }
N 360 1050 340 1050 {lab=en}
C {devices/lab_pin.sym} 340 1050 0 0 {name=l128 sig_type=std_logic lab=en}
N 360 1070 340 1070 {lab=ck}
C {devices/lab_pin.sym} 340 1070 0 0 {name=l129 sig_type=std_logic lab=ck}
N 360 1090 340 1090 {lab=vdd}
C {devices/lab_pin.sym} 340 1090 0 0 {name=l130 sig_type=std_logic lab=vdd}
N 360 1110 340 1110 {lab=vdd}
C {devices/lab_pin.sym} 340 1110 0 0 {name=l131 sig_type=std_logic lab=vdd}
N 360 1130 340 1130 {lab=0}
C {devices/lab_pin.sym} 340 1130 0 0 {name=l132 sig_type=std_logic lab=0}
N 360 1150 340 1150 {lab=vdd}
C {devices/lab_pin.sym} 340 1150 0 0 {name=l133 sig_type=std_logic lab=vdd}
N 560 1050 580 1050 {lab=o11}
C {devices/lab_pin.sym} 580 1050 0 1 {name=l134 sig_type=std_logic lab=o11}
N 560 1070 580 1070 {lab=vdd}
C {devices/lab_pin.sym} 580 1070 0 1 {name=l135 sig_type=std_logic lab=vdd}
N 560 1090 580 1090 {lab=0}
C {devices/lab_pin.sym} 580 1090 0 1 {name=l136 sig_type=std_logic lab=0}
C {devices/capa.sym} 720 1100 0 0 {name=CO11 value=20f footprint=1206 device=capacitor m=1}
N 720 1070 720 1050 {lab=o11}
C {devices/lab_pin.sym} 720 1050 0 0 {name=l137 sig_type=std_logic lab=o11}
N 720 1130 720 1150 {lab=0}
C {devices/lab_pin.sym} 720 1150 0 0 {name=l138 sig_type=std_logic lab=0}
C {rc_cal.sym} 980 1100 0 0 {name=XC12 }
N 880 1050 860 1050 {lab=en}
C {devices/lab_pin.sym} 860 1050 0 0 {name=l139 sig_type=std_logic lab=en}
N 880 1070 860 1070 {lab=ck}
C {devices/lab_pin.sym} 860 1070 0 0 {name=l140 sig_type=std_logic lab=ck}
N 880 1090 860 1090 {lab=0}
C {devices/lab_pin.sym} 860 1090 0 0 {name=l141 sig_type=std_logic lab=0}
N 880 1110 860 1110 {lab=0}
C {devices/lab_pin.sym} 860 1110 0 0 {name=l142 sig_type=std_logic lab=0}
N 880 1130 860 1130 {lab=vdd}
C {devices/lab_pin.sym} 860 1130 0 0 {name=l143 sig_type=std_logic lab=vdd}
N 880 1150 860 1150 {lab=vdd}
C {devices/lab_pin.sym} 860 1150 0 0 {name=l144 sig_type=std_logic lab=vdd}
N 1080 1050 1100 1050 {lab=o12}
C {devices/lab_pin.sym} 1100 1050 0 1 {name=l145 sig_type=std_logic lab=o12}
N 1080 1070 1100 1070 {lab=vdd}
C {devices/lab_pin.sym} 1100 1070 0 1 {name=l146 sig_type=std_logic lab=vdd}
N 1080 1090 1100 1090 {lab=0}
C {devices/lab_pin.sym} 1100 1090 0 1 {name=l147 sig_type=std_logic lab=0}
C {devices/capa.sym} 1240 1100 0 0 {name=CO12 value=20f footprint=1206 device=capacitor m=1}
N 1240 1070 1240 1050 {lab=o12}
C {devices/lab_pin.sym} 1240 1050 0 0 {name=l148 sig_type=std_logic lab=o12}
N 1240 1130 1240 1150 {lab=0}
C {devices/lab_pin.sym} 1240 1150 0 0 {name=l149 sig_type=std_logic lab=0}
C {rc_cal.sym} 1500 1100 0 0 {name=XC13 }
N 1400 1050 1380 1050 {lab=en}
C {devices/lab_pin.sym} 1380 1050 0 0 {name=l150 sig_type=std_logic lab=en}
N 1400 1070 1380 1070 {lab=ck}
C {devices/lab_pin.sym} 1380 1070 0 0 {name=l151 sig_type=std_logic lab=ck}
N 1400 1090 1380 1090 {lab=vdd}
C {devices/lab_pin.sym} 1380 1090 0 0 {name=l152 sig_type=std_logic lab=vdd}
N 1400 1110 1380 1110 {lab=0}
C {devices/lab_pin.sym} 1380 1110 0 0 {name=l153 sig_type=std_logic lab=0}
N 1400 1130 1380 1130 {lab=vdd}
C {devices/lab_pin.sym} 1380 1130 0 0 {name=l154 sig_type=std_logic lab=vdd}
N 1400 1150 1380 1150 {lab=vdd}
C {devices/lab_pin.sym} 1380 1150 0 0 {name=l155 sig_type=std_logic lab=vdd}
N 1600 1050 1620 1050 {lab=o13}
C {devices/lab_pin.sym} 1620 1050 0 1 {name=l156 sig_type=std_logic lab=o13}
N 1600 1070 1620 1070 {lab=vdd}
C {devices/lab_pin.sym} 1620 1070 0 1 {name=l157 sig_type=std_logic lab=vdd}
N 1600 1090 1620 1090 {lab=0}
C {devices/lab_pin.sym} 1620 1090 0 1 {name=l158 sig_type=std_logic lab=0}
C {devices/capa.sym} 200 1300 0 0 {name=CO13 value=20f footprint=1206 device=capacitor m=1}
N 200 1270 200 1250 {lab=o13}
C {devices/lab_pin.sym} 200 1250 0 0 {name=l159 sig_type=std_logic lab=o13}
N 200 1330 200 1350 {lab=0}
C {devices/lab_pin.sym} 200 1350 0 0 {name=l160 sig_type=std_logic lab=0}
C {rc_cal.sym} 460 1300 0 0 {name=XC14 }
N 360 1250 340 1250 {lab=en}
C {devices/lab_pin.sym} 340 1250 0 0 {name=l161 sig_type=std_logic lab=en}
N 360 1270 340 1270 {lab=ck}
C {devices/lab_pin.sym} 340 1270 0 0 {name=l162 sig_type=std_logic lab=ck}
N 360 1290 340 1290 {lab=0}
C {devices/lab_pin.sym} 340 1290 0 0 {name=l163 sig_type=std_logic lab=0}
N 360 1310 340 1310 {lab=vdd}
C {devices/lab_pin.sym} 340 1310 0 0 {name=l164 sig_type=std_logic lab=vdd}
N 360 1330 340 1330 {lab=vdd}
C {devices/lab_pin.sym} 340 1330 0 0 {name=l165 sig_type=std_logic lab=vdd}
N 360 1350 340 1350 {lab=vdd}
C {devices/lab_pin.sym} 340 1350 0 0 {name=l166 sig_type=std_logic lab=vdd}
N 560 1250 580 1250 {lab=o14}
C {devices/lab_pin.sym} 580 1250 0 1 {name=l167 sig_type=std_logic lab=o14}
N 560 1270 580 1270 {lab=vdd}
C {devices/lab_pin.sym} 580 1270 0 1 {name=l168 sig_type=std_logic lab=vdd}
N 560 1290 580 1290 {lab=0}
C {devices/lab_pin.sym} 580 1290 0 1 {name=l169 sig_type=std_logic lab=0}
C {devices/capa.sym} 720 1300 0 0 {name=CO14 value=20f footprint=1206 device=capacitor m=1}
N 720 1270 720 1250 {lab=o14}
C {devices/lab_pin.sym} 720 1250 0 0 {name=l170 sig_type=std_logic lab=o14}
N 720 1330 720 1350 {lab=0}
C {devices/lab_pin.sym} 720 1350 0 0 {name=l171 sig_type=std_logic lab=0}
C {rc_cal.sym} 980 1300 0 0 {name=XC15 }
N 880 1250 860 1250 {lab=en}
C {devices/lab_pin.sym} 860 1250 0 0 {name=l172 sig_type=std_logic lab=en}
N 880 1270 860 1270 {lab=ck}
C {devices/lab_pin.sym} 860 1270 0 0 {name=l173 sig_type=std_logic lab=ck}
N 880 1290 860 1290 {lab=vdd}
C {devices/lab_pin.sym} 860 1290 0 0 {name=l174 sig_type=std_logic lab=vdd}
N 880 1310 860 1310 {lab=vdd}
C {devices/lab_pin.sym} 860 1310 0 0 {name=l175 sig_type=std_logic lab=vdd}
N 880 1330 860 1330 {lab=vdd}
C {devices/lab_pin.sym} 860 1330 0 0 {name=l176 sig_type=std_logic lab=vdd}
N 880 1350 860 1350 {lab=vdd}
C {devices/lab_pin.sym} 860 1350 0 0 {name=l177 sig_type=std_logic lab=vdd}
N 1080 1250 1100 1250 {lab=o15}
C {devices/lab_pin.sym} 1100 1250 0 1 {name=l178 sig_type=std_logic lab=o15}
N 1080 1270 1100 1270 {lab=vdd}
C {devices/lab_pin.sym} 1100 1270 0 1 {name=l179 sig_type=std_logic lab=vdd}
N 1080 1290 1100 1290 {lab=0}
C {devices/lab_pin.sym} 1100 1290 0 1 {name=l180 sig_type=std_logic lab=0}
C {devices/capa.sym} 1240 1300 0 0 {name=CO15 value=20f footprint=1206 device=capacitor m=1}
N 1240 1270 1240 1250 {lab=o15}
C {devices/lab_pin.sym} 1240 1250 0 0 {name=l181 sig_type=std_logic lab=o15}
N 1240 1330 1240 1350 {lab=0}
C {devices/lab_pin.sym} 1240 1350 0 0 {name=l182 sig_type=std_logic lab=0}
C {devices/code_shown.sym} 1860 300 0 0 {name=MODELS format="tcleval( @value )" only_toplevel=true value=".include $::180MCU_MODELS/design.ngspice
.lib $::180MCU_MODELS/sm141064.ngspice typical
.lib $::180MCU_MODELS/sm141064.ngspice res_typical
.lib $::180MCU_MODELS/sm141064.ngspice mimcap_typical"}
C {devices/code_shown.sym} 1860 700 0 0 {name=SIM only_toplevel=true value=".control
set num_threads=1
tran 0.1n 518.8n
meas tran x0 find v(xc0.x) at=508.7586n
meas tran x1 find v(xc1.x) at=508.7586n
meas tran x2 find v(xc2.x) at=508.7586n
meas tran x3 find v(xc3.x) at=508.7586n
meas tran x4 find v(xc4.x) at=508.7586n
meas tran x5 find v(xc5.x) at=508.7586n
meas tran x6 find v(xc6.x) at=508.7586n
meas tran x7 find v(xc7.x) at=508.7586n
meas tran x8 find v(xc8.x) at=508.7586n
meas tran x9 find v(xc9.x) at=508.7586n
meas tran x10 find v(xc10.x) at=508.7586n
meas tran x11 find v(xc11.x) at=508.7586n
meas tran x12 find v(xc12.x) at=508.7586n
meas tran x13 find v(xc13.x) at=508.7586n
meas tran x14 find v(xc14.x) at=508.7586n
meas tran x15 find v(xc15.x) at=508.7586n
meas tran q0 find v(o0) at=516.7586n
meas tran q1 find v(o1) at=516.7586n
meas tran q2 find v(o2) at=516.7586n
meas tran q3 find v(o3) at=516.7586n
meas tran q4 find v(o4) at=516.7586n
meas tran q5 find v(o5) at=516.7586n
meas tran q6 find v(o6) at=516.7586n
meas tran q7 find v(o7) at=516.7586n
meas tran q8 find v(o8) at=516.7586n
meas tran q9 find v(o9) at=516.7586n
meas tran q10 find v(o10) at=516.7586n
meas tran q11 find v(o11) at=516.7586n
meas tran q12 find v(o12) at=516.7586n
meas tran q13 find v(o13) at=516.7586n
meas tran q14 find v(o14) at=516.7586n
meas tran q15 find v(o15) at=516.7586n
meas tran vth find v(xc0.vth) at=508.7586n
.endc"}
C {devices/title.sym} 160 1840 0 0 {name=l_title author="GNSS AFE / GF180MCU"}

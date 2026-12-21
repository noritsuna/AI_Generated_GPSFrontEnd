v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {tb_vgac: gain of single IF stages, v1 and v2 bias} 100 80 0 0 0.6 0.6 {}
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
C {bias_if.sym} 720 300 0 0 {name=XBIF }
N 620 270 600 270 {lab=pb}
C {devices/lab_pin.sym} 600 270 0 0 {name=l7 sig_type=std_logic lab=pb}
N 820 270 840 270 {lab=nbif}
C {devices/lab_pin.sym} 840 270 0 1 {name=l8 sig_type=std_logic lab=nbif}
N 820 290 840 290 {lab=pbif}
C {devices/lab_pin.sym} 840 290 0 1 {name=l9 sig_type=std_logic lab=pbif}
N 820 310 840 310 {lab=vdd}
C {devices/lab_pin.sym} 840 310 0 1 {name=l10 sig_type=std_logic lab=vdd}
N 820 330 840 330 {lab=0}
C {devices/lab_pin.sym} 840 330 0 1 {name=l11 sig_type=std_logic lab=0}
C {bias_vga.sym} 980 300 0 0 {name=XBV }
N 880 270 860 270 {lab=nb}
C {devices/lab_pin.sym} 860 270 0 0 {name=l12 sig_type=std_logic lab=nb}
N 1080 270 1100 270 {lab=nbv}
C {devices/lab_pin.sym} 1100 270 0 1 {name=l13 sig_type=std_logic lab=nbv}
N 1080 290 1100 290 {lab=pcm}
C {devices/lab_pin.sym} 1100 290 0 1 {name=l14 sig_type=std_logic lab=pcm}
N 1080 310 1100 310 {lab=vdd}
C {devices/lab_pin.sym} 1100 310 0 1 {name=l15 sig_type=std_logic lab=vdd}
N 1080 330 1100 330 {lab=0}
C {devices/lab_pin.sym} 1100 330 0 1 {name=l16 sig_type=std_logic lab=0}
C {devices/vsource.sym} 1240 300 0 0 {name=VIP value="dc 1.2 ac 0.5" savecurrent=false}
N 1240 270 1240 250 {lab=ip}
C {devices/lab_pin.sym} 1240 250 0 0 {name=l17 sig_type=std_logic lab=ip}
N 1240 330 1240 350 {lab=0}
C {devices/lab_pin.sym} 1240 350 0 0 {name=l18 sig_type=std_logic lab=0}
C {devices/vsource.sym} 1500 300 0 0 {name=VIN value="dc 1.2 ac 0.5 180" savecurrent=false}
N 1500 270 1500 250 {lab=in}
C {devices/lab_pin.sym} 1500 250 0 0 {name=l19 sig_type=std_logic lab=in}
N 1500 330 1500 350 {lab=0}
C {devices/lab_pin.sym} 1500 350 0 0 {name=l20 sig_type=std_logic lab=0}
C {vga.sym} 200 500 0 0 {name=XA0 }
N 100 460 80 460 {lab=ip}
C {devices/lab_pin.sym} 80 460 0 0 {name=l21 sig_type=std_logic lab=ip}
N 100 480 80 480 {lab=in}
C {devices/lab_pin.sym} 80 480 0 0 {name=l22 sig_type=std_logic lab=in}
N 100 500 80 500 {lab=0}
C {devices/lab_pin.sym} 80 500 0 0 {name=l23 sig_type=std_logic lab=0}
N 100 520 80 520 {lab=0}
C {devices/lab_pin.sym} 80 520 0 0 {name=l24 sig_type=std_logic lab=0}
N 100 540 80 540 {lab=nbif}
C {devices/lab_pin.sym} 80 540 0 0 {name=l25 sig_type=std_logic lab=nbif}
N 300 460 320 460 {lab=a0p}
C {devices/lab_pin.sym} 320 460 0 1 {name=l26 sig_type=std_logic lab=a0p}
N 300 480 320 480 {lab=a0n}
C {devices/lab_pin.sym} 320 480 0 1 {name=l27 sig_type=std_logic lab=a0n}
N 300 500 320 500 {lab=vdd}
C {devices/lab_pin.sym} 320 500 0 1 {name=l28 sig_type=std_logic lab=vdd}
N 300 520 320 520 {lab=0}
C {devices/lab_pin.sym} 320 520 0 1 {name=l29 sig_type=std_logic lab=0}
C {vga.sym} 460 500 0 0 {name=XA1 }
N 360 460 340 460 {lab=ip}
C {devices/lab_pin.sym} 340 460 0 0 {name=l30 sig_type=std_logic lab=ip}
N 360 480 340 480 {lab=in}
C {devices/lab_pin.sym} 340 480 0 0 {name=l31 sig_type=std_logic lab=in}
N 360 500 340 500 {lab=vdd}
C {devices/lab_pin.sym} 340 500 0 0 {name=l32 sig_type=std_logic lab=vdd}
N 360 520 340 520 {lab=0}
C {devices/lab_pin.sym} 340 520 0 0 {name=l33 sig_type=std_logic lab=0}
N 360 540 340 540 {lab=nbif}
C {devices/lab_pin.sym} 340 540 0 0 {name=l34 sig_type=std_logic lab=nbif}
N 560 460 580 460 {lab=a1p}
C {devices/lab_pin.sym} 580 460 0 1 {name=l35 sig_type=std_logic lab=a1p}
N 560 480 580 480 {lab=a1n}
C {devices/lab_pin.sym} 580 480 0 1 {name=l36 sig_type=std_logic lab=a1n}
N 560 500 580 500 {lab=vdd}
C {devices/lab_pin.sym} 580 500 0 1 {name=l37 sig_type=std_logic lab=vdd}
N 560 520 580 520 {lab=0}
C {devices/lab_pin.sym} 580 520 0 1 {name=l38 sig_type=std_logic lab=0}
C {vga.sym} 720 500 0 0 {name=XA2 }
N 620 460 600 460 {lab=ip}
C {devices/lab_pin.sym} 600 460 0 0 {name=l39 sig_type=std_logic lab=ip}
N 620 480 600 480 {lab=in}
C {devices/lab_pin.sym} 600 480 0 0 {name=l40 sig_type=std_logic lab=in}
N 620 500 600 500 {lab=0}
C {devices/lab_pin.sym} 600 500 0 0 {name=l41 sig_type=std_logic lab=0}
N 620 520 600 520 {lab=vdd}
C {devices/lab_pin.sym} 600 520 0 0 {name=l42 sig_type=std_logic lab=vdd}
N 620 540 600 540 {lab=nbif}
C {devices/lab_pin.sym} 600 540 0 0 {name=l43 sig_type=std_logic lab=nbif}
N 820 460 840 460 {lab=a2p}
C {devices/lab_pin.sym} 840 460 0 1 {name=l44 sig_type=std_logic lab=a2p}
N 820 480 840 480 {lab=a2n}
C {devices/lab_pin.sym} 840 480 0 1 {name=l45 sig_type=std_logic lab=a2n}
N 820 500 840 500 {lab=vdd}
C {devices/lab_pin.sym} 840 500 0 1 {name=l46 sig_type=std_logic lab=vdd}
N 820 520 840 520 {lab=0}
C {devices/lab_pin.sym} 840 520 0 1 {name=l47 sig_type=std_logic lab=0}
C {vga.sym} 980 500 0 0 {name=XA3 }
N 880 460 860 460 {lab=ip}
C {devices/lab_pin.sym} 860 460 0 0 {name=l48 sig_type=std_logic lab=ip}
N 880 480 860 480 {lab=in}
C {devices/lab_pin.sym} 860 480 0 0 {name=l49 sig_type=std_logic lab=in}
N 880 500 860 500 {lab=vdd}
C {devices/lab_pin.sym} 860 500 0 0 {name=l50 sig_type=std_logic lab=vdd}
N 880 520 860 520 {lab=vdd}
C {devices/lab_pin.sym} 860 520 0 0 {name=l51 sig_type=std_logic lab=vdd}
N 880 540 860 540 {lab=nbif}
C {devices/lab_pin.sym} 860 540 0 0 {name=l52 sig_type=std_logic lab=nbif}
N 1080 460 1100 460 {lab=a3p}
C {devices/lab_pin.sym} 1100 460 0 1 {name=l53 sig_type=std_logic lab=a3p}
N 1080 480 1100 480 {lab=a3n}
C {devices/lab_pin.sym} 1100 480 0 1 {name=l54 sig_type=std_logic lab=a3n}
N 1080 500 1100 500 {lab=vdd}
C {devices/lab_pin.sym} 1100 500 0 1 {name=l55 sig_type=std_logic lab=vdd}
N 1080 520 1100 520 {lab=0}
C {devices/lab_pin.sym} 1100 520 0 1 {name=l56 sig_type=std_logic lab=0}
C {vga_fix.sym} 1240 500 0 0 {name=XAF }
N 1140 470 1120 470 {lab=ip}
C {devices/lab_pin.sym} 1120 470 0 0 {name=l57 sig_type=std_logic lab=ip}
N 1140 490 1120 490 {lab=in}
C {devices/lab_pin.sym} 1120 490 0 0 {name=l58 sig_type=std_logic lab=in}
N 1140 510 1120 510 {lab=nbif}
C {devices/lab_pin.sym} 1120 510 0 0 {name=l59 sig_type=std_logic lab=nbif}
N 1340 470 1360 470 {lab=afp}
C {devices/lab_pin.sym} 1360 470 0 1 {name=l60 sig_type=std_logic lab=afp}
N 1340 490 1360 490 {lab=afn}
C {devices/lab_pin.sym} 1360 490 0 1 {name=l61 sig_type=std_logic lab=afn}
N 1340 510 1360 510 {lab=vdd}
C {devices/lab_pin.sym} 1360 510 0 1 {name=l62 sig_type=std_logic lab=vdd}
N 1340 530 1360 530 {lab=0}
C {devices/lab_pin.sym} 1360 530 0 1 {name=l63 sig_type=std_logic lab=0}
C {vgab.sym} 1500 500 0 0 {name=XAB0 }
N 1400 460 1380 460 {lab=ip}
C {devices/lab_pin.sym} 1380 460 0 0 {name=l64 sig_type=std_logic lab=ip}
N 1400 480 1380 480 {lab=in}
C {devices/lab_pin.sym} 1380 480 0 0 {name=l65 sig_type=std_logic lab=in}
N 1400 500 1380 500 {lab=0}
C {devices/lab_pin.sym} 1380 500 0 0 {name=l66 sig_type=std_logic lab=0}
N 1400 520 1380 520 {lab=0}
C {devices/lab_pin.sym} 1380 520 0 0 {name=l67 sig_type=std_logic lab=0}
N 1400 540 1380 540 {lab=nbv}
C {devices/lab_pin.sym} 1380 540 0 0 {name=l68 sig_type=std_logic lab=nbv}
N 1600 460 1620 460 {lab=ab0p}
C {devices/lab_pin.sym} 1620 460 0 1 {name=l69 sig_type=std_logic lab=ab0p}
N 1600 480 1620 480 {lab=ab0n}
C {devices/lab_pin.sym} 1620 480 0 1 {name=l70 sig_type=std_logic lab=ab0n}
N 1600 500 1620 500 {lab=vdd}
C {devices/lab_pin.sym} 1620 500 0 1 {name=l71 sig_type=std_logic lab=vdd}
N 1600 520 1620 520 {lab=0}
C {devices/lab_pin.sym} 1620 520 0 1 {name=l72 sig_type=std_logic lab=0}
C {vgab.sym} 200 700 0 0 {name=XAB1 }
N 100 660 80 660 {lab=ip}
C {devices/lab_pin.sym} 80 660 0 0 {name=l73 sig_type=std_logic lab=ip}
N 100 680 80 680 {lab=in}
C {devices/lab_pin.sym} 80 680 0 0 {name=l74 sig_type=std_logic lab=in}
N 100 700 80 700 {lab=vdd}
C {devices/lab_pin.sym} 80 700 0 0 {name=l75 sig_type=std_logic lab=vdd}
N 100 720 80 720 {lab=0}
C {devices/lab_pin.sym} 80 720 0 0 {name=l76 sig_type=std_logic lab=0}
N 100 740 80 740 {lab=nbv}
C {devices/lab_pin.sym} 80 740 0 0 {name=l77 sig_type=std_logic lab=nbv}
N 300 660 320 660 {lab=ab1p}
C {devices/lab_pin.sym} 320 660 0 1 {name=l78 sig_type=std_logic lab=ab1p}
N 300 680 320 680 {lab=ab1n}
C {devices/lab_pin.sym} 320 680 0 1 {name=l79 sig_type=std_logic lab=ab1n}
N 300 700 320 700 {lab=vdd}
C {devices/lab_pin.sym} 320 700 0 1 {name=l80 sig_type=std_logic lab=vdd}
N 300 720 320 720 {lab=0}
C {devices/lab_pin.sym} 320 720 0 1 {name=l81 sig_type=std_logic lab=0}
C {vgab.sym} 460 700 0 0 {name=XAB2 }
N 360 660 340 660 {lab=ip}
C {devices/lab_pin.sym} 340 660 0 0 {name=l82 sig_type=std_logic lab=ip}
N 360 680 340 680 {lab=in}
C {devices/lab_pin.sym} 340 680 0 0 {name=l83 sig_type=std_logic lab=in}
N 360 700 340 700 {lab=0}
C {devices/lab_pin.sym} 340 700 0 0 {name=l84 sig_type=std_logic lab=0}
N 360 720 340 720 {lab=vdd}
C {devices/lab_pin.sym} 340 720 0 0 {name=l85 sig_type=std_logic lab=vdd}
N 360 740 340 740 {lab=nbv}
C {devices/lab_pin.sym} 340 740 0 0 {name=l86 sig_type=std_logic lab=nbv}
N 560 660 580 660 {lab=ab2p}
C {devices/lab_pin.sym} 580 660 0 1 {name=l87 sig_type=std_logic lab=ab2p}
N 560 680 580 680 {lab=ab2n}
C {devices/lab_pin.sym} 580 680 0 1 {name=l88 sig_type=std_logic lab=ab2n}
N 560 700 580 700 {lab=vdd}
C {devices/lab_pin.sym} 580 700 0 1 {name=l89 sig_type=std_logic lab=vdd}
N 560 720 580 720 {lab=0}
C {devices/lab_pin.sym} 580 720 0 1 {name=l90 sig_type=std_logic lab=0}
C {vgab.sym} 720 700 0 0 {name=XAB3 }
N 620 660 600 660 {lab=ip}
C {devices/lab_pin.sym} 600 660 0 0 {name=l91 sig_type=std_logic lab=ip}
N 620 680 600 680 {lab=in}
C {devices/lab_pin.sym} 600 680 0 0 {name=l92 sig_type=std_logic lab=in}
N 620 700 600 700 {lab=vdd}
C {devices/lab_pin.sym} 600 700 0 0 {name=l93 sig_type=std_logic lab=vdd}
N 620 720 600 720 {lab=vdd}
C {devices/lab_pin.sym} 600 720 0 0 {name=l94 sig_type=std_logic lab=vdd}
N 620 740 600 740 {lab=nbv}
C {devices/lab_pin.sym} 600 740 0 0 {name=l95 sig_type=std_logic lab=nbv}
N 820 660 840 660 {lab=ab3p}
C {devices/lab_pin.sym} 840 660 0 1 {name=l96 sig_type=std_logic lab=ab3p}
N 820 680 840 680 {lab=ab3n}
C {devices/lab_pin.sym} 840 680 0 1 {name=l97 sig_type=std_logic lab=ab3n}
N 820 700 840 700 {lab=vdd}
C {devices/lab_pin.sym} 840 700 0 1 {name=l98 sig_type=std_logic lab=vdd}
N 820 720 840 720 {lab=0}
C {devices/lab_pin.sym} 840 720 0 1 {name=l99 sig_type=std_logic lab=0}
C {vgab_fix.sym} 980 700 0 0 {name=XABF }
N 880 670 860 670 {lab=ip}
C {devices/lab_pin.sym} 860 670 0 0 {name=l100 sig_type=std_logic lab=ip}
N 880 690 860 690 {lab=in}
C {devices/lab_pin.sym} 860 690 0 0 {name=l101 sig_type=std_logic lab=in}
N 880 710 860 710 {lab=nbv}
C {devices/lab_pin.sym} 860 710 0 0 {name=l102 sig_type=std_logic lab=nbv}
N 1080 670 1100 670 {lab=abfp}
C {devices/lab_pin.sym} 1100 670 0 1 {name=l103 sig_type=std_logic lab=abfp}
N 1080 690 1100 690 {lab=abfn}
C {devices/lab_pin.sym} 1100 690 0 1 {name=l104 sig_type=std_logic lab=abfn}
N 1080 710 1100 710 {lab=vdd}
C {devices/lab_pin.sym} 1100 710 0 1 {name=l105 sig_type=std_logic lab=vdd}
N 1080 730 1100 730 {lab=0}
C {devices/lab_pin.sym} 1100 730 0 1 {name=l106 sig_type=std_logic lab=0}
C {vgac.sym} 1240 700 0 0 {name=XAC0 }
N 1140 650 1120 650 {lab=ip}
C {devices/lab_pin.sym} 1120 650 0 0 {name=l107 sig_type=std_logic lab=ip}
N 1140 670 1120 670 {lab=in}
C {devices/lab_pin.sym} 1120 670 0 0 {name=l108 sig_type=std_logic lab=in}
N 1140 690 1120 690 {lab=0}
C {devices/lab_pin.sym} 1120 690 0 0 {name=l109 sig_type=std_logic lab=0}
N 1140 710 1120 710 {lab=0}
C {devices/lab_pin.sym} 1120 710 0 0 {name=l110 sig_type=std_logic lab=0}
N 1140 730 1120 730 {lab=nbv}
C {devices/lab_pin.sym} 1120 730 0 0 {name=l111 sig_type=std_logic lab=nbv}
N 1140 750 1120 750 {lab=pcm}
C {devices/lab_pin.sym} 1120 750 0 0 {name=l112 sig_type=std_logic lab=pcm}
N 1340 650 1360 650 {lab=ac0p}
C {devices/lab_pin.sym} 1360 650 0 1 {name=l113 sig_type=std_logic lab=ac0p}
N 1340 670 1360 670 {lab=ac0n}
C {devices/lab_pin.sym} 1360 670 0 1 {name=l114 sig_type=std_logic lab=ac0n}
N 1340 690 1360 690 {lab=vdd}
C {devices/lab_pin.sym} 1360 690 0 1 {name=l115 sig_type=std_logic lab=vdd}
N 1340 710 1360 710 {lab=0}
C {devices/lab_pin.sym} 1360 710 0 1 {name=l116 sig_type=std_logic lab=0}
C {vgac.sym} 1500 700 0 0 {name=XAC1 }
N 1400 650 1380 650 {lab=ip}
C {devices/lab_pin.sym} 1380 650 0 0 {name=l117 sig_type=std_logic lab=ip}
N 1400 670 1380 670 {lab=in}
C {devices/lab_pin.sym} 1380 670 0 0 {name=l118 sig_type=std_logic lab=in}
N 1400 690 1380 690 {lab=vdd}
C {devices/lab_pin.sym} 1380 690 0 0 {name=l119 sig_type=std_logic lab=vdd}
N 1400 710 1380 710 {lab=0}
C {devices/lab_pin.sym} 1380 710 0 0 {name=l120 sig_type=std_logic lab=0}
N 1400 730 1380 730 {lab=nbv}
C {devices/lab_pin.sym} 1380 730 0 0 {name=l121 sig_type=std_logic lab=nbv}
N 1400 750 1380 750 {lab=pcm}
C {devices/lab_pin.sym} 1380 750 0 0 {name=l122 sig_type=std_logic lab=pcm}
N 1600 650 1620 650 {lab=ac1p}
C {devices/lab_pin.sym} 1620 650 0 1 {name=l123 sig_type=std_logic lab=ac1p}
N 1600 670 1620 670 {lab=ac1n}
C {devices/lab_pin.sym} 1620 670 0 1 {name=l124 sig_type=std_logic lab=ac1n}
N 1600 690 1620 690 {lab=vdd}
C {devices/lab_pin.sym} 1620 690 0 1 {name=l125 sig_type=std_logic lab=vdd}
N 1600 710 1620 710 {lab=0}
C {devices/lab_pin.sym} 1620 710 0 1 {name=l126 sig_type=std_logic lab=0}
C {vgac.sym} 200 900 0 0 {name=XAC2 }
N 100 850 80 850 {lab=ip}
C {devices/lab_pin.sym} 80 850 0 0 {name=l127 sig_type=std_logic lab=ip}
N 100 870 80 870 {lab=in}
C {devices/lab_pin.sym} 80 870 0 0 {name=l128 sig_type=std_logic lab=in}
N 100 890 80 890 {lab=0}
C {devices/lab_pin.sym} 80 890 0 0 {name=l129 sig_type=std_logic lab=0}
N 100 910 80 910 {lab=vdd}
C {devices/lab_pin.sym} 80 910 0 0 {name=l130 sig_type=std_logic lab=vdd}
N 100 930 80 930 {lab=nbv}
C {devices/lab_pin.sym} 80 930 0 0 {name=l131 sig_type=std_logic lab=nbv}
N 100 950 80 950 {lab=pcm}
C {devices/lab_pin.sym} 80 950 0 0 {name=l132 sig_type=std_logic lab=pcm}
N 300 850 320 850 {lab=ac2p}
C {devices/lab_pin.sym} 320 850 0 1 {name=l133 sig_type=std_logic lab=ac2p}
N 300 870 320 870 {lab=ac2n}
C {devices/lab_pin.sym} 320 870 0 1 {name=l134 sig_type=std_logic lab=ac2n}
N 300 890 320 890 {lab=vdd}
C {devices/lab_pin.sym} 320 890 0 1 {name=l135 sig_type=std_logic lab=vdd}
N 300 910 320 910 {lab=0}
C {devices/lab_pin.sym} 320 910 0 1 {name=l136 sig_type=std_logic lab=0}
C {vgac.sym} 460 900 0 0 {name=XAC3 }
N 360 850 340 850 {lab=ip}
C {devices/lab_pin.sym} 340 850 0 0 {name=l137 sig_type=std_logic lab=ip}
N 360 870 340 870 {lab=in}
C {devices/lab_pin.sym} 340 870 0 0 {name=l138 sig_type=std_logic lab=in}
N 360 890 340 890 {lab=vdd}
C {devices/lab_pin.sym} 340 890 0 0 {name=l139 sig_type=std_logic lab=vdd}
N 360 910 340 910 {lab=vdd}
C {devices/lab_pin.sym} 340 910 0 0 {name=l140 sig_type=std_logic lab=vdd}
N 360 930 340 930 {lab=nbv}
C {devices/lab_pin.sym} 340 930 0 0 {name=l141 sig_type=std_logic lab=nbv}
N 360 950 340 950 {lab=pcm}
C {devices/lab_pin.sym} 340 950 0 0 {name=l142 sig_type=std_logic lab=pcm}
N 560 850 580 850 {lab=ac3p}
C {devices/lab_pin.sym} 580 850 0 1 {name=l143 sig_type=std_logic lab=ac3p}
N 560 870 580 870 {lab=ac3n}
C {devices/lab_pin.sym} 580 870 0 1 {name=l144 sig_type=std_logic lab=ac3n}
N 560 890 580 890 {lab=vdd}
C {devices/lab_pin.sym} 580 890 0 1 {name=l145 sig_type=std_logic lab=vdd}
N 560 910 580 910 {lab=0}
C {devices/lab_pin.sym} 580 910 0 1 {name=l146 sig_type=std_logic lab=0}
C {vgac_fix.sym} 720 900 0 0 {name=XACF }
N 620 870 600 870 {lab=ip}
C {devices/lab_pin.sym} 600 870 0 0 {name=l147 sig_type=std_logic lab=ip}
N 620 890 600 890 {lab=in}
C {devices/lab_pin.sym} 600 890 0 0 {name=l148 sig_type=std_logic lab=in}
N 620 910 600 910 {lab=nbv}
C {devices/lab_pin.sym} 600 910 0 0 {name=l149 sig_type=std_logic lab=nbv}
N 620 930 600 930 {lab=pcm}
C {devices/lab_pin.sym} 600 930 0 0 {name=l150 sig_type=std_logic lab=pcm}
N 820 870 840 870 {lab=acfp}
C {devices/lab_pin.sym} 840 870 0 1 {name=l151 sig_type=std_logic lab=acfp}
N 820 890 840 890 {lab=acfn}
C {devices/lab_pin.sym} 840 890 0 1 {name=l152 sig_type=std_logic lab=acfn}
N 820 910 840 910 {lab=vdd}
C {devices/lab_pin.sym} 840 910 0 1 {name=l153 sig_type=std_logic lab=vdd}
N 820 930 840 930 {lab=0}
C {devices/lab_pin.sym} 840 930 0 1 {name=l154 sig_type=std_logic lab=0}
C {vga_fix.sym} 980 900 0 0 {name=XLA0 }
N 880 870 860 870 {lab=a0p}
C {devices/lab_pin.sym} 860 870 0 0 {name=l155 sig_type=std_logic lab=a0p}
N 880 890 860 890 {lab=a0n}
C {devices/lab_pin.sym} 860 890 0 0 {name=l156 sig_type=std_logic lab=a0n}
N 880 910 860 910 {lab=nbif}
C {devices/lab_pin.sym} 860 910 0 0 {name=l157 sig_type=std_logic lab=nbif}
N 1080 870 1100 870 {lab=la0p}
C {devices/lab_pin.sym} 1100 870 0 1 {name=l158 sig_type=std_logic lab=la0p}
N 1080 890 1100 890 {lab=la0n}
C {devices/lab_pin.sym} 1100 890 0 1 {name=l159 sig_type=std_logic lab=la0n}
N 1080 910 1100 910 {lab=vdd}
C {devices/lab_pin.sym} 1100 910 0 1 {name=l160 sig_type=std_logic lab=vdd}
N 1080 930 1100 930 {lab=0}
C {devices/lab_pin.sym} 1100 930 0 1 {name=l161 sig_type=std_logic lab=0}
C {vga_fix.sym} 1240 900 0 0 {name=XLA1 }
N 1140 870 1120 870 {lab=a1p}
C {devices/lab_pin.sym} 1120 870 0 0 {name=l162 sig_type=std_logic lab=a1p}
N 1140 890 1120 890 {lab=a1n}
C {devices/lab_pin.sym} 1120 890 0 0 {name=l163 sig_type=std_logic lab=a1n}
N 1140 910 1120 910 {lab=nbif}
C {devices/lab_pin.sym} 1120 910 0 0 {name=l164 sig_type=std_logic lab=nbif}
N 1340 870 1360 870 {lab=la1p}
C {devices/lab_pin.sym} 1360 870 0 1 {name=l165 sig_type=std_logic lab=la1p}
N 1340 890 1360 890 {lab=la1n}
C {devices/lab_pin.sym} 1360 890 0 1 {name=l166 sig_type=std_logic lab=la1n}
N 1340 910 1360 910 {lab=vdd}
C {devices/lab_pin.sym} 1360 910 0 1 {name=l167 sig_type=std_logic lab=vdd}
N 1340 930 1360 930 {lab=0}
C {devices/lab_pin.sym} 1360 930 0 1 {name=l168 sig_type=std_logic lab=0}
C {vga_fix.sym} 1500 900 0 0 {name=XLA2 }
N 1400 870 1380 870 {lab=a2p}
C {devices/lab_pin.sym} 1380 870 0 0 {name=l169 sig_type=std_logic lab=a2p}
N 1400 890 1380 890 {lab=a2n}
C {devices/lab_pin.sym} 1380 890 0 0 {name=l170 sig_type=std_logic lab=a2n}
N 1400 910 1380 910 {lab=nbif}
C {devices/lab_pin.sym} 1380 910 0 0 {name=l171 sig_type=std_logic lab=nbif}
N 1600 870 1620 870 {lab=la2p}
C {devices/lab_pin.sym} 1620 870 0 1 {name=l172 sig_type=std_logic lab=la2p}
N 1600 890 1620 890 {lab=la2n}
C {devices/lab_pin.sym} 1620 890 0 1 {name=l173 sig_type=std_logic lab=la2n}
N 1600 910 1620 910 {lab=vdd}
C {devices/lab_pin.sym} 1620 910 0 1 {name=l174 sig_type=std_logic lab=vdd}
N 1600 930 1620 930 {lab=0}
C {devices/lab_pin.sym} 1620 930 0 1 {name=l175 sig_type=std_logic lab=0}
C {vga_fix.sym} 200 1100 0 0 {name=XLA3 }
N 100 1070 80 1070 {lab=a3p}
C {devices/lab_pin.sym} 80 1070 0 0 {name=l176 sig_type=std_logic lab=a3p}
N 100 1090 80 1090 {lab=a3n}
C {devices/lab_pin.sym} 80 1090 0 0 {name=l177 sig_type=std_logic lab=a3n}
N 100 1110 80 1110 {lab=nbif}
C {devices/lab_pin.sym} 80 1110 0 0 {name=l178 sig_type=std_logic lab=nbif}
N 300 1070 320 1070 {lab=la3p}
C {devices/lab_pin.sym} 320 1070 0 1 {name=l179 sig_type=std_logic lab=la3p}
N 300 1090 320 1090 {lab=la3n}
C {devices/lab_pin.sym} 320 1090 0 1 {name=l180 sig_type=std_logic lab=la3n}
N 300 1110 320 1110 {lab=vdd}
C {devices/lab_pin.sym} 320 1110 0 1 {name=l181 sig_type=std_logic lab=vdd}
N 300 1130 320 1130 {lab=0}
C {devices/lab_pin.sym} 320 1130 0 1 {name=l182 sig_type=std_logic lab=0}
C {vga_fix.sym} 460 1100 0 0 {name=XLAF }
N 360 1070 340 1070 {lab=afp}
C {devices/lab_pin.sym} 340 1070 0 0 {name=l183 sig_type=std_logic lab=afp}
N 360 1090 340 1090 {lab=afn}
C {devices/lab_pin.sym} 340 1090 0 0 {name=l184 sig_type=std_logic lab=afn}
N 360 1110 340 1110 {lab=nbif}
C {devices/lab_pin.sym} 340 1110 0 0 {name=l185 sig_type=std_logic lab=nbif}
N 560 1070 580 1070 {lab=lafp}
C {devices/lab_pin.sym} 580 1070 0 1 {name=l186 sig_type=std_logic lab=lafp}
N 560 1090 580 1090 {lab=lafn}
C {devices/lab_pin.sym} 580 1090 0 1 {name=l187 sig_type=std_logic lab=lafn}
N 560 1110 580 1110 {lab=vdd}
C {devices/lab_pin.sym} 580 1110 0 1 {name=l188 sig_type=std_logic lab=vdd}
N 560 1130 580 1130 {lab=0}
C {devices/lab_pin.sym} 580 1130 0 1 {name=l189 sig_type=std_logic lab=0}
C {vga_fix.sym} 720 1100 0 0 {name=XLAB0 }
N 620 1070 600 1070 {lab=ab0p}
C {devices/lab_pin.sym} 600 1070 0 0 {name=l190 sig_type=std_logic lab=ab0p}
N 620 1090 600 1090 {lab=ab0n}
C {devices/lab_pin.sym} 600 1090 0 0 {name=l191 sig_type=std_logic lab=ab0n}
N 620 1110 600 1110 {lab=nbif}
C {devices/lab_pin.sym} 600 1110 0 0 {name=l192 sig_type=std_logic lab=nbif}
N 820 1070 840 1070 {lab=lab0p}
C {devices/lab_pin.sym} 840 1070 0 1 {name=l193 sig_type=std_logic lab=lab0p}
N 820 1090 840 1090 {lab=lab0n}
C {devices/lab_pin.sym} 840 1090 0 1 {name=l194 sig_type=std_logic lab=lab0n}
N 820 1110 840 1110 {lab=vdd}
C {devices/lab_pin.sym} 840 1110 0 1 {name=l195 sig_type=std_logic lab=vdd}
N 820 1130 840 1130 {lab=0}
C {devices/lab_pin.sym} 840 1130 0 1 {name=l196 sig_type=std_logic lab=0}
C {vga_fix.sym} 980 1100 0 0 {name=XLAB1 }
N 880 1070 860 1070 {lab=ab1p}
C {devices/lab_pin.sym} 860 1070 0 0 {name=l197 sig_type=std_logic lab=ab1p}
N 880 1090 860 1090 {lab=ab1n}
C {devices/lab_pin.sym} 860 1090 0 0 {name=l198 sig_type=std_logic lab=ab1n}
N 880 1110 860 1110 {lab=nbif}
C {devices/lab_pin.sym} 860 1110 0 0 {name=l199 sig_type=std_logic lab=nbif}
N 1080 1070 1100 1070 {lab=lab1p}
C {devices/lab_pin.sym} 1100 1070 0 1 {name=l200 sig_type=std_logic lab=lab1p}
N 1080 1090 1100 1090 {lab=lab1n}
C {devices/lab_pin.sym} 1100 1090 0 1 {name=l201 sig_type=std_logic lab=lab1n}
N 1080 1110 1100 1110 {lab=vdd}
C {devices/lab_pin.sym} 1100 1110 0 1 {name=l202 sig_type=std_logic lab=vdd}
N 1080 1130 1100 1130 {lab=0}
C {devices/lab_pin.sym} 1100 1130 0 1 {name=l203 sig_type=std_logic lab=0}
C {vga_fix.sym} 1240 1100 0 0 {name=XLAB2 }
N 1140 1070 1120 1070 {lab=ab2p}
C {devices/lab_pin.sym} 1120 1070 0 0 {name=l204 sig_type=std_logic lab=ab2p}
N 1140 1090 1120 1090 {lab=ab2n}
C {devices/lab_pin.sym} 1120 1090 0 0 {name=l205 sig_type=std_logic lab=ab2n}
N 1140 1110 1120 1110 {lab=nbif}
C {devices/lab_pin.sym} 1120 1110 0 0 {name=l206 sig_type=std_logic lab=nbif}
N 1340 1070 1360 1070 {lab=lab2p}
C {devices/lab_pin.sym} 1360 1070 0 1 {name=l207 sig_type=std_logic lab=lab2p}
N 1340 1090 1360 1090 {lab=lab2n}
C {devices/lab_pin.sym} 1360 1090 0 1 {name=l208 sig_type=std_logic lab=lab2n}
N 1340 1110 1360 1110 {lab=vdd}
C {devices/lab_pin.sym} 1360 1110 0 1 {name=l209 sig_type=std_logic lab=vdd}
N 1340 1130 1360 1130 {lab=0}
C {devices/lab_pin.sym} 1360 1130 0 1 {name=l210 sig_type=std_logic lab=0}
C {vga_fix.sym} 1500 1100 0 0 {name=XLAB3 }
N 1400 1070 1380 1070 {lab=ab3p}
C {devices/lab_pin.sym} 1380 1070 0 0 {name=l211 sig_type=std_logic lab=ab3p}
N 1400 1090 1380 1090 {lab=ab3n}
C {devices/lab_pin.sym} 1380 1090 0 0 {name=l212 sig_type=std_logic lab=ab3n}
N 1400 1110 1380 1110 {lab=nbif}
C {devices/lab_pin.sym} 1380 1110 0 0 {name=l213 sig_type=std_logic lab=nbif}
N 1600 1070 1620 1070 {lab=lab3p}
C {devices/lab_pin.sym} 1620 1070 0 1 {name=l214 sig_type=std_logic lab=lab3p}
N 1600 1090 1620 1090 {lab=lab3n}
C {devices/lab_pin.sym} 1620 1090 0 1 {name=l215 sig_type=std_logic lab=lab3n}
N 1600 1110 1620 1110 {lab=vdd}
C {devices/lab_pin.sym} 1620 1110 0 1 {name=l216 sig_type=std_logic lab=vdd}
N 1600 1130 1620 1130 {lab=0}
C {devices/lab_pin.sym} 1620 1130 0 1 {name=l217 sig_type=std_logic lab=0}
C {vga_fix.sym} 200 1300 0 0 {name=XLABF }
N 100 1270 80 1270 {lab=abfp}
C {devices/lab_pin.sym} 80 1270 0 0 {name=l218 sig_type=std_logic lab=abfp}
N 100 1290 80 1290 {lab=abfn}
C {devices/lab_pin.sym} 80 1290 0 0 {name=l219 sig_type=std_logic lab=abfn}
N 100 1310 80 1310 {lab=nbif}
C {devices/lab_pin.sym} 80 1310 0 0 {name=l220 sig_type=std_logic lab=nbif}
N 300 1270 320 1270 {lab=labfp}
C {devices/lab_pin.sym} 320 1270 0 1 {name=l221 sig_type=std_logic lab=labfp}
N 300 1290 320 1290 {lab=labfn}
C {devices/lab_pin.sym} 320 1290 0 1 {name=l222 sig_type=std_logic lab=labfn}
N 300 1310 320 1310 {lab=vdd}
C {devices/lab_pin.sym} 320 1310 0 1 {name=l223 sig_type=std_logic lab=vdd}
N 300 1330 320 1330 {lab=0}
C {devices/lab_pin.sym} 320 1330 0 1 {name=l224 sig_type=std_logic lab=0}
C {vga_fix.sym} 460 1300 0 0 {name=XLAC0 }
N 360 1270 340 1270 {lab=ac0p}
C {devices/lab_pin.sym} 340 1270 0 0 {name=l225 sig_type=std_logic lab=ac0p}
N 360 1290 340 1290 {lab=ac0n}
C {devices/lab_pin.sym} 340 1290 0 0 {name=l226 sig_type=std_logic lab=ac0n}
N 360 1310 340 1310 {lab=nbif}
C {devices/lab_pin.sym} 340 1310 0 0 {name=l227 sig_type=std_logic lab=nbif}
N 560 1270 580 1270 {lab=lac0p}
C {devices/lab_pin.sym} 580 1270 0 1 {name=l228 sig_type=std_logic lab=lac0p}
N 560 1290 580 1290 {lab=lac0n}
C {devices/lab_pin.sym} 580 1290 0 1 {name=l229 sig_type=std_logic lab=lac0n}
N 560 1310 580 1310 {lab=vdd}
C {devices/lab_pin.sym} 580 1310 0 1 {name=l230 sig_type=std_logic lab=vdd}
N 560 1330 580 1330 {lab=0}
C {devices/lab_pin.sym} 580 1330 0 1 {name=l231 sig_type=std_logic lab=0}
C {vga_fix.sym} 720 1300 0 0 {name=XLAC1 }
N 620 1270 600 1270 {lab=ac1p}
C {devices/lab_pin.sym} 600 1270 0 0 {name=l232 sig_type=std_logic lab=ac1p}
N 620 1290 600 1290 {lab=ac1n}
C {devices/lab_pin.sym} 600 1290 0 0 {name=l233 sig_type=std_logic lab=ac1n}
N 620 1310 600 1310 {lab=nbif}
C {devices/lab_pin.sym} 600 1310 0 0 {name=l234 sig_type=std_logic lab=nbif}
N 820 1270 840 1270 {lab=lac1p}
C {devices/lab_pin.sym} 840 1270 0 1 {name=l235 sig_type=std_logic lab=lac1p}
N 820 1290 840 1290 {lab=lac1n}
C {devices/lab_pin.sym} 840 1290 0 1 {name=l236 sig_type=std_logic lab=lac1n}
N 820 1310 840 1310 {lab=vdd}
C {devices/lab_pin.sym} 840 1310 0 1 {name=l237 sig_type=std_logic lab=vdd}
N 820 1330 840 1330 {lab=0}
C {devices/lab_pin.sym} 840 1330 0 1 {name=l238 sig_type=std_logic lab=0}
C {vga_fix.sym} 980 1300 0 0 {name=XLAC2 }
N 880 1270 860 1270 {lab=ac2p}
C {devices/lab_pin.sym} 860 1270 0 0 {name=l239 sig_type=std_logic lab=ac2p}
N 880 1290 860 1290 {lab=ac2n}
C {devices/lab_pin.sym} 860 1290 0 0 {name=l240 sig_type=std_logic lab=ac2n}
N 880 1310 860 1310 {lab=nbif}
C {devices/lab_pin.sym} 860 1310 0 0 {name=l241 sig_type=std_logic lab=nbif}
N 1080 1270 1100 1270 {lab=lac2p}
C {devices/lab_pin.sym} 1100 1270 0 1 {name=l242 sig_type=std_logic lab=lac2p}
N 1080 1290 1100 1290 {lab=lac2n}
C {devices/lab_pin.sym} 1100 1290 0 1 {name=l243 sig_type=std_logic lab=lac2n}
N 1080 1310 1100 1310 {lab=vdd}
C {devices/lab_pin.sym} 1100 1310 0 1 {name=l244 sig_type=std_logic lab=vdd}
N 1080 1330 1100 1330 {lab=0}
C {devices/lab_pin.sym} 1100 1330 0 1 {name=l245 sig_type=std_logic lab=0}
C {vga_fix.sym} 1240 1300 0 0 {name=XLAC3 }
N 1140 1270 1120 1270 {lab=ac3p}
C {devices/lab_pin.sym} 1120 1270 0 0 {name=l246 sig_type=std_logic lab=ac3p}
N 1140 1290 1120 1290 {lab=ac3n}
C {devices/lab_pin.sym} 1120 1290 0 0 {name=l247 sig_type=std_logic lab=ac3n}
N 1140 1310 1120 1310 {lab=nbif}
C {devices/lab_pin.sym} 1120 1310 0 0 {name=l248 sig_type=std_logic lab=nbif}
N 1340 1270 1360 1270 {lab=lac3p}
C {devices/lab_pin.sym} 1360 1270 0 1 {name=l249 sig_type=std_logic lab=lac3p}
N 1340 1290 1360 1290 {lab=lac3n}
C {devices/lab_pin.sym} 1360 1290 0 1 {name=l250 sig_type=std_logic lab=lac3n}
N 1340 1310 1360 1310 {lab=vdd}
C {devices/lab_pin.sym} 1360 1310 0 1 {name=l251 sig_type=std_logic lab=vdd}
N 1340 1330 1360 1330 {lab=0}
C {devices/lab_pin.sym} 1360 1330 0 1 {name=l252 sig_type=std_logic lab=0}
C {vga_fix.sym} 1500 1300 0 0 {name=XLACF }
N 1400 1270 1380 1270 {lab=acfp}
C {devices/lab_pin.sym} 1380 1270 0 0 {name=l253 sig_type=std_logic lab=acfp}
N 1400 1290 1380 1290 {lab=acfn}
C {devices/lab_pin.sym} 1380 1290 0 0 {name=l254 sig_type=std_logic lab=acfn}
N 1400 1310 1380 1310 {lab=nbif}
C {devices/lab_pin.sym} 1380 1310 0 0 {name=l255 sig_type=std_logic lab=nbif}
N 1600 1270 1620 1270 {lab=lacfp}
C {devices/lab_pin.sym} 1620 1270 0 1 {name=l256 sig_type=std_logic lab=lacfp}
N 1600 1290 1620 1290 {lab=lacfn}
C {devices/lab_pin.sym} 1620 1290 0 1 {name=l257 sig_type=std_logic lab=lacfn}
N 1600 1310 1620 1310 {lab=vdd}
C {devices/lab_pin.sym} 1620 1310 0 1 {name=l258 sig_type=std_logic lab=vdd}
N 1600 1330 1620 1330 {lab=0}
C {devices/lab_pin.sym} 1620 1330 0 1 {name=l259 sig_type=std_logic lab=0}
C {devices/vsource.sym} 200 1500 0 0 {name=VRL value="0.1" savecurrent=false}
N 200 1470 200 1450 {lab=xrl}
C {devices/lab_pin.sym} 200 1450 0 0 {name=l260 sig_type=std_logic lab=xrl}
N 200 1530 200 1550 {lab=0}
C {devices/lab_pin.sym} 200 1550 0 0 {name=l261 sig_type=std_logic lab=0}
C {symbols/ppolyf_u_1k.sym} 460 1500 0 0 {name=RRL W=2u L=4.23u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 1530 460 1550 {lab=0}
C {devices/lab_pin.sym} 460 1550 0 0 {name=l262 sig_type=std_logic lab=0}
N 460 1470 460 1450 {lab=xrl}
C {devices/lab_pin.sym} 460 1450 0 0 {name=l263 sig_type=std_logic lab=xrl}
N 440 1500 420 1500 {lab=VSS}
C {devices/lab_pin.sym} 420 1500 0 0 {name=l264 sig_type=std_logic lab=VSS}
C {devices/vsource.sym} 720 1500 0 0 {name=VRD0 value="0.1" savecurrent=false}
N 720 1470 720 1450 {lab=xrd0}
C {devices/lab_pin.sym} 720 1450 0 0 {name=l265 sig_type=std_logic lab=xrd0}
N 720 1530 720 1550 {lab=0}
C {devices/lab_pin.sym} 720 1550 0 0 {name=l266 sig_type=std_logic lab=0}
C {symbols/ppolyf_u_1k.sym} 980 1500 0 0 {name=RRD0 W=1u L=2u model=ppolyf_u_1k spiceprefix=X m=1}
N 980 1530 980 1550 {lab=0}
C {devices/lab_pin.sym} 980 1550 0 0 {name=l267 sig_type=std_logic lab=0}
N 980 1470 980 1450 {lab=xrd0}
C {devices/lab_pin.sym} 980 1450 0 0 {name=l268 sig_type=std_logic lab=xrd0}
N 960 1500 940 1500 {lab=VSS}
C {devices/lab_pin.sym} 940 1500 0 0 {name=l269 sig_type=std_logic lab=VSS}
C {devices/vsource.sym} 1240 1500 0 0 {name=VRDA value="0.1" savecurrent=false}
N 1240 1470 1240 1450 {lab=xrda}
C {devices/lab_pin.sym} 1240 1450 0 0 {name=l270 sig_type=std_logic lab=xrda}
N 1240 1530 1240 1550 {lab=0}
C {devices/lab_pin.sym} 1240 1550 0 0 {name=l271 sig_type=std_logic lab=0}
C {symbols/ppolyf_u_1k.sym} 1500 1500 0 0 {name=RRDA W=1u L=3u model=ppolyf_u_1k spiceprefix=X m=1}
N 1500 1530 1500 1550 {lab=0}
C {devices/lab_pin.sym} 1500 1550 0 0 {name=l272 sig_type=std_logic lab=0}
N 1500 1470 1500 1450 {lab=xrda}
C {devices/lab_pin.sym} 1500 1450 0 0 {name=l273 sig_type=std_logic lab=xrda}
N 1480 1500 1460 1500 {lab=VSS}
C {devices/lab_pin.sym} 1460 1500 0 0 {name=l274 sig_type=std_logic lab=VSS}
C {devices/vsource.sym} 200 1700 0 0 {name=VRDB value="0.1" savecurrent=false}
N 200 1670 200 1650 {lab=xrdb}
C {devices/lab_pin.sym} 200 1650 0 0 {name=l275 sig_type=std_logic lab=xrdb}
N 200 1730 200 1750 {lab=0}
C {devices/lab_pin.sym} 200 1750 0 0 {name=l276 sig_type=std_logic lab=0}
C {symbols/ppolyf_u_1k.sym} 460 1700 0 0 {name=RRDB W=2u L=1.8u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 1730 460 1750 {lab=0}
C {devices/lab_pin.sym} 460 1750 0 0 {name=l277 sig_type=std_logic lab=0}
N 460 1670 460 1650 {lab=xrdb}
C {devices/lab_pin.sym} 460 1650 0 0 {name=l278 sig_type=std_logic lab=xrdb}
N 440 1700 420 1700 {lab=VSS}
C {devices/lab_pin.sym} 420 1700 0 0 {name=l279 sig_type=std_logic lab=VSS}
C {devices/vsource.sym} 720 1700 0 0 {name=VRDF value="0.1" savecurrent=false}
N 720 1670 720 1650 {lab=xrdf}
C {devices/lab_pin.sym} 720 1650 0 0 {name=l280 sig_type=std_logic lab=xrdf}
N 720 1730 720 1750 {lab=0}
C {devices/lab_pin.sym} 720 1750 0 0 {name=l281 sig_type=std_logic lab=0}
C {symbols/ppolyf_u_1k.sym} 980 1700 0 0 {name=RRDF W=10.6u L=1u model=ppolyf_u_1k spiceprefix=X m=1}
N 980 1730 980 1750 {lab=0}
C {devices/lab_pin.sym} 980 1750 0 0 {name=l282 sig_type=std_logic lab=0}
N 980 1670 980 1650 {lab=xrdf}
C {devices/lab_pin.sym} 980 1650 0 0 {name=l283 sig_type=std_logic lab=xrdf}
N 960 1700 940 1700 {lab=VSS}
C {devices/lab_pin.sym} 940 1700 0 0 {name=l284 sig_type=std_logic lab=VSS}
C {devices/vsource.sym} 1240 1700 0 0 {name=VTNBIF value="0.6" savecurrent=false}
N 1240 1670 1240 1650 {lab=tnbif}
C {devices/lab_pin.sym} 1240 1650 0 0 {name=l285 sig_type=std_logic lab=tnbif}
N 1240 1730 1240 1750 {lab=0}
C {devices/lab_pin.sym} 1240 1750 0 0 {name=l286 sig_type=std_logic lab=0}
C {symbols/nfet_03v3.sym} 1500 1700 0 0 {name=MTNBIF L=2u W=40u nf=4 m=1 ad="'int((nf+1)/2) * W/nf * 0.18u'" pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'" as="'int((nf+2)/2) * W/nf * 0.18u'" ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'" nrd="'0.18u / W'" nrs="'0.18u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1520 1670 1520 1650 {lab=tnbif}
C {devices/lab_pin.sym} 1520 1650 0 0 {name=l287 sig_type=std_logic lab=tnbif}
N 1480 1700 1460 1700 {lab=nbif}
C {devices/lab_pin.sym} 1460 1700 0 0 {name=l288 sig_type=std_logic lab=nbif}
N 1520 1730 1520 1750 {lab=0}
C {devices/lab_pin.sym} 1520 1750 0 0 {name=l289 sig_type=std_logic lab=0}
N 1520 1700 1540 1700 {lab=0}
C {devices/lab_pin.sym} 1540 1700 0 1 {name=l290 sig_type=std_logic lab=0}
C {devices/vsource.sym} 200 1900 0 0 {name=VTNBV value="0.6" savecurrent=false}
N 200 1870 200 1850 {lab=tnbv}
C {devices/lab_pin.sym} 200 1850 0 0 {name=l291 sig_type=std_logic lab=tnbv}
N 200 1930 200 1950 {lab=0}
C {devices/lab_pin.sym} 200 1950 0 0 {name=l292 sig_type=std_logic lab=0}
C {symbols/nfet_03v3.sym} 460 1900 0 0 {name=MTNBV L=2u W=40u nf=4 m=1 ad="'int((nf+1)/2) * W/nf * 0.18u'" pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'" as="'int((nf+2)/2) * W/nf * 0.18u'" ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'" nrd="'0.18u / W'" nrs="'0.18u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 480 1870 480 1850 {lab=tnbv}
C {devices/lab_pin.sym} 480 1850 0 0 {name=l293 sig_type=std_logic lab=tnbv}
N 440 1900 420 1900 {lab=nbv}
C {devices/lab_pin.sym} 420 1900 0 0 {name=l294 sig_type=std_logic lab=nbv}
N 480 1930 480 1950 {lab=0}
C {devices/lab_pin.sym} 480 1950 0 0 {name=l295 sig_type=std_logic lab=0}
N 480 1900 500 1900 {lab=0}
C {devices/lab_pin.sym} 500 1900 0 1 {name=l296 sig_type=std_logic lab=0}
C {devices/code_shown.sym} 1860 300 0 0 {name=MODELS format="tcleval( @value )" only_toplevel=true value=".include $::180MCU_MODELS/design.ngspice
.lib $::180MCU_MODELS/sm141064.ngspice typical
.lib $::180MCU_MODELS/sm141064.ngspice res_typical
.lib $::180MCU_MODELS/sm141064.ngspice mimcap_typical"}
C {devices/code_shown.sym} 1860 700 0 0 {name=SIM only_toplevel=true value=".control
set num_threads=1
op
echo RES op nbif=$&v(nbif) nbv=$&v(nbv) pcm=$&v(pcm) st=$&v(xbv.st) s1=$&v(xac0.s1) o_ab0=$&v(ab0p) it1=$&i(VTNBIF) it2=$&i(VTNBV) o_a0=$&v(a0p) o_a1=$&v(a1p) o_a2=$&v(a2p) o_a3=$&v(a3p) o_af=$&v(afp) o_ab0=$&v(ab0p) o_ab1=$&v(ab1p) o_ab2=$&v(ab2p) o_ab3=$&v(ab3p) o_abf=$&v(abfp) o_ac0=$&v(ac0p) o_ac1=$&v(ac1p) o_ac2=$&v(ac2p) o_ac3=$&v(ac3p) o_acf=$&v(acfp) rl=$&i(VRL) rd0=$&i(VRD0) rda=$&i(VRDA) rdb=$&i(VRDB) rdf=$&i(VRDF)
ac lin 3 4.092e6 4.092e6
let g_a0 = vm(a0p,a0n)[0]
echo RES g_a0 $&g_a0
let g_a1 = vm(a1p,a1n)[0]
echo RES g_a1 $&g_a1
let g_a2 = vm(a2p,a2n)[0]
echo RES g_a2 $&g_a2
let g_a3 = vm(a3p,a3n)[0]
echo RES g_a3 $&g_a3
let g_af = vm(afp,afn)[0]
echo RES g_af $&g_af
let g_ab0 = vm(ab0p,ab0n)[0]
echo RES g_ab0 $&g_ab0
let g_ab1 = vm(ab1p,ab1n)[0]
echo RES g_ab1 $&g_ab1
let g_ab2 = vm(ab2p,ab2n)[0]
echo RES g_ab2 $&g_ab2
let g_ab3 = vm(ab3p,ab3n)[0]
echo RES g_ab3 $&g_ab3
let g_abf = vm(abfp,abfn)[0]
echo RES g_abf $&g_abf
let g_ac0 = vm(ac0p,ac0n)[0]
echo RES g_ac0 $&g_ac0
let g_ac1 = vm(ac1p,ac1n)[0]
echo RES g_ac1 $&g_ac1
let g_ac2 = vm(ac2p,ac2n)[0]
echo RES g_ac2 $&g_ac2
let g_ac3 = vm(ac3p,ac3n)[0]
echo RES g_ac3 $&g_ac3
let g_acf = vm(acfp,acfn)[0]
echo RES g_acf $&g_acf
.endc"}
C {devices/title.sym} 160 2400 0 0 {name=l_title author="GNSS AFE / GF180MCU"}

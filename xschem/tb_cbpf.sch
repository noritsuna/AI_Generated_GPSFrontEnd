v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {tb_cbpf: complex band-pass filter, source = VGA output (2 kohm, 1.19 V)} 100 80 0 0 0.6 0.6 {}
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
C {devices/vsource.sym} 980 300 0 0 {name=VCMI value="1.19" savecurrent=false}
N 980 270 980 250 {lab=cmi}
C {devices/lab_pin.sym} 980 250 0 0 {name=l12 sig_type=std_logic lab=cmi}
N 980 330 980 350 {lab=0}
C {devices/lab_pin.sym} 980 350 0 0 {name=l13 sig_type=std_logic lab=0}
C {devices/vsource.sym} 1240 300 0 0 {name=VIP value="dc 0 ac 0.5" savecurrent=false}
N 1240 270 1240 250 {lab=sip}
C {devices/lab_pin.sym} 1240 250 0 0 {name=l14 sig_type=std_logic lab=sip}
N 1240 330 1240 350 {lab=cmi}
C {devices/lab_pin.sym} 1240 350 0 0 {name=l15 sig_type=std_logic lab=cmi}
C {devices/vsource.sym} 1500 300 0 0 {name=VIN value="dc 0 ac 0.5 180" savecurrent=false}
N 1500 270 1500 250 {lab=sin}
C {devices/lab_pin.sym} 1500 250 0 0 {name=l16 sig_type=std_logic lab=sin}
N 1500 330 1500 350 {lab=cmi}
C {devices/lab_pin.sym} 1500 350 0 0 {name=l17 sig_type=std_logic lab=cmi}
C {devices/vsource.sym} 200 500 0 0 {name=VQP value="dc 0 ac 0" savecurrent=false}
N 200 470 200 450 {lab=sqp}
C {devices/lab_pin.sym} 200 450 0 0 {name=l18 sig_type=std_logic lab=sqp}
N 200 530 200 550 {lab=cmi}
C {devices/lab_pin.sym} 200 550 0 0 {name=l19 sig_type=std_logic lab=cmi}
C {devices/vsource.sym} 460 500 0 0 {name=VQN value="dc 0 ac 0" savecurrent=false}
N 460 470 460 450 {lab=sqn}
C {devices/lab_pin.sym} 460 450 0 0 {name=l20 sig_type=std_logic lab=sqn}
N 460 530 460 550 {lab=cmi}
C {devices/lab_pin.sym} 460 550 0 0 {name=l21 sig_type=std_logic lab=cmi}
C {devices/res.sym} 720 500 0 0 {name=RSIP value=2k footprint=1206 device=resistor m=1}
N 720 470 720 450 {lab=sip}
C {devices/lab_pin.sym} 720 450 0 0 {name=l22 sig_type=std_logic lab=sip}
N 720 530 720 550 {lab=xip}
C {devices/lab_pin.sym} 720 550 0 0 {name=l23 sig_type=std_logic lab=xip}
C {devices/capa.sym} 980 500 0 0 {name=CLIP value=150f footprint=1206 device=capacitor m=1}
N 980 470 980 450 {lab=yip}
C {devices/lab_pin.sym} 980 450 0 0 {name=l24 sig_type=std_logic lab=yip}
N 980 530 980 550 {lab=0}
C {devices/lab_pin.sym} 980 550 0 0 {name=l25 sig_type=std_logic lab=0}
C {devices/res.sym} 1240 500 0 0 {name=RSIN value=2k footprint=1206 device=resistor m=1}
N 1240 470 1240 450 {lab=sin}
C {devices/lab_pin.sym} 1240 450 0 0 {name=l26 sig_type=std_logic lab=sin}
N 1240 530 1240 550 {lab=xin}
C {devices/lab_pin.sym} 1240 550 0 0 {name=l27 sig_type=std_logic lab=xin}
C {devices/capa.sym} 1500 500 0 0 {name=CLIN value=150f footprint=1206 device=capacitor m=1}
N 1500 470 1500 450 {lab=yin}
C {devices/lab_pin.sym} 1500 450 0 0 {name=l28 sig_type=std_logic lab=yin}
N 1500 530 1500 550 {lab=0}
C {devices/lab_pin.sym} 1500 550 0 0 {name=l29 sig_type=std_logic lab=0}
C {devices/res.sym} 200 700 0 0 {name=RSQP value=2k footprint=1206 device=resistor m=1}
N 200 670 200 650 {lab=sqp}
C {devices/lab_pin.sym} 200 650 0 0 {name=l30 sig_type=std_logic lab=sqp}
N 200 730 200 750 {lab=xqp}
C {devices/lab_pin.sym} 200 750 0 0 {name=l31 sig_type=std_logic lab=xqp}
C {devices/capa.sym} 460 700 0 0 {name=CLQP value=150f footprint=1206 device=capacitor m=1}
N 460 670 460 650 {lab=yqp}
C {devices/lab_pin.sym} 460 650 0 0 {name=l32 sig_type=std_logic lab=yqp}
N 460 730 460 750 {lab=0}
C {devices/lab_pin.sym} 460 750 0 0 {name=l33 sig_type=std_logic lab=0}
C {devices/res.sym} 720 700 0 0 {name=RSQN value=2k footprint=1206 device=resistor m=1}
N 720 670 720 650 {lab=sqn}
C {devices/lab_pin.sym} 720 650 0 0 {name=l34 sig_type=std_logic lab=sqn}
N 720 730 720 750 {lab=xqn}
C {devices/lab_pin.sym} 720 750 0 0 {name=l35 sig_type=std_logic lab=xqn}
C {devices/capa.sym} 980 700 0 0 {name=CLQN value=150f footprint=1206 device=capacitor m=1}
N 980 670 980 650 {lab=yqn}
C {devices/lab_pin.sym} 980 650 0 0 {name=l36 sig_type=std_logic lab=yqn}
N 980 730 980 750 {lab=0}
C {devices/lab_pin.sym} 980 750 0 0 {name=l37 sig_type=std_logic lab=0}
C {devices/vsource.sym} 1240 700 0 0 {name=VT0 value="0" savecurrent=false}
N 1240 670 1240 650 {lab=t0}
C {devices/lab_pin.sym} 1240 650 0 0 {name=l38 sig_type=std_logic lab=t0}
N 1240 730 1240 750 {lab=0}
C {devices/lab_pin.sym} 1240 750 0 0 {name=l39 sig_type=std_logic lab=0}
C {devices/vsource.sym} 1500 700 0 0 {name=VT1 value="3.3" savecurrent=false}
N 1500 670 1500 650 {lab=t1}
C {devices/lab_pin.sym} 1500 650 0 0 {name=l40 sig_type=std_logic lab=t1}
N 1500 730 1500 750 {lab=0}
C {devices/lab_pin.sym} 1500 750 0 0 {name=l41 sig_type=std_logic lab=0}
C {devices/vsource.sym} 200 900 0 0 {name=VT2 value="3.3" savecurrent=false}
N 200 870 200 850 {lab=t2}
C {devices/lab_pin.sym} 200 850 0 0 {name=l42 sig_type=std_logic lab=t2}
N 200 930 200 950 {lab=0}
C {devices/lab_pin.sym} 200 950 0 0 {name=l43 sig_type=std_logic lab=0}
C {devices/vsource.sym} 460 900 0 0 {name=VT3 value="0" savecurrent=false}
N 460 870 460 850 {lab=t3}
C {devices/lab_pin.sym} 460 850 0 0 {name=l44 sig_type=std_logic lab=t3}
N 460 930 460 950 {lab=0}
C {devices/lab_pin.sym} 460 950 0 0 {name=l45 sig_type=std_logic lab=0}
C {cbpf.sym} 720 900 0 0 {name=XF }
N 620 810 600 810 {lab=xip}
C {devices/lab_pin.sym} 600 810 0 0 {name=l46 sig_type=std_logic lab=xip}
N 620 830 600 830 {lab=xin}
C {devices/lab_pin.sym} 600 830 0 0 {name=l47 sig_type=std_logic lab=xin}
N 620 850 600 850 {lab=xqp}
C {devices/lab_pin.sym} 600 850 0 0 {name=l48 sig_type=std_logic lab=xqp}
N 620 870 600 870 {lab=xqn}
C {devices/lab_pin.sym} 600 870 0 0 {name=l49 sig_type=std_logic lab=xqn}
N 620 890 600 890 {lab=pbif}
C {devices/lab_pin.sym} 600 890 0 0 {name=l50 sig_type=std_logic lab=pbif}
N 620 910 600 910 {lab=nbif}
C {devices/lab_pin.sym} 600 910 0 0 {name=l51 sig_type=std_logic lab=nbif}
N 620 930 600 930 {lab=t0}
C {devices/lab_pin.sym} 600 930 0 0 {name=l52 sig_type=std_logic lab=t0}
N 620 950 600 950 {lab=t1}
C {devices/lab_pin.sym} 600 950 0 0 {name=l53 sig_type=std_logic lab=t1}
N 620 970 600 970 {lab=t2}
C {devices/lab_pin.sym} 600 970 0 0 {name=l54 sig_type=std_logic lab=t2}
N 620 990 600 990 {lab=t3}
C {devices/lab_pin.sym} 600 990 0 0 {name=l55 sig_type=std_logic lab=t3}
N 820 810 840 810 {lab=yip}
C {devices/lab_pin.sym} 840 810 0 1 {name=l56 sig_type=std_logic lab=yip}
N 820 830 840 830 {lab=yin}
C {devices/lab_pin.sym} 840 830 0 1 {name=l57 sig_type=std_logic lab=yin}
N 820 850 840 850 {lab=yqp}
C {devices/lab_pin.sym} 840 850 0 1 {name=l58 sig_type=std_logic lab=yqp}
N 820 870 840 870 {lab=yqn}
C {devices/lab_pin.sym} 840 870 0 1 {name=l59 sig_type=std_logic lab=yqn}
N 820 890 840 890 {lab=vdd}
C {devices/lab_pin.sym} 840 890 0 1 {name=l60 sig_type=std_logic lab=vdd}
N 820 910 840 910 {lab=0}
C {devices/lab_pin.sym} 840 910 0 1 {name=l61 sig_type=std_logic lab=0}
C {devices/code_shown.sym} 1860 300 0 0 {name=MODELS format="tcleval( @value )" only_toplevel=true value=".include $::180MCU_MODELS/design.ngspice
.lib $::180MCU_MODELS/sm141064.ngspice typical
.lib $::180MCU_MODELS/sm141064.ngspice res_typical
.lib $::180MCU_MODELS/sm141064.ngspice mimcap_typical"}
C {devices/code_shown.sym} 1860 700 0 0 {name=SIM only_toplevel=true value=".control
set num_threads=1
op
echo RES op vcr=$&v(xf.vcr) yip=$&v(yip) yqp=$&v(yqp) gin=$&v(xf.xs0.gin) x1=$&v(xf.xs0.xai.x1) t=$&v(xf.xs0.xai.t) tc=$&v(xf.xs0.xai.tc) cms=$&v(xf.xs0.xai.cms) pcm=$&v(xf.xs0.xai.pcm) idd=$&i(VDD)
ac lin 600 0.05e6 30e6
wrdata cbpf_ac.data v(yip)-v(yin) v(yqp)-v(yqn)
noise v(yip,yin) VIP lin 300 0.1e6 30e6
setplot noise1
wrdata cbpf_noise.data onoise_spectrum
.endc"}
C {devices/title.sym} 160 1520 0 0 {name=l_title author="GNSS AFE / GF180MCU"}

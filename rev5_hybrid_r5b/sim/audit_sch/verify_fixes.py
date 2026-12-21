#!/usr/bin/env python3
"""Verify BGR_MAIN PM, SA_COMP_R5 +/-1 mV hysteresis & stress, and CBPF/GM_MASTER on rev.5b schematic."""
import os, re, subprocess

PDK = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
REF = "/home/noritsuna/GPS/rev5_hybrid_r5b/sim/netlist/gnss_afe_analog_r5.ref.spice"
OUT = "/home/noritsuna/GPS/rev5_hybrid_r5b/sim/audit_sch"

txt = open(REF).read()

# 1. BGR_MAIN PM (CC_BG = 40u)
bgr = re.search(r"^\.subckt bgr_bias\b.*?^\.ends", txt, re.M | re.S).group(0)
sb = []
for ln in bgr.splitlines():
    if any(ln.lower().startswith(p) for p in ["xmp1 ", "xmp2 ", "xmot ", "xmp_mon ", "xmpv1 ", "xmpv2 ", "xmpd_"]):
        ln = ln.replace(" pb_bg ", " pb_drv ")
    sb.append(ln)
sb.insert(-1, "LBRK pb_bg pb_drv 1g\nCBRK pb_drv pb_inj 1g\nVINJ pb_inj 0 dc 0 ac 1")
for c, m, p, t, v in [("tt27","typical","typical",27,3.3),("ffm40","ff","ff",-40,3.63),("ss85","ss","ss",85,3.135)]:
    deck = (f".include {PDK}/design.ngspice\n.lib {PDK}/sm141064.ngspice {m}\n"
            f".lib {PDK}/sm141064.ngspice bjt_{p}\n.lib {PDK}/sm141064.ngspice res_{p}\n"
            f".lib {PDK}/sm141064.ngspice mimcap_{p}\n{chr(10).join(sb)}\n"
            f"VDD vdd 0 {v}\nX1 a b c d e f g h vcm vbg vdd 0 bgr_bias\n"
            "Va a 0 1\nVb b 0 1\nVc c 0 1\nVd d 0 1\nVe e 0 1\nVf f 0 1\nVg g 0 1\nVh h 0 1\n"
            f".temp {t}\n.control\nset num_threads=1\nac dec 40 10 100meg\n"
            "let lg=-v(x1.pb_bg)\nlet lgdb=db(lg)\nlet lgph=180/pi*cph(lg)\n"
            "meas ac ph find lgph when lgdb=0 fall=1\nlet pm=180+ph\nprint pm\nquit\n.endc\n.end\n")
    fn = f"{OUT}/bgr_pm_{c}.spice"
    open(fn, "w").write(deck)
    r = subprocess.run(["ngspice", "-b", fn], capture_output=True, text=True)
    pm = re.search(r"pm\s*=\s*([-+0-9.eE]+)", r.stdout)
    print(f"BGR_MAIN {c}: PM={float(pm.group(1)):.1f} deg")

# 2. SA_COMP_R5 +/-0.2 mV hysteresis & FF 3.63V stress (CLK rising edges: 20n, 81n, 142n, 203n)
for c, m, p, t, v in [("tt27","typical","typical",27,3.3),("ss85","ss","ss",85,3.135),("ffm40","ff","ff",-40,3.63)]:
    deck = f""".include {PDK}/design.ngspice
.lib {PDK}/sm141064.ngspice {m}
.lib {PDK}/sm141064.ngspice res_{p}
.lib {PDK}/sm141064.ngspice mimcap_{p}
.include {REF}
VDD vdd 0 {v}
IREF vdd iref 50u
VCLK clk 0 PULSE(0 {v} 20n 0.6n 0.6n 30n 61n)
VREFM thm 0 1.18
VINP inp thm PWL(0 -0.1 65n -0.1 70n 0.0001 125n 0.0001 130n 0.1 185n 0.1 190n -0.0001 250n -0.0001)
VINN inn thm PWL(0  0.1 65n  0.1 70n -0.0001 125n -0.0001 130n -0.1 185n -0.1 190n 0.0001 250n 0.0001)
XCS inp inn thm thm clk iref q qb vdd 0 sa_comp_r5
XMN iref iref 0 0 nfet_03v3 L=2u W=16u nf=2 ad='int((nf+1)/2)*W/nf*0.18u' as='int((nf+2)/2)*W/nf*0.18u' pd='2*int((nf+1)/2)*(W/nf+0.18u)' ps='2*int((nf+2)/2)*(W/nf+0.18u)' nrd='0.18u/W' nrs='0.18u/W' sa=0 sb=0 sd=0 m=1
.temp {t}
.control
set num_threads=1
tran 0.2n 250n
meas tran q_neg200 find v(q) at=45n
meas tran q_pos02m find v(q) at=105n
meas tran q_pos200 find v(q) at=165n
meas tran q_neg02m find v(q) at=230n
let vm_on  = vecmax(v(xcs.on))
let vm_op  = vecmax(v(xcs.op))
let vm_on1 = vecmax(v(xcs.on1))
let vm_on2 = vecmax(v(xcs.on2))
let vm_q   = vecmax(v(q))
print q_neg200 q_pos02m q_pos200 q_neg02m vm_on vm_op vm_on1 vm_on2 vm_q
quit
.endc
.end
"""
    fn = f"{OUT}/sac_hyst_{c}.spice"
    open(fn, "w").write(deck)
    r = subprocess.run(["ngspice", "-b", fn], capture_output=True, text=True)
    vals = {mm.group(1): float(mm.group(2)) for mm in re.finditer(r"^\s*([a-z0-9_]+)\s*=\s*([-+0-9.eE]+)", r.stdout, re.M)}
    q1, q2, q3, q4 = vals.get("q_neg200",-1), vals.get("q_pos02m",-1), vals.get("q_pos200",-1), vals.get("q_neg02m",-1)
    von, vop, von1, von2, vq = vals.get("vm_on",-1), vals.get("vm_op",-1), vals.get("vm_on1",-1), vals.get("vm_on2",-1), vals.get("vm_q",-1)
    print(f"SA_COMP_R5 {c}: Q(-200m)={q1:.2f}V Q(+0.2m)={q2:.2f}V Q(+200m)={q3:.2f}V Q(-0.2m)={q4:.2f}V | max on={von:.3f} op={vop:.3f} on1={von1:.3f} on2={von2:.3f} q={vq:.3f}")

# 3. IF_COMPLEX_R5 (CBPF + IF_PRE + VGA_CHAIN) SS 3.0V saturation + TT27 AC IRR
for c, m, p, t, v in [("tt27","typical","typical",27,3.3),("ss85","ss","ss",85,3.135),("ss3v0","ss","ss",85,3.0)]:
    deck = f""".include {PDK}/design.ngspice
.lib {PDK}/sm141064.ngspice {m}
.lib {PDK}/sm141064.ngspice res_{p}
.lib {PDK}/sm141064.ngspice mimcap_{p}
.include {REF}
VDD vdd 0 {v}
IREF vdd iref 50u
VVTN vtn 0 1.0
VCM vcm 0 0.80
VINIP inip vcm dc 0 ac 0.5 0
VININ inin vcm dc 0 ac 0.5 180
VINQP inqp vcm dc 0 ac 0.5 -90
VINQN inqn vcm dc 0 ac 0.5 90
XIF inip inin inqp inqn 0 0 0 0 0 0 iref vtn outip outin outqp outqn vdd 0 if_complex_r5
.temp {t}
.control
set num_threads=1
op
let vcm_if = v(xif.vcm_if)
let mgn_bf1 = (@m.xif.xbf1.xg1_i.xmt1.m0[vds] - @m.xif.xbf1.xg1_i.xmt1.m0[vdsat])*1e3
let mgn_bf2 = (@m.xif.xbf2.xss1_iq_0.xmt1.m0[vds] - @m.xif.xbf2.xss1_iq_0.xmt1.m0[vdsat])*1e3
print vcm_if mgn_bf1 mgn_bf2
ac dec 40 100k 20meg
let g_pos = db(v(outip) - v(outin))
meas ac g_4m find g_pos at=4.092meg
print g_4m
quit
.endc
.end
"""
    fn = f"{OUT}/if_chk_{c}.spice"
    open(fn, "w").write(deck)
    r = subprocess.run(["ngspice", "-b", fn], capture_output=True, text=True)
    vals = {mm.group(1): float(mm.group(2)) for mm in re.finditer(r"^\s*([a-z0-9_]+)\s*=\s*([-+0-9.eE]+)", r.stdout, re.M)}
    print(f"IF_COMPLEX {c}: vcm_if={vals.get('vcm_if',0):.3f}V  mgn_bf1={vals.get('mgn_bf1',-99):+.1f}mV  mgn_bf2={vals.get('mgn_bf2',-99):+.1f}mV  Gain(minVGA)@4.09M={vals.get('g_4m',-99):.1f}dB")

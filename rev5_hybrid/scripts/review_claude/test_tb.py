"""test_r5 (schematic): IF test bus gain / bandwidth on the probe pads (2 pF) and bond pads (20 pF), DC mux accuracy,
supply current on / off.  usage: test_tb.py [pex]"""
import os, re, sys, numpy as np
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
pc.HERE = os.path.dirname(os.path.abspath(__file__)); pex = "pex" in sys.argv
for c in ("tt", "ss", "ff"):
    i, vdd = pc.inc(c); i = i.replace(".option klu", "")
    L = pc.plib(["test_r5"], noisy=False) if pex else pc.lib()
    res = {}
    for mode, (ta0, ta2, am) in {"tia": (1, 0, 0), "vga": (0, 1, 1), "off": (0, 0, 2)}.items():
        cm = {"tia": 0.80, "vga": 2.2*vdd/3.3, "off": 0.8}[mode]; src = "T" if mode != "vga" else "V"
        deck = f"""* test_r5 {c} {mode}
{i}
{L}
VDD vdd 0 {vdd}
I1 vdd its 47.2u
I2 vdd iam 47.2u
VTP tip 0 dc 0.80 ac {0.5 if src == "T" else 0}
VTN tin 0 dc 0.80 ac {-0.5 if src == "T" else 0}
VTQP tqp 0 dc 0.80
VTQN tqn 0 dc 0.80
VVP vip 0 dc {cm if mode == "vga" else 2.2} ac {0.5 if src == "V" else 0}
VVN vin 0 dc {cm if mode == "vga" else 2.2} ac {-0.5 if src == "V" else 0}
VVQP vqp 0 dc 2.2
VVQN vqn 0 dc 2.2
VA0 a0s 0 0.80
RA0 a0s a0 16.7k
VA1 a1s 0 1.05
RA1 a1s a1 100meg
VA2 a2 0 {0.549*vdd:.4f}
VA3 a3 0 1.40
VTA0 ta0 0 {vdd*ta0}
VTA1 ta1 0 0
VTA2 ta2 0 {vdd*ta2}
""" + "\n".join(f"VAM{k} am{k} 0 {vdd if k == am else 0}" for k in range(4)) + f"""
XT tip tin tqp tqn vip vin vqp vqn lip lin lqp lqn a0 a1 a2 a3 ta0 ta1 ta2 am0 am1 am2 am3 its iam pip pin pqp pqn bi bq amo vbt vdd 0 test_r5
CP1 pip 0 2p
CP2 pin 0 2p
CP3 pqp 0 2p
CP4 pqn 0 2p
CB1 bi 0 20p
CB2 bq 0 20p
RAMO amo 0 10meg
.control
set num_threads=2
op
print v(lip) v(pip) v(bi) v(amo) v(a1) v(a0) i(VDD)
ac dec 40 100k 200meg
let gpl = vdb(pip,pin)
let ppl = vp(pip,pin)
meas ac gp find gpl at=4.092meg
meas ac php find ppl at=4.092meg
meas ac gb find vdb(bi) at=4.092meg
meas ac phb find vp(bi) at=4.092meg
meas ac gmax max gpl from=1meg to=10meg
meas ac f3 when gpl=gmax_m3 fall=1
.endc
.end
"""
        o = pc.ng(deck.replace("gmax_m3", "-100"), "ttb", 600)
        gm = pc.g(o, "gmax")
        o2 = pc.ng(deck.replace("gmax_m3", "%.4f" % (gm - 3)), "ttb", 600)
        v = lambda k: float(re.search(r"^%s = ([-+0-9.eE]+)" % re.escape(k), o2, re.M).group(1))
        res[mode] = dict(gp=pc.g(o2, "gp"), ph=np.degrees(pc.g(o2, "php")), gb=pc.g(o2, "gb"), phb=np.degrees(pc.g(o2, "phb")), f3=pc.g(o2, "f3"),
                         lip=v("v(lip)"), bi=v("v(bi)"), amo=v("v(amo)"), a1=v("v(a1)"), a0=v("v(a0)"), idd=-v("i(vdd)")*1e3)
    r = res
    print(f"{c}{' PEX' if pex else ''}: TIA tap -> probe pad (2 pF) {r['tia']['gp']:+.2f} dB / {r['tia']['ph']:+.1f} deg at 4.092 MHz, -3 dB at {r['tia']['f3']/1e6:.0f} MHz; "
          f"-> bond pad (20 pF) {r['tia']['gb']+6.02:+.2f} dB / {r['tia']['phb']:+.1f} deg (single-ended of the differential input); "
          f"VGA tap -> probe {r['vga']['gp']:+.2f} dB, -3 dB at {r['vga']['f3']/1e6:.0f} MHz; line DC {r['tia']['lip']:.2f} V, bond DC {r['tia']['bi']:.2f} V", flush=True)
    print(f"    DC mux: VCM_BG 0.800 -> {r['tia']['amo']:.4f} V (node {r['tia']['a0']:.4f}), VTN 1.050 (100 Mohm source) -> {r['vga']['amo']:.4f} V (node {r['vga']['a1']:.4f}), "
          f"VCM_GM {0.549*vdd:.3f} -> {r['off']['amo']:.4f} V; I(VDD) on {r['tia']['idd']:.2f} mA, off {r['off']['idd']:.2f} mA", flush=True)

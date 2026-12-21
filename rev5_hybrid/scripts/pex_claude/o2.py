"""Trial (schematic): stronger DCOC pair in vga_chain_r5.  usage: o2.py corner nseed"""
import sys
from pc import *
c = sys.argv[1]; nseed = int(sys.argv[2]); i, vdd = inc(c); L0 = plib([], noisy=True)
def variant(wl, wt, cdc=None):
    """DCOC pair W/L = wl (um, um), tail mirror W = wt um (L = 2 um; 16 um = 50 uA)"""
    t = L0
    for n in ("XMDC1", "XMDC2"):
        t, k = re.subn(r"(^%s .*?nfet_03v3 )L=4u W=2u" % n, r"\g<1>L=%gu W=%gu" % (wl[1], wl[0]), t, flags=re.M); assert k == 1
    t, k = re.subn(r"(^XMDC_T .*?nfet_03v3 )L=2u W=4u", r"\g<1>L=2u W=%gu" % wt, t, flags=re.M); assert k == 1
    return t
def deck(L, ga, gb, ctl, extra=""):
    return f"""* vga chain {c}
{i}
{extra}
{L}
VDD vdd 0 {vdd}
IB vdd iref 50u
VIP ip 0 dc 1.6 ac 0.5 0
VIN in 0 dc 1.6 ac 0.5 180
VGA ga 0 {vdd if ga else 0}
VGB gb 0 {vdd if gb else 0}
IOFP 0 xch.g1p dc 4.1667n
IOFN xch.g1n 0 dc 4.1667n
XCH ip in ga gb ga gb ga gb iref op on vdd 0 vga_chain_r5
.control
set num_threads=2
{ctl}
.endc
.end
"""
for name, wl, wt in (("now 2/4, 12.5 uA", (2, 4), 4), ("8/1, 50 uA", (8, 1), 16), ("16/1, 100 uA", (16, 1), 32), ("32/1, 100 uA", (32, 1), 32)):
    L = variant(wl, wt); print(f"== {c}: DCOC pair {name}")
    for ga, gb in ((0, 0), (1, 0), (0, 1), (1, 1)):
        out = f"{HERE}/o2.txt"; outn = f"{HERE}/o2n.txt"
        o = ng(deck(L, ga, gb, f"""op
print v(op)-v(on) v(xch.g1p)-v(xch.g1n) v(op) v(xch.a1p) i(VDD)
ac dec 60 1k 40meg
wrdata {out} db(v(op)-v(on))
noise v(op,on) VIP dec 30 100k 20meg
setplot noise1
wrdata {outn} onoise_spectrum
"""), "o2"); v = [float(m.group(1)) for m in re.finditer(r"^[vi]\(\S+ = ([-+0-9.eE]+)", o, re.M)]
        d = np.loadtxt(out); f = d[:, 0]; h = d[:, 1]; g4 = np.interp(4.092e6, f, h); n = np.loadtxt(outn); on = np.interp(4.092e6, n[:, 0], n[:, 1])
        lo = f[(h >= g4-3)][0]; pk = h[f < 3e6].max()
        s = (f"  code A={ga} B={gb}: gain {g4:+.2f} dB (2 MHz {np.interp(2e6,f,h)-g4:+.2f}, 3 MHz {np.interp(3.07e6,f,h)-g4:+.2f}, 5.1 MHz {np.interp(5.11e6,f,h)-g4:+.2f} dB), "
             f"-3 dB at {lo/1e3:.0f} kHz, max below 3 MHz {pk-g4:+.2f} dB, 1 mV at the input -> {v[0]/v[1]:.1f} mV, input noise {on/10**(g4/20)*1e9:.2f} nV/rtHz, "
             f"out CM {v[2]:.3f}, stage 1 CM {v[3]:.3f} V, I {abs(v[4])*1e3:.2f} mA")
        if nseed and (ga, gb) in ((1, 1), (0, 1), (0, 0)):
            off = []
            for seed in range(1, nseed+1):
                o = ng(deck(L, ga, gb, "alter IOFP dc=0\nalter IOFN dc=0\nop\nprint v(op)-v(on)\n", f".param sw_stat_mismatch=1\n.option seed={seed}"), "o2m")
                off.append(float(re.search(r"^v\(op\)-v\(on\) = ([-+0-9.eE]+)", o, re.M).group(1)))
            off = np.array(off)*1e3; s += f"; mismatch offset sigma {off.std(ddof=1):.1f} mV (max |{abs(off).max():.0f}|)"
        print(s, flush=True)

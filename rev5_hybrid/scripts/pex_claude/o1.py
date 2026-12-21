"""VGA chain (schematic): gain, DC gain from an offset at the first stage input (DCOC loop), high-pass corner,
and the output offset from device mismatch (Monte Carlo).  usage: o1.py [corner] [nseed]"""
import sys
from pc import *
c = sys.argv[1] if len(sys.argv) > 1 else "tt"; nseed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
i, vdd = inc(c); L = plib([], noisy=False)
def deck(ga, gb, ctl, extra=""):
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
* 8.333 nA through the 120 k bias resistor = 1 mV of offset at the first stage input
IOFP 0 xch.g1p dc 4.1667n
IOFN xch.g1n 0 dc 4.1667n
XCH ip in ga gb ga gb ga gb iref op on vdd 0 vga_chain_r5
.control
set num_threads=2
{ctl}
.endc
.end
"""
print(f"== {c}: schematic vga_chain_r5 (three variable stages, same code on all)")
for ga, gb in ((0, 0), (1, 0), (0, 1), (1, 1)):
    o = ng(deck(ga, gb, """op
print v(op)-v(on) v(xch.g1p)-v(xch.g1n) v(xch.a1p)-v(xch.a1n) v(xch.dcp)-v(xch.dcn) v(op)
alter IOFP dc=0
alter IOFN dc=0
op
print v(op)-v(on)
ac dec 40 10 40meg
let h = db(mag(v(op)-v(on)))
meas ac g4 find h at=4.092meg
meas ac g10 find h at=10
meas ac fhp when h=g4m3 rise=1
"""), f"o1_{c}").replace("g4m3", "0")
    vals = [float(m.group(1)) for m in re.finditer(r"^v\(\S+ = ([-+0-9.eE]+)", o, re.M)]
    # second run for the corner: needs g4
    g4 = g(o, "g4"); g10 = g(o, "g10")
    o2 = ng(deck(ga, gb, f"ac dec 60 100 40meg\nlet h = db(mag(v(op)-v(on)))\nmeas ac fhp when h={g4-3:.3f} rise=1\n"), f"o1b_{c}")
    vin = vals[1]; print(f"code A={ga} B={gb}: gain {g4:+.2f} dB at 4.092 MHz, {g10:+.2f} dB at 10 Hz, high-pass corner {g(o2,'fhp')/1e3:.1f} kHz; "
          f"input offset {vin*1e3:+.3f} mV -> output {vals[0]*1e3:+.1f} mV (x{vals[0]/vin:.1f}), stage 1 out {vals[2]*1e3:+.2f} mV, DCOC gate {vals[3]*1e3:+.1f} mV, out CM {vals[4]:.3f} V; "
          f"offset with no input offset {vals[5]*1e3:+.3f} mV", flush=True)
if nseed:
    for ga, gb in ((1, 1), (0, 0)):
        off = []
        for seed in range(1, nseed+1):
            o = ng(deck(ga, gb, "alter IOFP dc=0\nalter IOFN dc=0\nop\nprint v(op)-v(on)\n", f".param sw_stat_mismatch=1\n.option seed={seed}"), f"o1m_{c}")
            m = re.search(r"^v\(op\)-v\(on\) = ([-+0-9.eE]+)", o, re.M); off.append(float(m.group(1)))
        off = np.array(off)*1e3
        print(f"mismatch, code A={ga} B={gb}, {nseed} seeds: output offset mean {off.mean():+.1f} mV, sigma {off.std(ddof=1):.1f} mV, min {off.min():+.1f}, max {off.max():+.1f}", flush=True)

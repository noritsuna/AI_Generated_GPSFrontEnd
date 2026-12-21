"""TIA PEX at a lower common mode: operating point, noise, peaking, cold start"""
from pc import *
for c in ("tt", "ss", "ff"):
    i, vdd = inc(c); L = plib(['tia_if'])
    for vcm in (1.15, 0.8, 0.7):
        deck = f"""* tia vcm {c}
{i}
{L}
VDD vdd 0 {vdd}
VCM vcm 0 {vcm}
IB vdd it 50u
VS s 0 dc {vcm} ac 1
RMP s inp 3k
RMN vcm inn 3k
XT inp inn it vcm op on vdd 0 tia_if
.control
set num_threads=2
op
print v(op) v(on) v(inp) i(VDD)
ac dec 40 10k 2g
let h = db(mag(v(on)-v(op)))
meas ac g4 find h at=4.092meg
meas ac gpk max h from=10meg to=2g
noise v(op,on) VS dec 30 100k 100meg
setplot noise1
wrdata {HERE}/t5_{c}.txt onoise_spectrum
.endc
.end
"""
        o = ng(deck, f"t5_{c}"); d = np.loadtxt(f"{HERE}/t5_{c}.txt"); on = float(np.interp(4.092e6, d[:, 0], d[:, 1]))
        opv = {m.group(1): float(m.group(2)) for m in re.finditer(r"^(\S+) = ([-+0-9.eE]+)", o, re.M)}
        # cold start: supply ramp from 0 in 5 us, +-0.5 V blocker pulse on the input afterwards
        deck2 = f"""* tia start {c}
{i}
{L}
VDD vdd 0 pwl(0 0 5u {vdd})
VCM vcm 0 pwl(0 0 5u {vcm})
IB vdd it pwl(0 0 5u 50u)
VS s 0 pwl(0 0 5u {vcm} 12u {vcm} 12.01u {vcm+0.5} 14u {vcm+0.5} 14.01u {vcm})
RMP s inp 3k
RMN vcm inn 3k
XT inp inn it vcm op on vdd 0 tia_if
.control
set num_threads=2
tran 5n 22u
meas tran o1 find v(op) at=11u
meas tran o2 find v(on) at=11u
meas tran o3 find v(op) at=21.5u
meas tran o4 find v(on) at=21.5u
meas tran pp pp v(op) from=20u to=21.5u
.endc
.end
"""
        o2 = ng(deck2, f"t5s_{c}")
        print(f"{c} VCM {vcm}: out {opv.get('v(op)',0):.3f}/{opv.get('v(on)',0):.3f} V, noise {on*1e9:.1f} nV/rtHz, gain {g(o,'g4'):+.2f} dB, max above 10 MHz {g(o,'gpk'):+.1f} dB, I {abs(opv.get('i(vdd)',0))*1e3:.2f} mA; "
              f"cold start out {g(o2,'o1'):.3f}/{g(o2,'o2'):.3f} V, after a 0.5 V blocker {g(o2,'o3'):.3f}/{g(o2,'o4'):.3f} V, ripple {g(o2,'pp')*1e3:.2f} mV pp", flush=True)

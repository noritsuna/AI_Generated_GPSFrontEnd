"""TIA PEX: output noise, closed-loop response and stability margin (peaking), with the mixer side modelled as a resistor"""
from pc import *
for c in ("tt", "ss", "ff"):
    i, vdd = inc(c)
    for mode in ("pex", "sch"):
        L = plib(['tia_if'] if mode == "pex" else [])
        for rm in (3e3, 1e3):
            deck = f"""* tia noise {c}
{i}
{L}
VDD vdd 0 {vdd}
VCM vcm 0 1.15
IB vdd it 50u
VS s 0 dc 1.15 ac 1
RMP s inp {rm}
RMN vcm inn {rm}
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
wrdata {HERE}/s5.txt onoise_spectrum
.endc
.end
"""
            o = ng(deck, f"s5_{c}_{mode}"); d = np.loadtxt(f"{HERE}/s5.txt"); on = float(np.interp(4.092e6, d[:, 0], d[:, 1]))
            opv = {m.group(1): float(m.group(2)) for m in re.finditer(r"^(\S+) = ([-+0-9.eE]+)", o, re.M)}
            print(f"{c} {mode} Rmix {rm:g}: output noise at 4.092 MHz {on*1e9:.1f} nV/rtHz, gain {g(o,'g4'):+.2f} dB (ideal {20*np.log10(8e3/rm):+.2f}), max above 10 MHz {g(o,'gpk'):+.1f} dB, "
                  f"out {opv.get('v(op)',0):.3f}/{opv.get('v(on)',0):.3f} V, I(VDD) {abs(opv.get('i(vdd)',0))*1e3:.2f} mA", flush=True)

"""IF block PEX (whole if_complex_r5): response, image rejection, gain range, noise referred to the TIA output"""
import sys, os, time
from pc import *
c = sys.argv[1]; vtn = float(sys.argv[2]); tag = sys.argv[3] if len(sys.argv) > 3 else ""
sch = 'sch' in tag
i, vdd = inc(c); L = plib([] if sch else ['if_complex_r5'])
for gn, gv in (("max", vdd), ("min", 0)):
    res = {}
    for seq, ph in (("pos", -90), ("neg", 90)):
        if seq == "neg" and gn == "min": continue
        out = f"{HERE}/s2_{c}{tag}_{gn}_{seq}.txt"; outn = f"{HERE}/s2n_{c}{tag}_{gn}.txt"
        noise = f"noise v(oip,oin) VIP dec 30 100k 20meg\nsetplot noise1\nwrdata {outn} onoise_spectrum\n" if seq == "pos" else ""
        deck = f"""* if pex {c} {gn} {seq}
{i}
{L}
VDD vdd 0 {vdd}
VCMT vcmt 0 1.15
IB vdd iref 50u
VVTN vtn 0 {vtn}
VIP ip vcmt dc 0 ac 0.5 0
VIN in vcmt dc 0 ac 0.5 180
VQP qp vcmt dc 0 ac 0.5 {ph}
VQN qn vcmt dc 0 ac 0.5 {ph+180}
VG g 0 {gv}
XIF ip in qp qn g g g g g g iref vtn oip oin oqp oqn vdd 0 if_complex_r5
.control
set num_threads=2
op
print v(oip) v(oin) v(oqp) v(oqn) i(VDD)
ac lin 480 50k 12meg
wrdata {out} db(v(oip)-v(oin)) db(v(oqp)-v(oqn))
{noise}.endc
.end
"""
        t0 = time.time(); o = ng(deck, f"s2_{c}{tag}_{gn}_{seq}"); res[seq] = np.loadtxt(out)
        if seq == "pos":
            opv = {m.group(1): float(m.group(2)) for m in re.finditer(r"^(\S+) = ([-+0-9.eE]+)", o, re.M)}
    d = res["pos"]; f = d[:, 0]; gp = d[:, 1]; k = np.argmax(gp); band = f[gp >= gp[k]-3]; g4 = np.interp(4.092e6, f, gp)
    n = np.loadtxt(f"{HERE}/s2n_{c}{tag}_{gn}.txt"); on = float(np.interp(4.092e6, n[:, 0], n[:, 1])); kk = (n[:, 0] > 5e5) & (n[:, 0] < 8e6)
    s = (f"{c} gain {gn}: TIA out -> ADC in {g4:+.2f} dB at 4.092 MHz (peak {gp[k]:+.2f} at {f[k]/1e6:.2f}), -3 dB band {band[0]/1e6:.2f}..{band[-1]/1e6:.2f} MHz "
         f"(centre {(band[0]+band[-1])/2e6:.2f}), 6.1 MHz {np.interp(6.1e6,f,gp)-g4:+.1f} dB, Q ch {np.interp(4.092e6,f,d[:,3])-g4:+.2f} dB; "
         f"noise at the TIA output {on/10**(g4/20)*1e9:.1f} nV/rtHz, ADC input noise {np.sqrt(np.trapezoid(n[kk,1]**2, n[kk,0]))*1e3:.1f} mV rms; "
         f"DC out {opv.get('v(oip)',0):.3f}/{opv.get('v(oin)',0):.3f}/{opv.get('v(oqp)',0):.3f}/{opv.get('v(oqn)',0):.3f} V, I(VDD) {abs(opv.get('i(vdd)',0))*1e3:.2f} mA")
    if "neg" in res: s += f", image rejection {g4-np.interp(4.092e6, f, res['neg'][:,1]):.1f} dB"
    print(s, flush=True)

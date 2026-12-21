"""TIA (PEX) output impedance at 4.092 MHz (single-ended, current injected into OUTP), mixer side modelled by 1 kohm"""
import os, re, sys
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
pc.HERE = os.path.dirname(os.path.abspath(__file__))
for c in ("tt", "ss", "ff"):
    i, vdd = pc.inc(c)
    deck = f"""* tia zout {c}
{i.replace(".option klu", "")}
{pc.plib(["tia_if"], noisy=False)}
VDD vdd 0 {vdd}
VCM vcm 0 0.80
IB vdd iref 47.2u
RM1 inp m 1k
RM2 inn m 1k
CM m 0 10p
IT 0 outp dc 0 ac 1
XT inp inn iref vcm outp outn vdd 0 tia_if
.control
set num_threads=2
ac lin 1 4.092e6 4.092e6
print vm(outp) vm(outn)
.endc
.end
"""
    o = pc.ng(deck, "tz", 600)
    v = [float(m.group(1)) for m in re.finditer(r"^vm\(out[pn]\) = ([-+0-9.eE]+)", o, re.M)]
    print(c, "TIA output impedance at 4.092 MHz: %.0f ohm (OUTP), transfer to OUTN %.0f ohm" % (v[0], v[1]), flush=True)

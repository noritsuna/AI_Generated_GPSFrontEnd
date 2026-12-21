"""Start-up of the bias cell inside the charge pump cp_r5 (2026-12-01).  The reference input IREF is the drain of a cascode
(MN_LOCC, gate nbc); nbc is made from the PMOS mirror, which is fed through a second cascode with the same gate.  With nbc = 0
nothing flows: IREF goes to VDD and stays (seen in the whole-macro transient s9.py / s9d.py).
Here: schematic cp_r5 alone, IREF from a PMOS mirror (as on the chip, compliance = VDD), supplies ramped in `tr`.
usage: cpb.py corner tr T [fix]"""
import sys
from pc import *
c = sys.argv[1]; tr = sys.argv[2]; T = sys.argv[3]; fix = len(sys.argv) > 4; i, vdd = inc(c); t = lib().replace("\n+", " ")
if fix:   # candidate fix: start-up device, see FIX below
    m = re.search(r"^\.subckt cp_r5 .*?$", t, re.M); t = t.replace(m.group(0), m.group(0) + "\n" + os.environ["FIX"])
SEED = int(os.environ["SEED"]); tag = f"cpbm_{c}_{tr}_{SEED}" + os.environ.get("TAG", "") + ("_fix" if fix else "")
deck = f"""* cp bias start {c} ramp {tr}
{i}
.param sw_stat_mismatch=1
.option seed={SEED}
{t}
VDD vdd 0 pwl(0 0 {tr} {vdd})
IB pg 0 pwl(0 0 {tr} 50u)
XMR pg pg vdd vdd pfet_03v3 L=2u W=32u nf=4
XMS iref_s pg vdd vdd pfet_03v3 L=2u W=32u nf=4
VAM iref_s iref 0
VUPB upb vdd 0
VDN dn 0 0
VDNB dnb vdd 0
VHI hi 0 0
VO o1 0 1.5
RO o1 out 1k
XCP upb dn dnb iref hi out vdd 0 cp_r5
{os.environ.get("OPT", ".options reltol=1e-3 rshunt=1e13")}
.control
set num_threads=1
tran {float(T)/2000} {T} uic
meas tran ts when i(VAM)=40u rise=1
meas tran iend find i(VAM) at={float(T)*0.999}
meas tran vend find v(iref) at={float(T)*0.999}
meas tran nbc find v(xcp.nbc) at={float(T)*0.999}
meas tran pb find v(xcp.pb) at={float(T)*0.999}
meas tran ih find i(VAM) at={float(T)*0.5}
op
print i(VAM) v(iref) v(xcp.nbc)
.endc
.end
"""
o = ng(deck, tag, 3000)
print(f"seed {SEED} {c} ramp {tr} T {T}{' fix' if fix else ''}: I(IREF) at T/2 {g(o,'ih')*1e6:.3f} uA, at the end {g(o,'iend')*1e6:.3f} uA (IREF {g(o,'vend'):.3f} V, nbc {g(o,'nbc'):.3f}, pb {g(o,'pb'):.3f}); reaches 40 uA at {g(o,'ts')*1e6:.1f} us; "
      + "DC op: " + " ".join(l.split("=")[1].strip() for l in o.splitlines() if re.match(r"^(i\(vam\)|v\(iref\)|v\(xcp.nbc\)) =", l)), flush=True)

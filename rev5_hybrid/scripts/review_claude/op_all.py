"""DC operating point of every MOSFET of the rev.5 macro (schematic), per corner.
Forced nodes: VCO control vbp (lock value), filter tuning vtn (gm_master result), LO phases low (mixer off),
clocks static.  Output: op_<corner>.csv (instance, type, W, L, id, vgs, vds, vdsat, vth, gm, gds)."""
import os, re, subprocess, sys
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
HERE = os.path.dirname(os.path.abspath(__file__)); pc.HERE = HERE
def hier():
    """[(path, subckt, inst, model, W, L, nf, m, D, G, S, B)] of every MOSFET, m = product of the multipliers"""
    t = open(pc.R5 + "/sim/netlist/gnss_afe_analog_r5.spice").read().replace("\n+", " ")
    subs = {n.lower(): b for n, b in re.findall(r"^\.subckt (\S+) .*?$(.*?)^\.ends", t, flags=re.M | re.S | re.I)}
    out = []
    def um(x):
        x = x.strip("'"); return float(x[:-1]) if x.endswith("u") else float(x) * 1e6
    def walk(body, path, sub):
        for l in body.splitlines():
            l = l.strip()
            if not l or l[0] not in "Xx": continue
            tk = l.split(); k = next((i for i, x in enumerate(tk) if "=" in x), len(tk)); mod = tk[k - 1]
            if re.fullmatch(r"[np]fet_\S+", mod):
                g = lambda key, d="1": (re.search(r"\b%s=(\S+)" % key, l) or [0, d])[1]
                out.append((path + [tk[0].lower()], sub, tk[0], mod, um(g("W")), um(g("L")), int(g("nf")), int(float(g("m"))), tk[1], tk[2], tk[3], tk[4]))
            elif mod.lower() in subs:
                walk(subs[mod.lower()], path + [tk[0].lower()], mod.lower())
    walk(top_lines(), [], "top")
    return out
VTN = {"tt": 1.047, "ss": 1.183, "ff": 0.873}      # gm_master_r5 PEX with VCM = 0.549 VDD (2026-11-29; VDD/2: 1.042 / 1.126 / 0.876)
VBP = {"tt": 1.11, "ss": 1.11, "ff": 1.11}
def top_lines():
    L = open(pc.R5 + "/sim/netlist/gnss_afe_analog_r5.spice").read().replace("\n+", " ").splitlines()
    i = next(k for k, l in enumerate(L) if l.startswith("**.subckt")); j = next(k for k, l in enumerate(L) if l.startswith("**.ends"))
    return "\n".join(l for l in L[i+1:j] if l and not l.startswith("*"))
def run(c, vdd=None, temp=None, extra="", sfx="", timeout=3000):
    incl, v = pc.inc(c)
    if vdd: v = vdd
    if temp is not None: incl = re.sub(r"\.temp -?\d+", ".temp %d" % temp, incl)
    tag = "op_%s%s%s" % (c, ("_%g_%d" % (v, temp)) if (vdd or temp is not None) else "", sfx)
    hi = " ".join("V%s %s 0 %g" % (n, n, v) for n in ("IG1A", "IG2A", "IG3A", "B0", "AFC7", "BWK", "AM0"))
    lo = " ".join("V%s %s 0 0\n" % (n, n) for n in ("IG1B", "IG2B", "IG3B", "B1", "AFC0", "AFC1", "AFC2", "AFC3", "AFC4", "AFC5", "AFC6", "ICP2", "BWN", "TA0", "TA1", "TA2", "AM1", "AM2", "AM3"))      # test select 000 (2026-11-30)
    hi = hi.replace(" V", "\nV")
    H = hier()
    saves = "\n".join(".save " + " ".join("@m.%s.m0[%s]" % (".".join(h[0]), k) for k in ("id", "vgs", "vds", "vdsat", "vth", "gm", "gds")) for h in H)
    deck = f"""* op of all devices {c}
{incl}
{extra}
{pc.lib()}
VDD VDD 0 {v}
VDDV VDDV 0 {v}
VSS VSS 0 0
VRF RFIN rfdc 0
CRF rfdc 0 1n
VREF REFIN 0 {v/2}
{hi}
{lo}
{top_lines()}
* forced internal nodes
Vvtn vtn 0 {VTN[c]}
Vvbp vbp 0 {VBP[c]}
Vfs fs 0 0
Vrefa refck_a 0 0
.option gmin=1e-12 reltol=1e-3 itl1=500 itl2=300
.save all
{saves}
.control
set num_threads=4
op
set width=400
set filetype=ascii
write {tag}.raw
print v(vcm_bg) v(vbg_mon) v(i_lna) v(i_gm) v(vmon) v(lna_p) v(lna_n) v(gm_p) v(gm_n) v(tia_ip) v(tia_in) v(mix_ip) v(aip) v(ain) v(aqp) v(aqn) i(VDD) i(VDDV)
.endc
.end
"""
    if os.path.exists(os.path.join(HERE, tag + ".raw")): os.remove(os.path.join(HERE, tag + ".raw"))
    o = pc.ng(deck.replace(".option klu", ""), tag, timeout=timeout)
    open(os.path.join(HERE, tag + ".log"), "w").write(o)
    # raw (ascii, one point) -> csv
    R = open(os.path.join(HERE, tag + ".raw")).read()
    names = [l.split()[1] for l in R.split("\nVariables:\n")[1].split("Values:")[0].strip().splitlines()]
    vals = [float(x) for x in R.split("Values:")[1].split()[1:]]
    d = {(n[2:-1] if n[1:3] == "(@" else n): v for n, v in zip(names, vals)}
    with open(os.path.join(HERE, tag + ".csv"), "w") as f:
        f.write("path,subckt,inst,model,W,L,nf,m,D,G,S,B,id,vgs,vds,vdsat,vth,gm,gds\n")
        for h in H:
            p = ".".join(h[0]); q = [d.get("@m.%s.m0[%s]" % (p, k), float("nan")) for k in ("id", "vgs", "vds", "vdsat", "vth", "gm", "gds")]
            f.write(",".join([p] + [str(x) for x in h[1:]] + ["%.6g" % x for x in q]) + "\n")
    os.remove(os.path.join(HERE, tag + ".spice"))
    return tag, o
if __name__ == "__main__":
    c = sys.argv[1]; vdd = float(sys.argv[2]) if len(sys.argv) > 2 else None; t = int(sys.argv[3]) if len(sys.argv) > 3 else None
    tag, o = run(c, vdd, t); print(tag, "\n".join(l for l in o.splitlines() if re.match(r"^(v\(|i\(|Error|.*singular|.*fail)", l, re.I))[:1500])

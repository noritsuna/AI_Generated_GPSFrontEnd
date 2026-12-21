"""DRC / extraction / LVS / PEX drivers (magic + netgen)."""
import os, re, subprocess, sys
from lib import ncap, plates, merge_factor

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
MAGIC = os.path.expanduser("~/opt/magic/bin/magic")
PDK = os.path.expanduser("~/pdk/gf180mcuD")
SETUP = PDK + "/libs.tech/netgen/gf180mcuD_setup.tcl"
SRC = PROJ + "/sim/netlist/gnss_afe_analog_r5.spice"
ENV = dict(os.environ, PDK_ROOT=os.path.expanduser("~/pdk"), PDK="gf180mcuD")


def subckts(path=SRC):
    txt = open(path).read().replace("\n+", " ")
    out = {}
    cur = None
    for l in txt.split("\n"):
        t = l.split()
        if not t:
            continue
        if t[0].lower() == ".subckt":
            cur = t[1]; out[cur] = [l]
        elif t[0].lower() == ".ends":
            if cur:
                out[cur].append(".ends"); cur = None
        elif cur and not l.startswith("*"):
            out[cur].append(l)
    # Also parse top-level body outside .subckt as gnss_afe_analog_r5 if xschem wrote flat top
    if "gnss_afe_analog_r5" not in out:
        top_lines = []
        top_ports = []
        in_sub = False
        for l in txt.split("\n"):
            t = l.split()
            if not t:
                continue
            if t[0].lower() == ".subckt":
                in_sub = True; continue
            if t[0].lower() == ".ends":
                in_sub = False; continue
            if not in_sub:
                if t[0] in ("*.ipin", "*.opin", "*.iopin"):
                    top_ports.append(t[1])
                elif t[0][0] in "XxDdQqMmRrCc":
                    top_lines.append(l)
        if top_lines:
            out["gnss_afe_analog_r5"] = [".subckt gnss_afe_analog_r5 " + " ".join(top_ports)] + top_lines + [".ends"]
    return out


def clean(line, cell=None):
    """Reference netlist line: unit MIM caps, drop layout-dependent MOS params, normalize diodes/PNPs."""
    t = line.split()
    if "cap_mim_2f0_m4m5_noshield" in t:
        kv = dict(w.split("=", 1) for w in t if "=" in w)
        base = [w for w in t if "=" not in w]
        f = merge_factor(cell, t[0][1:]) if cell else None
        if f is not None:
            # same input as the layout (auto.parse sees the unit count): 5 um units x n x f
            n = ncap(float(kv["c_width"]), float(kv["c_length"]), int(kv.get("m", 1)))
            k, pw, ph = plates("5e-6", "5e-6", n, f)
            return " ".join(base + ["c_width=%ge-6" % (pw / 1e3), "c_length=%ge-6" % (ph / 1e3), "m=%d" % k])
        n = ncap(float(kv["c_width"]), float(kv["c_length"]), int(kv.get("m", 1)))
        return " ".join(base + ["c_width=5e-6", "c_length=5e-6", "m=%d" % n])
    if "nfet_03v3" in t or "pfet_03v3" in t:
        line = re.sub(r"\s(ad|as|pd|ps|nrd|nrs)='[^']*'", "", line)
        line = re.sub(r"\s(sa|sb|sd|par)=\S+", "", line)
        return line
    if "diode_nd2ps_03v3" in t or "diode_pd2nw_03v3" in t:
        # evaluate area='4u * 2u ' -> area=8e-12 for netgen
        def _eval_expr(m):
            expr = m.group(2).strip().replace("u", "e-6").replace("p", "e-12")
            val = eval(expr, {"__builtins__": {}}, {})
            return " %s=%.6e" % (m.group(1), val)
        line = re.sub(r"\s(area|pj)='([^']*)'", _eval_expr, line)
        return line
    if "pnp_05p00x05p00" in t:
        line = re.sub(r"\spar=\S+", "", line)
        return line
    return line


def ref_netlist(cell, out, cells=None):
    cells = cells or subckts()
    need, stack = [], [cell]
    while stack:
        c = stack.pop()
        if c in need:
            continue
        need.append(c)
        for l in cells[c][1:]:
            t = l.split()
            if t and t[0][0] in "Xx":
                mdl = [w for w in t[1:] if "=" not in w][-1]
                if mdl in cells:
                    stack.append(mdl)
    with open(out, "w") as f:
        for c in reversed(need):
            for l in cells[c]:
                l = clean(l, c)
                m = re.search(r"^(X\S+)( .*ppolyf_u_1k .*?) m=(\d+)\s*$", l)
                if m and int(m.group(3)) > 1:      # parallel unit resistors, written one by one as the layout has them
                    l = "\n".join("%s_%d%s" % (m.group(1), k, m.group(2)) for k in range(int(m.group(3))))
                mp = re.search(r"^(X\S+)( .*pnp_05p00x05p00) m=(\d+)\s*$", l)
                if mp and int(mp.group(3)) > 1:    # expand parallel PNPs so Netgen matches individual extracted PNPs
                    l = "\n".join("%s_%d%s" % (mp.group(1), k, mp.group(2)) for k in range(int(mp.group(3))))
                f.write(l + "\n")
    return out


def magic(script, cwd, env=None, timeout=3600):
    e = dict(ENV); e.update(env or {})
    r = subprocess.run([MAGIC, "-dnull", "-noconsole"], input=script, cwd=cwd, env=e,
                       capture_output=True, text=True, timeout=timeout)
    return r.stdout + r.stderr


def drc(cell, d):
    out = magic(open(HERE + "/drc.tcl").read(), d, dict(CELL=cell, DIR=d))
    errs = [l for l in out.split("\n") if l.startswith("DRCERR")]
    m = re.search(r"DRCCOUNT \S+ (\d+)", out)
    return (int(m.group(1)) if m else -1), errs


def extract(cell, d):
    magic(open(HERE + "/ext.tcl").read(), d, dict(CELL=cell, DIR=d))
    return os.path.join(d, cell + ".lvs.spice")


def lvs(cell, d):
    lay = extract(cell, d)
    ref = ref_netlist(cell, os.path.join(d, cell + ".ref.spice"))
    rpt = os.path.join(d, cell + ".lvs.rpt")
    r = subprocess.run(["netgen", "-batch", "lvs", "%s %s" % (lay, cell), "%s %s" % (ref, cell),
                        SETUP, rpt], cwd=d, capture_output=True, text=True, env=ENV, timeout=3600)
    txt = open(rpt).read() if os.path.exists(rpt) else r.stdout
    fin = [l for l in txt.split("\n") if l.startswith("Final result")]
    ok = bool(fin) and "match uniquely" in fin[-1] and "Property errors" not in txt
    last = [l for l in txt.split("\n") if "match" in l.lower()][-3:]
    return ok, last, rpt


if __name__ == "__main__":
    cell, d = sys.argv[1], sys.argv[2]
    print(drc(cell, d))
    print(lvs(cell, d))


def pex(cell, d):
    for ext in ("_flat.ext", "_flat.sim", "_flat.nodes", "_flat.res.ext", ".pex.spice"):
        p = os.path.join(d, cell + ext)
        if os.path.exists(p):
            os.remove(p)
    out = magic(open(HERE + "/pex.tcl").read(), d, dict(CELL=cell, DIR=d))
    return os.path.join(d, cell + ".pex.spice"), out

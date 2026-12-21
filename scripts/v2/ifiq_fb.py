"""v2 IF chain (if_iq): coupling from inside the chain back to its inputs when the inputs are not driven by ideal sources.
tb_ifiq drives the four inputs from ideal voltage sources, so a path from the outputs back to the inputs cannot be seen there.
Here each input has a series resistor RS (the mixer output is a resistive load, not a voltage source); only the I input is
driven (1 V differential at the source).  At 4.092 MHz:
  in I   : voltage at the I input / source (1 = nothing comes back)
  in Q   : voltage at the Q input / source (0 = nothing comes back; the Q source is 0)
  wanted : (out I + j out Q) / source,  image : (out I - j out Q) / source     (as ifiq_ac.py)
usage: ifiq_fb.py [g ...] (gain codes, default 111 333)   env VAR=sch,pex,<file if_iq.<tag>.spice>   -> doc/v2/ifiq_fb.log (stdout)"""
import os, re, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layout"))
import run, pexsim, ifiq_ac
RS = (1, 1000, 2000, 5000)
FIF = ifiq_ac.FIF
db = lambda x: 20 * np.log10(np.abs(x))


def one(var, g):
    case = "tt_tt_tt_27_3.3_6_" + g; tag = "sch" if var == "sch" else "pex" if var == "pex" else os.path.basename(var).split(".")[1]
    t = ifiq_ac.bits(ifiq_ac.corner(open(os.path.join(run.NET, "tb_ifiq.spice")).read(), "tt", "tt", "tt", "27", "3.3"), g, "3.3")
    for k in range(4):
        t, n = re.subn(r"^VT%d t%d 0 \S+" % (k, k), "VT%d t%d 0 %s" % (k, k, "3.3" if (6 >> k) & 1 else "0"), t, flags=re.M); assert n == 1
    for p in ("IP", "IN", "QP", "QN"):       # source -> RS -> input
        t, n = re.subn(r"^V%s i%s 0 (.*)$" % (p, p.lower()), r"V%s s%s 0 \1\nRS%s s%s i%s 1" % (p, p.lower(), p, p.lower(), p.lower()), t, flags=re.M); assert n == 1
    if var != "sch":
        t = pexsim.swap(t, "if_iq", pex=None if var == "pex" else var)
        t = t.replace(".control", ".option rshunt=1e13\n.control", 1)
    a = t.index(".control"); b = t.index(".endc")
    ctl = ".control\nset num_threads=1\nop\n"
    for r in RS:
        f = os.path.join(ifiq_ac.OUT, "ifiq_fb_%s_%s_%d.data" % (tag, g, r))
        ctl += "".join("alter rs%s %d\n" % (p, r) for p in ("ip", "in", "qp", "qn"))
        ctl += "ac lin 3 %g %g\nwrdata %s v(iip)-v(iin) v(iqp)-v(iqn) v(oip)-v(oin) v(oqp)-v(oqn)\n" % (FIF - 1e4, FIF + 1e4, f)
    log = run.ngspice(t[:a] + ctl + t[b:], "v2_ifiq_fb_%s_%s" % (tag, g))
    out = []
    for r in RS:
        f = os.path.join(ifiq_ac.OUT, "ifiq_fb_%s_%s_%d.data" % (tag, g, r))
        if not os.path.exists(f):
            return "%s %s FAILED\n" % (tag, g) + "\n".join(log.splitlines()[-8:])
        d = np.loadtxt(f)[1]; ii, iq, oi, oq = (d[1 + 3 * k] + 1j * d[2 + 3 * k] for k in range(4))
        out.append("  %-8s gain %s RS %4d ohm: in I %.3f (%+6.1f deg), in Q %.4f (%6.1f dB), wanted %5.2f dB, image %5.1f dB below"
                   % (tag, g, r, abs(ii), np.degrees(np.angle(ii)), abs(iq), db(iq) if abs(iq) else -999, db(oi + 1j * oq), db(oi + 1j * oq) - db(oi - 1j * oq)))
    return "\n".join(out)


if __name__ == "__main__":
    gs = sys.argv[1:] or ["111", "333"]; vs = os.environ.get("VAR", "sch,pex").split(",")
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(lambda a: one(*a), [(v, g) for g in gs for v in vs]):
            print(r, flush=True)

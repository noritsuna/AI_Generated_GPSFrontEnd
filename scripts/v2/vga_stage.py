"""single IF gain stages over corners: v1 bias (ratiometric) against v2 (constant-gm x R), and the poly resistors (tb_vgac).
usage: vga_stage.py [gen] [<mos>_<res>_<temp>_<vdd> ...]    default: MOS tt/ss/ff x res tt/ss/ff x -20/27/85 C at 3.3 V"""
import os, re, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run

LIB = {"tt": "typical", "ss": "ss", "ff": "ff", "sf": "sf", "fs": "fs"}
ST = ["a0", "a1", "a2", "a3", "af", "ab0", "ab1", "ab2", "ab3", "abf", "ac0", "ac1", "ac2", "ac3", "acf"]
RS = ["rl", "rd0", "rda", "rdb", "rdf"]


def gen():
    import gen_cells as g, gen_tb
    g.vga(); g.vga_fix(); [f(k) for k in "bc" for f in (g.vga, g.vga_fix)]; g.bias_vga(); g.bias_if(); gen_tb.tb_vgac()
    run.netlist("tb_vgac")


def one(case):
    mos, res, temp, vdd = case.split("_")
    t = open(os.path.join(run.NET, "tb_vgac.spice")).read()
    t = t.replace("sm141064.ngspice typical", "sm141064.ngspice " + LIB[mos]).replace("res_typical", "res_" + LIB[res])
    t = t.replace(".control", ".temp %s\n.control" % temp, 1)
    t, n = re.subn(r"^VDD vdd 0 3.3", "VDD vdd 0 %s" % vdd, t, flags=re.M); assert n == 1
    log = run.ngspice(t, "v2_vgac_" + case)
    op = [l for l in log.splitlines() if l.startswith("RES op")]
    if not op:
        return case, None
    o = {k: float(v) for k, v in (x.split("=") for x in op[0].split()[2:])}
    for l in log.splitlines():
        if l.startswith("RES g_"):
            o[l.split()[1]] = 20 * np.log10(float(l.split()[2]))
    return case, o


def main():
    a = sys.argv[1:]
    if a and a[0] == "gen":
        gen(); a = a[1:]
    cases = a or ["%s_%s_%s_3.3" % (m, r, t) for m in ("tt", "ss", "ff") for r in ("tt", "ss", "ff") for t in ("-20", "27", "85")]
    with ProcessPoolExecutor(14) as ex:
        res = dict(ex.map(one, cases))
    print("%-16s | gain dB v1: code 0 1 2 3 fix   | v2 b: code 0 1 2 3 fix        | v2 c: code 0 1 2 3 fix        | out v1 fix, b code 0, c fix, pcm, s1 | tail mA v1 b | unit ohm" % "corner")
    for c in cases:
        o = res[c]
        if o is None:
            print(c, "FAILED"); continue
        R = {k: -0.1 / o[k] for k in RS}
        print("%-16s | %s | %.2f %.2f %.2f, %.2f %.2f | %.2f %.2f | %.0f" % (c, " | ".join(" ".join("%5.2f" % o["g_" + k] for k in ST[i:i + 5]) for i in (0, 5, 10)),
              o["o_af"], o["o_ab0"], o["o_acf"], o["pcm"], o["s1"], -8e3 * o["it1"], -8e3 * o["it2"], R["rd0"]))
    ok = [res[c] for c in cases if res[c]]
    for k in ST:
        v = [o["g_" + k] for o in ok]; print("  %-4s %.2f ... %.2f dB (spread %.2f)" % (k, min(v), max(v), max(v) - min(v)))


if __name__ == "__main__":
    main()

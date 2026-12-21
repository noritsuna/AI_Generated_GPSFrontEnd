"""v2: the netlist the final checks work on.
The chip uses the macro gnss_afe_analog (no schematic SPI block; with the window comparators vc_win and the calibration pins),
the testbench tb_full uses gnss_afe_top (schematic SPI block, no vc_win).  text() = the tb_full netlist (model libraries,
testbench, gnss_afe_top and every lower subcircuit) + the subcircuits that only the macro has + the macro itself as a subcircuit."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run


def text():
    t = open(run.netlist("tb_full")).read(); m = open(run.netlist("gnss_afe_analog")).read()
    have = set(x.lower() for x in re.findall(r"^\.subckt\s+(\S+)", t, re.M | re.I)); add = []
    for s in re.finditer(r"^\.subckt\s+(\S+).*?^\.ends[^\n]*\n", m, re.M | re.S | re.I):
        if s.group(1).lower() not in have:
            add.append(s.group(0))
    a = m.index("**.subckt gnss_afe_analog"); b = m.index("**.ends", a); top = m[a:b].replace("\n*+", " ").split("\n")
    add.append(".subckt " + " ".join(top[0].split()[1:]) + "\n" + "\n".join(l for l in top[1:] if l.strip() and not l.startswith("*")) + "\n.ends\n")
    return t[:t.rindex(".end")] + "\n".join(add) + ".end\n"


if __name__ == "__main__":
    t = text(); print(len(t), re.findall(r"^\.subckt\s+(\S+)", t, re.M)[-3:])

"""v2: does the first IF stage load the mixer more than in v1?  LNA + mixer (schematic, ideal 8-phase LO/2, tb_rx) with
  none  no load at the mixer outputs (tb_rx as it is)
  v1    the first stage of the v1 chain (vga + bias_if) on I and Q
  v2    the first stage of the v2 chain (vgac + bias_iq) on I and Q, its outputs loaded with the filter input resistors
at gain code 0 and 3 of that stage, for an IF of 4.092 and of 7.0 MHz (RF = LO + IF, 1 mV EMF).
-> conversion gain from the source EMF to the differential mixer output, I/Q phase.   usage: rx_load.py  -> doc/v2/rx_load.log (stdout)"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run
FLO = 2 / 1272.809e-12; ARF = 1e-3
LOAD = {"none": "",
        "v1": "XBIF pb nbif pbif vdd 0 bias_if\nXV1I ifip ifin g g nbif a1ip a1in vdd 0 vga\nXV1Q ifqp ifqn g g nbif a1qp a1qn vdd 0 vga\n" + "".join("CL%s %s 0 100f\n" % (n, n) for n in ("a1ip", "a1in", "a1qp", "a1qn")),
        "v2": "XBI pb nb nbif pbif nbv pcm vdd 0 bias_iq\nXV1I ifip ifin g g nbv pcm a1ip a1in vdd 0 vgac\nXV1Q ifqp ifqn g g nbv pcm a1qp a1qn vdd 0 vgac\nVVG vg 0 1.19\n"
              + "".join("RF%s %s vg 4.89k\n" % (n, n) for n in ("a1ip", "a1in", "a1qp", "a1qn"))}


def subckts(*tbs):
    out, have = [], set()
    for tb in tbs:
        s = open(run.netlist(tb)).read()
        for m in re.finditer(r"^\.subckt\s+(\S+).*?^\.ends[^\n]*\n", s, re.M | re.S | re.I):
            if m.group(1).lower() not in have:
                have.add(m.group(1).lower()); out.append(m.group(0))
    return "".join(out)


def deck(load, g, fif, subs):
    s = open(os.path.join(run.NET, "tb_rx.spice")).read()
    top = s[s.index("**.subckt tb_rx"):s.index("**** begin user")].split("\n", 1)[1]
    top = top.replace("sin(0 ARF 1575.42e6)", "sin(0 %g %.6e)" % (ARF, FLO + fif))
    lib = "\n".join(l for l in s.splitlines() if l.strip().startswith((".include", ".lib")))
    tag = "rxload_%s_%d_%.0f" % (load, g, fif / 1e3); fn = os.path.join(run.SIM, "v2", tag)
    ctl = ".option method=gear\n.control\nset num_threads=1\ntran 5p 1.0u 0 5p\nlinearize v(ifip) v(ifin) v(ifqp) v(ifqn)\nwrdata %s v(ifip)-v(ifin) v(ifqp)-v(ifqn)\n.endc\n" % fn
    return tag, fn, "* %s\n%s\n%sVG g 0 %g\n%s%s%s.end\n" % (tag, lib, top, 3.3 if g else 0, LOAD[load], ctl, subs)


def go(job):
    load, g, fif, (tag, fn, t) = job
    run.ngspice(t, "v2_" + tag, timeout=40000)
    d = np.loadtxt(fn); tt = d[:, 0]; m = tt >= 0.3e-6; x = tt[m] - 0.3e-6
    M = np.stack([np.cos(2 * np.pi * fif * x), np.sin(2 * np.pi * fif * x), np.ones(m.sum()), x], 1)
    ki = np.linalg.lstsq(M, d[m, 1], rcond=None)[0]; kq = np.linalg.lstsq(M, d[m, 3], rcond=None)[0]
    ai, aq = complex(ki[0], -ki[1]), complex(kq[0], -kq[1])
    return "%-5s stage gain code %d, IF %.3f MHz: conversion gain I %.2f dB, Q %.2f dB, Q - I phase %+.1f deg" % (
        load, 3 if g else 0, fif / 1e6, 20 * np.log10(abs(ai) / ARF), 20 * np.log10(abs(aq) / ARF), np.degrees(np.angle(aq / ai)))


if __name__ == "__main__":
    subs = subckts("tb_rx", "tb_ifiq", "tb_if")
    jobs = [(l, g, f, deck(l, g, f, subs)) for f in (4.092e6, 7.0e6) for l, g in (("none", 0), ("v1", 0), ("v1", 1), ("v2", 0), ("v2", 1))]
    with ThreadPoolExecutor(5) as ex:
        for r in ex.map(go, jobs):
            print(r, flush=True)

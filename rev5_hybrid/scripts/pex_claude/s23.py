"""RF input match with the present and the fixed rf_gm PEX (2026-12-08): the four recommended matching cases of rf.py.
LOAD=1: Gm outputs terminated as in the chip (200 ohm to 0.785 V each; rf.py leaves them open).
usage: [R5=...] [LOAD=1] s23.py [corner ...]"""
import rf, os, sys
ver = "fix" if "gmfix" in rf.R5 else "cur"; LOAD = os.environ.get("LOAD"); orig = rf.ng
if LOAD: rf.ng = lambda deck, tag, *a: orig(deck.replace(".control", "VGMT gm_t 0 0.785\nRGMTP gmp gm_t 200\nRGMTN gmn gm_t 200\n.control", 1), tag, *a)
for lbw, lg, cext, lext in ((1.5, 0.0, 1.8, 3.6), (1.5, 0.5, 1.8, 3.3), (1.0, 0.5, 1.8, 3.9), (2.0, 0.5, 2.0, 2.7)):
    for c in sys.argv[1:] or ("tt", "ss", "ff"):
        print(f"{ver}{' load' if LOAD else ''} Lbw {lbw} Lg {lg} C {cext} L {lext} {c}: {rf.fmt(rf.case(c, lbw, cext, lext, lg, tag='s23_' + ver + (LOAD or '')))}", flush=True)

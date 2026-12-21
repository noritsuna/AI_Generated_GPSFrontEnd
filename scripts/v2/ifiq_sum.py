"""min / max of the values in an ifiq_ac.py pvt log.  usage: ifiq_sum.py <log> [<log> ...]"""
import re, sys
KEY = [("gain 4.092 MHz, dB", r"g\(4.092\)\s+(\S+) dB"), ("-3 dB low, MHz", r"-3 dB\s+(\S+?)\.\."), ("-3 dB high, MHz", r"-3 dB\s+\S+?\.\.(\S+) MHz"),
       ("3.0-5.2 MHz min, dB", r"3.0-5.2 MHz\s+(\S+?)\.\."), ("image -4.092, dB", r"image -4.092:\s+(\S+) dB"), ("alias +20.46, dB", r"alias \+20.46:\s+(\S+),"),
       ("input noise, nV/rtHz", r"input noise\s+(\S+) nV"), ("output level, V", r"\| out\s+(\S+) V"), ("filter level, V", r"filter\s+(\S+) V"),
       ("pcm, V", r"pcm\s+(\S+) V"), ("code", r"code\s+(\d+):"), ("supply, mA", r"(\S+) mA")]
for f in sys.argv[1:]:
    L = [l for l in open(f) if "g(4.092)" in l]; print("%s: %d cases" % (f, len(L)))
    for n, p in KEY:
        v = [(float(m.group(1)), l.split()[0]) for l in L for m in [re.search(p, l)] if m]
        if v:
            print("  %-22s min %7.2f %-26s max %7.2f %s" % (n, min(v)[0], min(v)[1], max(v)[0], max(v)[1]))

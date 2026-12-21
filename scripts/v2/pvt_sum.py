"""min / max of every value in a cbpf_ac.py log.  usage: pvt_sum.py <log>"""
import re, sys
import numpy as np
pat = re.compile(r'(\S+)\s+g\(4.092\)\s+(\S+) dB, peak\s+(\S+) at\s+(\S+) MHz, -3 dB\s+(\S+)\.\.(\S+) MHz, 3.0-5.2 MHz\s+(\S+?)\.\.(\S+) dB, 2.0-6.2 MHz\s+(\S+?)\.\.(\S+) dB \| image -4.092:\s+(\S+) dB, alias \+20.46:\s+(\S+), -12.276:\s+(\S+) dB \| out noise\s+(\S+) nV/rtHz \(in\s+(\S+)\) \| out (\S+) V, x1 (\S+) V, (\S+) mA')
rows = [pat.match(l).groups() for l in open(sys.argv[1]) if pat.match(l)]
nm = ["gain 4.092 MHz, dB", "peak, dB", "peak at, MHz", "-3 dB low, MHz", "-3 dB high, MHz", "3.0-5.2 MHz min, dB", "3.0-5.2 MHz max, dB", "2.0-6.2 MHz min, dB", "2.0-6.2 MHz max, dB",
      "image -4.092, dB", "alias +20.46, dB", "alias -12.276, dB", "out noise, nV/rtHz", "in noise, nV/rtHz", "output level, V", "x1, V", "supply, mA"]
print("%d cases" % len(rows))
for i, n in enumerate(nm):
    v = [float(r[i + 1]) for r in rows]
    print("%-20s min %7.2f %-24s max %7.2f %s" % (n, min(v), rows[int(np.argmin(v))][0], max(v), rows[int(np.argmax(v))][0]))

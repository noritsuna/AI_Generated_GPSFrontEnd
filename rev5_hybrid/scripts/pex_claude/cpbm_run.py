"""driver: start-up Monte Carlo of the cp_r5 bias (cpbm.py) over corners, ramps and seeds; results in cpbm_all.out"""
import subprocess, os, sys
from multiprocessing.pool import ThreadPool
HERE = os.path.dirname(os.path.abspath(__file__)); N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
jobs = [(c, tr, T, s) for c in ("tt", "ss", "ff", "ttc", "ssc", "ffc") for tr, T in (("1u", "50e-6"), ("1m", "5e-3")) for s in range(1, N+1)]
def run(j):
    c, tr, T, s = j
    r = subprocess.run([sys.executable, "cpbm.py", c, tr, T], cwd=HERE, env={**os.environ, "SEED": str(s)}, capture_output=True, text=True)
    return (r.stdout.strip().splitlines() or ["seed %d %s ramp %s FAILED %s" % (s, c, tr, r.stderr[-200:].replace("\n", " "))])[-1]
with open(os.path.join(HERE, "cpbm_all.out"), "w") as f:
    for line in ThreadPool(4).imap(run, jobs): f.write(line + "\n"); f.flush()

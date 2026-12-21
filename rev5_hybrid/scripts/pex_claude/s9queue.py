"""queue for the long whole-macro runs (s9.py): starts the next line of s9queue.txt whenever fewer than MAXJ s9 simulations
are running.  Line format:  name | ENV1=.. ENV2=.. | arguments of s9.py     (the file may be extended while the queue runs)"""
import subprocess, time, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MAXJ = int(sys.argv[1]) if len(sys.argv) > 1 else 4; started = 0
def running():
    r = subprocess.run(["pgrep", "-fc", r"[n]gspice -b .*/s9_"], capture_output=True, text=True); return int(r.stdout.strip() or 0)
while True:
    jobs = [l.strip() for l in open(os.path.join(HERE, "s9queue.txt")) if l.strip() and not l.startswith("#")]
    if started < len(jobs) and running() < MAXJ:
        name, env, args = [x.strip() for x in jobs[started].split("|")]
        e = {**os.environ, **dict(kv.split("=", 1) for kv in env.split())}
        subprocess.Popen([sys.executable, "s9.py"] + args.split(), cwd=HERE, env=e, stdout=open(os.path.join(HERE, f"s9q_{name}.out"), "w"), stderr=subprocess.STDOUT, start_new_session=True)
        print(time.strftime("%m-%d %H:%M"), "started", jobs[started], flush=True); started += 1; time.sleep(120); continue
    if started >= len(jobs) and running() == 0 and os.path.exists(os.path.join(HERE, "s9queue.end")): break
    time.sleep(60)

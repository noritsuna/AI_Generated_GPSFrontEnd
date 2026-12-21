import sys; sys.path.insert(0,'/home/noritsuna/GPS/inductor/verify_20261212/scripts')
from rdc import solve
for v in ['orig','fix']:
    g=f'/tmp/claude-1000/s/130916660168/scratchpad/fix/vco3t_{v}.gds'
    P1=('M5',-13,-126,-3,-124); P2=('M5',3,-126,13,-124); CT=('M5',-5,124,5,126)
    for mt,rm5 in [('11K',0.04),('30K',0.011)]:
        rs={'M3':0.09,'M4':0.09,'M5':rm5}
        a=solve(g,P1,CT,rs); b=solve(g,P2,CT,rs); c=solve(g,P1,P2,rs)
        print(f'{v} {mt}: P1-P2 {c:.3f}  P1-CT {a:.3f}  P2-CT {b:.3f}  diff {(b/a-1)*100:+.1f}%')

import sys; sys.path.insert(0,'/home/noritsuna/GPS/inductor/verify_20261212/scripts')
from rdc import solve
base='/home/noritsuna/GPS/inductor/out/'
for mt,rm5 in [('11K',0.040),('30K',0.011)]:
    rs={'M3':0.09,'M4':0.09,'M5':rm5}
    P1=('M5',-13,-126,-3,-124); P2=('M5',3,-126,13,-124); CT=('M5',-5,124,5,126)
    v=base+'vco_oct_sym_3t.gds'
    print(mt,'VCO P1-P2 %.3f'%solve(v,P1,P2,rs),' P1-CT %.3f'%solve(v,P1,CT,rs),' P2-CT %.3f'%solve(v,P2,CT,rs))
    print(mt,'LNA P1-P2 %.3f'%solve(base+'lna_oct_single_3t.gds',P1,P2,rs))

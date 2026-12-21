import sys, math, json, klayout.db as db
L=dict(COMP=(22,0),PP=(31,0),CO=(33,0),M1=(34,0),V1=(35,0),M2=(36,0),V2=(38,0),M3=(42,0),V3=(40,0),M4=(46,0),V4=(41,0),M5=(81,0),PAD=(37,0),
       M1B=(34,5),M2B=(36,5),M3B=(42,5),M4B=(46,5),M5B=(81,5),INDMK=(151,5),NDMY=(111,5))
def run(f):
    ly=db.Layout(); ly.read(f); t=ly.top_cells()[0]; dbu=ly.dbu
    R={}
    for k,(l,d) in L.items():
        li=ly.find_layer(l,d); R[k]=db.Region(t.begin_shapes_rec(li)).merged() if li is not None else db.Region()
    res={'file':f.split('/')[-1]}
    # grid / angle
    offgrid=0; badang=0; nv=0
    for k in R:
        for p in R[k].each():
            for e in p.each_edge():
                for pt in (e.p1,):
                    nv+=1
                    if pt.x%5 or pt.y%5: offgrid+=1
                dx,dy=abs(e.dx()),abs(e.dy())
                if not(dx==0 or dy==0 or dx==dy): badang+=1
    res['vertices']=nv; res['offgrid_5nm']=offgrid; res['non_0_45_90_edges']=badang
    # widths/spaces
    um=lambda x:int(round(x/dbu))
    def minw(r,lo,hi):
        a,b=lo,hi
        if r.width_check(um(b)).count()==0: return '>=%.2f'%b
        while b-a>0.01:
            m=(a+b)/2
            if r.width_check(um(m)).count(): b=m
            else: a=m
        return round(a,2)
    def mins(r,lo,hi):
        a,b=lo,hi
        if r.space_check(um(b)).count()==0: return '>=%.2f'%b
        while b-a>0.01:
            m=(a+b)/2
            if r.space_check(um(m)).count(): b=m
            else: a=m
        return round(a,2)
    for k in ['M5','M4','M3','M1']:
        if R[k].is_empty(): continue
        res[k+'_minW']=minw(R[k],0.1,12); res[k+'_minS']=mins(R[k],0.1,12)
        # MSLOT: any area wider than 30um in both directions -> shrink by 15
        res[k+'_wider30']=R[k].sized(-um(15.0)).count()
        res[k+'_bbox']=str(R[k].bbox().to_dtype(dbu))
    # via sizes / enclosure
    for v,lo,hi,enc_lo,enc_hi in [('V4','M4','M5',0,0),('V3','M3','M4',0,0)]:
        if R[v].is_empty(): continue
        sizes=set()
        for p in R[v].each():
            b=p.bbox(); sizes.add((round(b.width()*dbu,3),round(b.height()*dbu,3)))
        res[v+'_sizes']=str(sizes); res[v+'_count']=R[v].count()
        for m in (lo,hi):
            # minimum enclosure
            e=None
            for x in [0.40,0.30,0.20,0.10,0.06,0.0]:
                if (R[v].sized(um(x))-R[m]).is_empty(): e=x;break
            res[f'{v}_enc_by_{m}>=']=e
            res[f'{v}_outside_{m}']=(R[v]-R[m]).count()
    for v,lo,hi in [('CO','COMP','M1')]:
        if R[v].is_empty(): continue
        res['CO_outside_COMP']=(R[v]-R['COMP']).count(); res['CO_outside_M1']=(R[v]-R['M1']).count()
    # blk coverage of all metal
    allm=R['M1']+R['M2']+R['M3']+R['M4']+R['M5']
    for b in ['M1B','M2B','M3B','M4B','M5B']:
        res[b+'_margin_min']=None
        if R[b].is_empty(): res[b]='MISSING';continue
        for x in [20,15,10,8,5,2,0]:
            if (allm.sized(um(x))-R[b]).is_empty(): res[b+'_margin_min']=x;break
    res['INDMK_bbox']=str(R['INDMK'].bbox().to_dtype(dbu))
    res['NDMY']=R['NDMY'].count()
    res['PAD']=R['PAD'].count()
    return res,R,ly,t
if __name__=='__main__':
    for f in sys.argv[1:]:
        r,_,_,_=run(f); print(json.dumps(r,indent=1,ensure_ascii=False))

"""Read-only checks on the public Study.zip, using only standard Python.
Use python check_inputs.py MATLAB/Study.zip. Output is JSON on stdout.
No archive members are executed. This check does not rerun the optimiser.
"""
from pathlib import Path
import csv, io, hashlib, json, statistics, sys, zipfile

def check(ok, what):
    if not ok:
        raise ValueError(what)

def audit(archive):
    x=zipfile.ZipFile(archive)
    def data(s):
        m=[n for n in x.namelist() if n.split('/')[-1]==s]
        check(len(m)==1, s)
        return x.read(m[0]).decode('utf-8-sig')
    def rows(s):
        return list(csv.DictReader(io.StringIO(data(s))))
    p=rows('p75_merged_anonymous_evidence.csv')
    pairs=[(float(r['PV_DC_kWp']),float(r['Inverter_AC_kW'])) for r in p
           if r['KnownPV']=='1' and r['KnownInverter']=='1' and float(r['PV_DC_kWp'])>0]
    ranges=[[min(u),max(u)] for u in zip(*pairs)]
    check(ranges==[[5.04,7.68],[4.,6.]],'Evidence ranges')
    cost=rows('p75_empirical_cost_model.csv')
    c1,c2=cost
    coeff=[float(r[k])*float(r['QuotationScaleQ50']) for r,k in
           [(c1,'CoefPV_RM_per_kWp'),(c1,'CoefInverter_RM_per_kW'),
            (c2,'CoefBESSEnergy_RM_per_kWh'),(c2,'CoefBESSPower_RM_per_kW')]]
    rep=rows('P711_Final_Representative_Replay.csv')
    pts=rows('P711_Final_Pareto_Points_FullPrecision.csv')
    check((len(rep),len(pts))==(9,12801),'Record counts')
    out=[]
    for item in rep:
        design=list(map(float,item['PhysicalDecision'].strip('[]').split()))
        matching=[r for r in pts if r['RunID']==item['RunID'] and
                  all(abs(u-float(r[k]))<1e-10 for u,k in zip(design,
                   ('PV_DC_kWp','Inverter_AC_kW','BESS_UsableEnergy_kWh','BESS_ContinuousPower_kW')))]
        check(len(matching)==1,item['RunID'])
        r=matching[0]
        case=r['ScenarioID'].split('_')[0]
        pool=[q for q in pts if q['ScenarioID']==r['ScenarioID']]
        points=[(float(q['NPC_adjusted_RM']),-float(q['SSR'])) for q in pool]
        ideal=[min(a) for a in zip(*points)]
        spread=[max(a)-min(a) for a in zip(*points)]
        fn={'MinimumNPC':lambda u:u[0], 'MaximumSSR':lambda u:u[1],
            'NormalisedCompromise':lambda u:sum(((u[j]-ideal[j])/spread[j])**2 for j in (0,1))}[item['Selection']]
        value=fn((float(r['NPC_adjusted_RM']),-float(r['SSR'])))
        check(abs(value-min(map(fn,points)))<1e-9,item['RunID']+' selection')
        status=['below' if u<lo else 'above' if u>hi else 'within'
                for u,(lo,hi) in zip(design,ranges)]
        check(status==(['above','within'] if item['Selection']=='MaximumSSR' else ['below','below']),item['RunID']+' ranges')
        out.append(dict(regime=case,role=item['Selection'],run=item['RunID'],x=design,
                        Q50_capital_RM=round(sum(t*v for t,v in zip(coeff,design)),2),
                        NPC_RM=float(r['NPC_adjusted_RM']),SSR_pct=float(r['SSR'])*100,
                        PV_evidence=status[0],inverter_evidence=status[1]))
    fx=json.loads(data('fixed_design_tariff_replay.json'))['Results']
    check(len(fx)==3 and all(q['X']==[7.08,5,5,2.5] for q in fx),'Reference ratings')
    check(len({(q['GridImport10_kWh'],q['SSR10']) for q in fx})==1,'Fixed-design energy identity')
    dups=rows('duplicate_diagnostics.csv')
    check(len(dups)==540,'Duplicate diagnostics')
    medians={a:statistics.median(int(r['UniqueEvaluatedDesignsExact']) for r in dups if r['AlgorithmID']==a)
             for a in sorted(set(r['AlgorithmID'] for r in dups))}
    return dict(
                
                evidence_rows=len(p),known_positive_PV_inverter_rows=len(pairs),
                distinct_pairs=len(set(pairs)),ranges_PV_kWp_inverter_kWac=ranges,
                PV_inverter_and_BESS_fit_rows=[int(i['KnownPowerFitRows']) for i in cost],
                Q50_coefficients=coeff,verified_selections=out,fixed_replay=fx,
                median_distinct_repaired_vectors_per_run=medians)

if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))

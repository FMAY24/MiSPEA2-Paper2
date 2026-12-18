"""Reproduce the paired gains in Section 3.4 from the compact table. Python 3.10+."""
from pathlib import Path
import csv, statistics, sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile
root=Path(__file__).resolve().parent
def read(stem):
    with (root/'reproduce/results'/(stem+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
scores=read('recalculated_metrics')
assert len(scores)==540
gains=[];details=[];counts={}
for test in read('focal_comparisons'):
    metric=test['Metric']
    if metric=='Runtime_s':continue
    label={'NormalizedHV':'HV','LOO_IGDPlus':'IGDplus'}[metric]
    prefix={k:test[k] for k in ('Tariff','Metric','Contrast','Method','Control')}
    def get(role):
        pts=[q for q in scores if q['Method']==test[role] and q['Tariff']==test['Tariff']]
        assert len(pts)==30
        return {int(q['Seed']):q for q in pts}
    a,b=get('Method'),get('Control')
    assert a.keys()==b.keys()==set(range(75201,75231))
    samples=[]
    for seed in sorted(a):
        va,vb=float(a[seed][label]),float(b[seed][label])
        d=va-vb if label=='HV' else vb-va
        details.append(dict(**prefix,Seed=seed,Method_run=a[seed]['RunID'],Control_run=b[seed]['RunID'],
            Method_value=va,Control_value=vb,Preferred_difference=d))
        samples.append(d)
    samples.sort()
    wins=sum(v>0 for v in samples);ties=samples.count(0)
    nz=statistics.median(x for x in samples if x!=0)
    assert abs(nz-float(test['Median_preferred']))<1e-12
    gains.append(dict(**prefix,Pairs=len(samples),Better=wins,Tied=ties,Worse=30-wins-ties,
        Q25_all=samples[7],Median_all=statistics.median(samples),Q75_all=samples[22],
        Median_nonzero=nz,Rank_biserial=test['Effect'],Raw_p=test['P'],Holm_p=test['P_Holm'],Decision=test['Favoured']))
    if test['Contrast']=='Added package' and test['Tariff']=='SELCO':
        counts[label]=(wins,ties,round(nz,5))
assert counts=={'HV':(26,0,0.00387),'IGDplus':(24,0,0.00127)}
assert len(gains)==36 and len(details)==1080
output=root/'Paired_results';output.mkdir(exist_ok=True)
for s,rows in [('differences',details),('summary',gains)]:
    with (output/(s+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('PASS. Reconstructed 36 paired contrasts of 30 seeds and checked both matched-start counts against the recorded values.')


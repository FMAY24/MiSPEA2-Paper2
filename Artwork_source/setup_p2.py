from pathlib import Path
import csv
import pymupdf as pm
base=Path(__file__).resolve().parent
work=base/'work'
work.mkdir(exist_ok=True)
def records(key):
    with (base/'data'/(key+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
direct,curves,final,selections=map(records,['direct','curves','final','selections'])
assert len(final)==12801 and len(selections)==9 and len(curves)==144
for q in selections:
 a=[v for v in final if v['RunID']==q['RunID']and abs(float(v['SSR'])-float(q['SSR_fraction']))<1e-12 and abs(float(v['NPC_adjusted_RM'])-float(q['Adjusted_NPC_RM']))<1e-6]
 assert a and any(all(abs(float(x[i])-float(q[j]))<1e-8 for i,j in zip(['PV_DC_kWp','Inverter_AC_kW','BESS_UsableEnergy_kWh','BESS_ContinuousPower_kW'],['PV_DC_kWp','Shared_inverter_kW_AC','Catalogue_battery_energy_kWh','Continuous_battery_power_kW_DC'])) for x in a)
fid=base/'Figures';fid.mkdir(exist_ok=True)
shades=['#185893','#a24d0b','#008063','#884680','#5a597a','#af2c26']
names=['NSGA-II','PESA-II','MOPSO','SPEA2','Seeded SPEA2','MiSPEA2']
alg=['NSGAII','PESAII','MOPSO','SPEA2','SeededSPEA2P711','MiSPEA2P711']
scens=['NEM','SELCO','ATAP']; full=['Legacy NEM','SELCO','Solar ATAP']


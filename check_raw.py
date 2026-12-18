"""Optional HDF5 check of all final MAT populations. Requires h5py and numpy."""
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile
import io, csv, h5py
import numpy as np

if not __debug__:
    raise RuntimeError("Run without -O")
root = Path(__file__).resolve().parent
def records(key):
    with (root/'reproduce'/'inputs'/(key+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

ledger = {r['RunID']:r for r in records('ledger')}
cols = ['PV_DC_kWp','Inverter_AC_kW','BESS_UsableEnergy_kWh',
        'BESS_ContinuousPower_kW','NPC_adjusted_RM','SSR']
fronts = defaultdict(list)
for row in records('fronts'):
    fronts[row['RunID']].append(tuple(float(row[c]) for c in cols))

def reconstruct(group):
    x = group['FinalDecisions'][()].T
    f = group['FinalObjectives'][()].T
    c = group['FinalConstraints'][()].T
    feasible = (np.isfinite(x).all(axis=1) & np.isfinite(f).all(axis=1)
                & (np.maximum(c,0).sum(axis=1) <= 1e-10) & (f[:,0]<1e11))
    # First occurrence of each objective pair followed by a two-objective sweep.
    pairs = {}
    for v, obj in zip(x[feasible], f[feasible]):
        pairs.setdefault(tuple(obj),tuple(v))
    best = float("inf")
    result = []
    for (cost,neg_ssr), v in sorted(pairs.items()):
        if neg_ssr < best:
            best = neg_ssr
            result.append(v+(cost,-neg_ssr))
    return result

seen=set()
for part in sorted((root/'MATLAB'/'raw').glob('*.zip')):
    with ZipFile(part) as z:
        for m in z.namelist():
            run=Path(m).stem
            assert run not in seen and run in ledger,run
            with h5py.File(io.BytesIO(z.read(m)), 'r') as h:
                g=h['output']
                assert int(g['CompletedFE'][0,0])==192,run
                assert int(g['Seed'][0,0])==int(ledger[run]['Seed']),run
                assert reconstruct(g)==fronts[run],run
            seen.add(run)
assert len(seen)==540 and seen==set(fronts)==set(ledger)
assert sum(map(len,fronts.values()))==12801
print('PASS: 540 raw MAT final populations agree with all 12,801 exported designs and both objectives.')


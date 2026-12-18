"""Read-only verification for MiSPEA2 Paper 2. Standard Python 3.10+."""
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

if not __debug__ or sys.version_info < (3,10):
    raise SystemExit("Use Python 3.10 or later without -O")
root=Path(__file__).resolve().parent
def rows(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def digest(b):
    return hashlib.sha256(b).hexdigest()
def execute(cwd,*args):
    return subprocess.run([sys.executable,'-B',*args],cwd=cwd,check=True,
                          stdout=subprocess.PIPE,encoding='utf-8',errors='replace').stdout

for line in (root/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
    expected,name=line.split('  ',1)
    assert digest((root/name).read_bytes())==expected, name
print('Public checksums match.')
official={r['File']:r['Registered_SHA256'] for r in rows('reproduce/inputs/production_hashes.csv')}
assert len(official)==596
inventory={r['Path']:r for r in rows('MATLAB/Study_inventory.csv')}
matched=set()
with ZipFile(root/'MATLAB/Study.zip') as z:
    assert sorted(inventory)==sorted(z.namelist())
    for k,v in inventory.items():
        content=z.read(k)
        assert len(content)==int(v['Bytes']) and digest(content)==v['SHA256'],k
        if digest(content)==official.get(Path(k).name): matched.add(Path(k).name)
    dependencies=rows('MATLAB/runtime_dependency_map.csv')
    for r in dependencies:
        k=r['PackagePath']
        if not k.startswith('external/'):
            assert inventory[k]['SHA256']==r['PackageSHA256'].lower(), k
    assert len(dependencies)==116 and sum(r['PackagePath'].startswith('external/') for r in dependencies)==34
assert len(matched)==55
runs={r['RunID']+'.mat':r for r in rows('reproduce/inputs/ledger.csv')}
seen=set()
parts=sorted((root/'MATLAB/raw').glob('*.zip'))
assert len(parts)==18
for part in parts:
    with ZipFile(part) as z:
        assert len(z.namelist())==30 and len({runs[k]['Seed'] for k in z.namelist()})==30
        for k in z.namelist():
            r=runs[k]
            assert part.stem==r['ScenarioID'].split('_')[0]+'_'+r['AlgorithmID']
            assert k not in seen and digest(z.read(k))==official[k],k
            seen.add(k)
assert len(seen)==540 and set(runs)==seen
assert set(official)-(seen|matched)=={'P711_Code_Input_Manifest_SHA256.csv'}
print('All 540 original MAT digests and 55 study records match. The remaining manifest has relative paths.')

# Rebuild in a temporary copy so the archived tables remain unchanged.
with tempfile.TemporaryDirectory() as tmp:
    wd=Path(tmp)
    for f in ['reproduce/verify.py','reproduce/SHA256SUMS.txt','paired_spread.py']:
        (wd/f).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/f,wd/f)
    shutil.copytree(root/'reproduce/inputs',wd/'reproduce/inputs')
    print(execute(wd,'reproduce/verify.py').strip())
    print(execute(wd,'paired_spread.py').strip())
    n=0
    for folder in ['reproduce/results','Paired_results']:
        for src in (root/folder).iterdir():
            if src.suffix not in ['.csv','.json']: continue
            dst=wd/folder/src.name
            old=src.read_text(encoding='utf-8-sig')
            new=dst.read_text(encoding='utf-8-sig')
            if src.suffix=='.json':
                assert json.loads(old)==json.loads(new),src.name
            else:
                assert old==new,src.name
            n+=1
    assert n==16
assert json.loads(execute(root,'Methods/check_inputs.py','MATLAB/Study.zip'))==json.loads(
    (root/'Methods/input_checks.json').read_text(encoding='utf-8'))
print('PASS: 16 regenerated result files and the equipment, selection and reference-design checks agree.')
print('This verifies archived evidence. The stochastic search was not run.')


"""GWP sweep v2 (corrected teammate config: config_fully_modified.zip).

For each GWP level (100% = 40 000 ktCO2-eq/yr): order-2 PCE on the 9-parameter
stochastic space, then one deterministic run at the design_space nominal values.
Results go to new folders (uq_gwp_v2_<pct>) so stale v1 samples are never reused.
Expects step2_uq/config/gwp_sweep_v2/Resources.csv in Data/2035/ and the v2
design_space / stochastic_space in rheia/CASES/ENERGYSCOPE/.
"""
import json
import os
import shutil
import time

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
os.environ.setdefault('MPLBACKEND', 'Agg')

from amplpy import modules
modules.load()
import rheia
import rheia.UQ.uncertainty_quantification as rheia_uq
import rheia.CASES.ENERGYSCOPE.uq_estd as uq_estd

CASE = os.path.join(os.path.dirname(rheia.__file__), 'CASES', 'ENERGYSCOPE')
CONFIG = os.path.join(CASE, 'config_ref_UQ.yaml')
LEVELS = [(50000, '125'), (40000, '100'), (30000, '75'), (20000, '50'), (10000, '25'), (0, '0')]


def set_gwp(gwp):
    with open(CONFIG) as f:
        cfg = yaml.safe_load(f)
    cfg['GWP_limit'] = int(gwp)
    with open(CONFIG, 'w') as f:
        yaml.dump(cfg, f)


# nominal values of the stochastic parameters, from the v2 design_space
nominal = {}
stoch = [l.split(',')[0] for l in open(os.path.join(CASE, 'stochastic_space.csv')) if l.strip()]
for line in open(os.path.join(CASE, 'design_space.csv')):
    name, _, val = line.strip().split(',')
    if name in stoch:
        nominal[name] = float(val)

for gwp, pct in LEVELS:
    set_gwp(gwp)
    run_dict = {'case': 'ENERGYSCOPE', 'n jobs': 1, 'pol order': 2,
                'objective names': ['cost'], 'objective of interest': 'cost',
                'sampling method': 'SOBOL', 'create only samples': False,
                'draw pdf cdf': [True, 100000], 'results dir': f'uq_gwp_v2_{pct}'}
    print(f"\n######## GWP {pct}% ({gwp} ktCO2) -> uq_gwp_v2_{pct} ########", flush=True)
    try:
        t = time.time()
        rheia_uq.run_uq(run_dict, design_space='design_space.csv')
        print(f"######## DONE {pct}% in {(time.time() - t) / 60:.1f} min ########", flush=True)
    except BaseException as e:
        print(f"######## LEVEL {pct}% FAILED: {type(e).__name__}: {e} ########", flush=True)

det = {}
for gwp, pct in LEVELS:
    set_gwp(gwp)
    try:
        det[pct] = float(uq_estd.run_ESTD_UQ([[0, dict(nominal)], f'det_gwp_v2_{pct}']))
        print(f"######## DET {pct}% = {det[pct]:.0f} ########", flush=True)
    except BaseException as e:
        print(f"######## DET {pct}% FAILED: {type(e).__name__}: {e} ########", flush=True)
os.makedirs('step2_uq/results/gwp_sweep_v2', exist_ok=True)
with open('step2_uq/results/gwp_sweep_v2/deterministic_nominal.json', 'w') as f:
    json.dump(det, f, indent=1)

# put back the canonical 2035 Resources.csv
if os.path.isfile('case_studies/Resources_2035_canonical.bak'):
    shutil.copy('case_studies/Resources_2035_canonical.bak', 'Data/2035/Resources.csv')
print("\n=== SWEEP V2 COMPLETE ===", flush=True)

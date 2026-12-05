import os, time, yaml
ROOT="/Users/sebastienfensie/Downloads/EnergyScope-EnergyScope.py/EnergyScope-EnergyScope.py"
os.chdir(ROOT)
os.environ.setdefault('MPLBACKEND','Agg')
from amplpy import modules; modules.load()
import rheia.UQ.uncertainty_quantification as rheia_uq

CONFIG = os.path.join(ROOT, ".venv/lib/python3.12/site-packages/rheia/CASES/ENERGYSCOPE/config_ref_UQ.yaml")
# 100% = 40000 ; on inclut 125% et on descend a 0%
LEVELS = [(50000,'125'), (40000,'100'), (30000,'75'), (20000,'50'), (10000,'25'), (0,'0')]

for gwp, pct in LEVELS:
    rdir = f'uq_gwp_{pct}'
    with open(CONFIG) as f: cfg = yaml.safe_load(f)
    cfg['GWP_limit'] = int(gwp)
    with open(CONFIG,'w') as f: yaml.dump(cfg, f)
    run_dict = {'case':'ENERGYSCOPE','n jobs':1,'pol order':2,
                'objective names':['cost'],'objective of interest':'cost',
                'sampling method':'SOBOL','create only samples':False,
                'draw pdf cdf':[True,100000],'results dir':rdir}
    print(f"\n######## GWP {pct}% ({gwp} ktCO2) -> {rdir} ########", flush=True)
    try:
        t=time.time()
        rheia_uq.run_uq(run_dict, design_space='design_space.csv')
        print(f"######## DONE {pct}% in {(time.time()-t)/60:.1f} min ########", flush=True)
    except BaseException as e:
        print(f"######## LEVEL {pct}% FAILED: {type(e).__name__}: {e} ########", flush=True)
print("\n=== SWEEP COMPLETE ===", flush=True)

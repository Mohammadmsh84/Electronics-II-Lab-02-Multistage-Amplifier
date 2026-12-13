from pathlib import Path
import os, subprocess, json, shutil
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT
LT=OUT/'ltspice'; RESULTS=OUT/'verification_recomputed'; RESULTS.mkdir(exist_ok=True)
NG=os.environ.get('NGSPICE_BIN') or shutil.which('ngspice')
if not NG: raise SystemExit('Install ngspice or set NGSPICE_BIN to its executable path.')
env=os.environ.copy()
common=(LT/'circuit.inc').read_text().replace('.include models.lib',f'.include "{LT}/models.lib"' )
def run(name,params,control):
 p=RESULTS/(name+'.cir')
 p.write_text(common+params+'\n.control\nset wr_singlescale\nset wr_vecnames\n'+control+'\nquit\n.endc\n.end\n')
 r=subprocess.run([str(NG),'-n','-b',str(p)],env=env,cwd=RESULTS,capture_output=True,text=True)
 (RESULTS/(name+'.log')).write_text(r.stdout+r.stderr)
 if r.returncode or 'Error:' in r.stdout:raise RuntimeError(name+' '+r.stdout[-2000:]+r.stderr[-2000:])

run('op','.param Ain=0 ACin=0','op\nprint v(b1) v(e1) v(x1) v(b2) v(c2) v(b3) v(e3) v(e4) v(out)\nprint @q1[ic] @q2[ic] @q3[ic] @q4[ic] @q1[ib] @q2[ib] @q3[ib] @q4[ib]')
run('ac','.param Ain=0 ACin=1','ac dec 200 10m 100Meg\nwrdata ac.txt v(out) v(b1) v(c2) v(b3) v(e3) i(vsense) i(v1)')
run('zout','.param Ain=0 ACin=0\nITEST 0 out AC 1','ac dec 200 10m 100Meg\nwrdata zout.txt v(out)')
run('small_signal','.param Ain=1m ACin=0','tran 1u 120m 100m 1u\nlet vce4=v(out)-v(e4)\nlet vcb4=v(out)-v(e3)\nwrdata small_signal.txt v(src) v(out) v(b1) v(c2) v(b3) v(e3) vce4 vcb4')

for ain in [.001,.010,.020,.025,.026,.02608,.02609,.030,.035,.040]:
 name=f'settled_{ain*1000:g}m'
 run(name,f'.param Ain={ain} ACin=0','tran 5u 20020m 20000m 5u\nlet vce4=v(out)-v(e4)\nlet vcb4=v(out)-v(e3)\nwrdata '+name+'.txt v(src) v(out) v(e4) vce4 vcb4')
 print(name,flush=True)
run('confirmation_26m','.param Ain=0.026 ACin=0','tran 2u 20020m 20000m 2u\nlet vce4=v(out)-v(e4)\nlet vcb4=v(out)-v(e3)\nwrdata confirmation_26m.txt v(src) v(out) v(e4) vce4 vcb4')
print('Verification complete:', RESULTS)

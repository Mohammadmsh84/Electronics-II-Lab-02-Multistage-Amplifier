from pathlib import Path
import json, re, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT;P=OUT/'verification';F=OUT/'figures'
import sys
if len(sys.argv)>1:P=Path(sys.argv[1]).resolve()
font_manager.fontManager.addfont(str(OUT/'fonts/Arad-Regular.ttf'))
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=OUT/'fonts/Arad-Regular.ttf').get_name(),'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'figure.dpi':150,'savefig.bbox':'tight'})
navy='#153552';teal='#008477';orange='#c87428'
def save(fig,name):fig.savefig(F/(name+'.png'),dpi=210);plt.close(fig)
a=np.loadtxt(P/'ac.txt',skiprows=1);fr=a[:,0];z=[a[:,j]+1j*a[:,j+1] for j in range(1,a.shape[1],2)]
g=np.abs(z[0]);idx=np.argmin(abs(fr-1000));base=np.abs(z[1]/z[5]);port=np.abs(-z[1]/z[6])
o=np.loadtxt(P/'zout.txt',skiprows=1);rout=np.hypot(o[:,1],o[:,2])
sim={'frequency':float(fr[idx]),'gain':float(g[idx]),'gain_db':float(20*np.log10(g[idx])),
 'phase_deg':float(np.angle(z[0][idx],deg=True)), 'rin_base':float(base[idx]),'rin_port':float(port[idx]),'rout':float(rout[idx]),
 'gain_cascode':float(abs((z[2]/z[1])[idx])),'gain_buffer':float(abs((z[4]/z[3])[idx])), 'gain_ce':float(abs((z[0]/z[4])[idx]))}
target=g[idx]/np.sqrt(2)
for key,sgn in [('f_low',1),('f_high',-1)]:
 crossings=np.where((g[:-1]<target)&(g[1:]>=target))[0] if sgn==1 else np.where((g[:-1]>=target)&(g[1:]<target))[0]
 ix=crossings[0];gs=np.log(g[ix:ix+2]);fs=np.log(fr[ix:ix+2])
 if sgn<0:gs=gs[::-1];fs=fs[::-1]
 sim[key]=float(np.exp(np.interp(np.log(target),gs,fs)))
s=(P/'op.log').read_text();nums={m.group(1).lower():float(m.group(2)) for m in re.finditer(r'^(.+?)\s*=\s*([-+\deE.]+)\s*$',s,re.M)}
ops=[]
for i,(b,e,c) in enumerate([('b1','e1','x1'),('b2','x1','c2'),('b3','e3','vcc'),('e3','e4','out')],1):
 d=dict(q=f'Q{i}',ic=nums[f'@q{i}[ic]'],ib=nums[f'@q{i}[ib]'],vb=nums['v('+b+')'],ve=nums['v('+e+')'],vc=10. if c=='vcc' else nums['v('+c+')'])
 d['vce']=d['vc']-d['ve'];d['vbe']=d['vb']-d['ve'];d['beta_dc']=d['ic']/d['ib'];ops.append(d)
sim['op']=ops
fig,axs=plt.subplots(2,1,figsize=(7.0,4.4),sharex=True)
axs[0].semilogx(fr,20*np.log10(g),color=navy,lw=1.8);axs[0].scatter([1000],[sim['gain_db']],color=teal,zorder=3)
axs[0].annotate(f"1 kHz: {sim['gain_db']:.3f} dB",(1000,sim['gain_db']),xytext=(40000,29),arrowprops={'arrowstyle':'-','color':teal})
axs[0].set(ylabel='Gain (dB)',ylim=(-20,47),title='Frequency response - ngspice verification')
axs[1].semilogx(fr,np.unwrap(np.angle(z[0]))*180/np.pi,color=teal,lw=1.7);axs[1].set(xlabel='Frequency (Hz)',ylabel='Phase (degrees)')
fig.tight_layout();save(fig,'verified_ac')
fig,axs=plt.subplots(1,2,figsize=(7.2,2.7))
use=(fr>=1)&(fr<=1e6)
axs[0].semilogx(fr[use],base[use]/1000,color=navy,label='Q1 base');axs[0].semilogx(fr[use],port[use]/1000,color=teal,label='Complete input port');axs[0].set(xlabel='Frequency (Hz)',ylabel='Input impedance magnitude (kOhm)',ylim=(0,90));axs[0].legend(fontsize=8)
axs[1].semilogx(o[use,0],rout[use]/1000,color=navy);axs[1].set(xlabel='Frequency (Hz)',ylabel='Output impedance magnitude (kOhm)',ylim=(4.5,4.8))
fig.tight_layout();save(fig,'verified_impedances')
ss=np.loadtxt(P/'small_signal.txt',skiprows=1);t=ss[:,0];ix=(t>=.115)&(t<=.120)
fig,axs=plt.subplots(3,1,figsize=(7,5.4),sharex=True)
axs[0].plot((t[ix]-.115)*1000,ss[ix,1]*1000,color=teal);axs[0].set(ylabel='Input (mV)',title='Small-signal transient - 1 mV peak, 1 kHz')
axs[1].plot((t[ix]-.115)*1000,ss[ix,4]-ss[:,4].mean(),color=navy,label='Cascode: V(c2) - mean');axs[1].plot((t[ix]-.115)*1000,ss[ix,6]-ss[:,6].mean(),color=orange,ls='--',label='Buffer: V(e3) - mean');axs[1].set(ylabel='AC voltage (V)');axs[1].legend(fontsize=8,loc='upper right')
axs[2].plot((t[ix]-.115)*1000,ss[ix,2]-ss[:,2].mean(),color=navy);axs[2].set(xlabel='Time within steady window (ms)',ylabel='Output AC (V)')
fig.tight_layout();save(fig,'verified_transient')

def metrics(file,start):
 a=np.loadtxt(file,skiprows=1);t=np.linspace(start+.001,start+.020,19001,endpoint=False);v=np.interp(t,a[:,0],a[:,2]);v0=v-v.mean()
 hs=np.array([abs(2/len(t)*np.dot(v0,np.exp(-2j*np.pi*1000*h*t))) for h in range(1,11)])
 return dict(vmax=float(a[:,2].max()),vmin=float(a[:,2].min()),vp=float(np.ptp(a[:,2])/2),symmetric_swing=float(min(a[:,2].max()-ops[-1]['vc'],ops[-1]['vc']-a[:,2].min())),thd=float(np.linalg.norm(hs[1:])/hs[0]*100),vce_min=float(a[:,4].min()),vcb_min=float(a[:,5].min()),mean=float(v.mean()),harmonics=hs.tolist())
rows=[]
for p in sorted(P.glob('settled*.txt')):
 amp=float(p.stem.removeprefix('settled_').removesuffix('m'))
 r=metrics(p,20.);r['ain_mv']=amp;rows.append(r)
rows.sort(key=lambda x:x['ain_mv']);sim['swing']=rows
with (P/'swing_summary.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['input_peak_mV','output_half_pp_V','symmetric_swing_V','THD_2_to_10_percent','VCE4_min_V','VCB4_min_V','output_min_V','output_max_V'])
 for r in rows:w.writerow([r['ain_mv'],r['vp'],r['symmetric_swing'],r['thd'],r['vce_min'],r['vcb_min'],r['vmin'],r['vmax']])
fig,axs=plt.subplots(2,1,figsize=(7,4.5),sharex=True)
for amp,color in [(25,teal),(26,navy),(35,orange)]:
 p=P/f'settled_{amp:g}m.txt'
 if not p.exists():continue
 a=np.loadtxt(p,skiprows=1);ix=a[:,0]>=20.016
 axs[0].plot((a[ix,0]-20.016)*1000,a[ix,2],color=color,lw=1.4,label=f'Input {amp} mV peak')
 axs[1].plot((a[ix,0]-20.016)*1000,a[ix,5],color=color,lw=1.3)
axs[0].set(ylabel='Output (V)',title='Swing and onset of saturation - settled ngspice verification');axs[0].legend(fontsize=8,loc='upper right')
axs[1].axhline(0,color='gray',lw=.8,ls='--');axs[1].set(xlabel='Time within steady window (ms)',ylabel='Q4 V(C)-V(B) (V)')
fig.tight_layout();save(fig,'verified_swing')
hs=np.array(metrics(P/'settled_1m.txt',20.)['harmonics']) if (P/'settled_1m.txt').exists() else np.array(metrics(P/'swing_01.0m.txt',.5)['harmonics'])
sim['fft_harmonics']=hs.tolist();sim['fft_thd']=float(np.linalg.norm(hs[1:])/hs[0]*100)
fig,axs=plt.subplots(1,2,figsize=(7.1,2.7))
p=P/'settled_1m.txt';aa=np.loadtxt(p,skiprows=1);tt=np.linspace(20.001,20.020,32768,endpoint=False);vv=np.interp(tt,aa[:,0],aa[:,2]);yy=np.fft.rfft(vv-vv.mean())*2/len(tt);ff=np.fft.rfftfreq(len(tt),d=tt[1]-tt[0]);sel=(ff>=200)&(ff<=10500)
axs[0].plot(ff[sel]/1000,20*np.log10(np.maximum(abs(yy[sel]),1e-12)),lw=.8,color=navy);axs[0].set(xlabel='Frequency (kHz)',ylabel='Amplitude (dBV peak)',title='Coherent FFT (19 cycles)');axs[0].set_xticks([1,2,3,5,7,10]);axs[0].set_ylim(-150,0)
axs[1].stem(np.arange(1,11),20*np.log10(np.maximum(hs/hs[0],1e-12)),basefmt=' ');axs[1].set(xlabel='Harmonic number',ylabel='Amplitude (dBc)',title=f"THD (H2-H10): {sim['fft_thd']:.5f}%");axs[1].set_xticks([1,2,3,5,7,10]);axs[1].set_ylim(-130,5)
fig.tight_layout();save(fig,'verified_fft')
sim['provenance']={'engine':'ngspice 39.3','ltspice_executed':False,'model_file':'ltspice/models.lib','temperature_C':27,'load':'unloaded','source_R_ohm':50}
(OUT/'simulation_summary.json').write_text(json.dumps(sim,indent=2))
print(json.dumps({k:v for k,v in sim.items() if k not in ['swing','fft_harmonics']},indent=2))
for r in rows:print('SWING',r['ain_mv'],r['vp'],r['thd'],r['vcb_min'])

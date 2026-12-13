# Analytical DC and hybrid-pi calculations for the final E12 design.
from pathlib import Path
import json, math
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT
LT = OUT/'ltspice'
LT.mkdir(parents=True,exist_ok=True)
R = dict(RS=50., R1=56000., R2=4700., RE1=220., R5=27000., R6=10000.,
         RC2=10000., R4=100000., R3=27000., RE3=1800., RE4=820., RC4=4700.)
beta=200.; alpha=beta/(beta+1); vbe=.7; vcc=10.; vt=.025
vth1=vcc*R['R2']/(R['R1']+R['R2']); rt1=1/(1/R['R1']+1/R['R2'])
ic1=(vth1-vbe)/(rt1/beta+R['RE1']/alpha)
ic2=alpha*ic1
vb1=vbe+ic1/alpha*R['RE1']; ve1=vb1-vbe
vb2=vcc*R['R6']/(R['R5']+R['R6'])-ic2/beta/(1/R['R5']+1/R['R6'])
ve2=vb2-vbe; vc2=vcc-ic2*R['RC2']
vth3=vcc*R['R3']/(R['R4']+R['R3']); rt3=1/(1/R['R4']+1/R['R3'])
k=rt3/(beta+1)
vb3=(vth3+k*(vbe/R['RE3']+alpha*2*vbe/(beta*R['RE4'])))/(1+k*(1/R['RE3']+alpha/(beta*R['RE4'])))
ve3=vb3-vbe; ve4=vb3-2*vbe
ic4=alpha*ve4/R['RE4']; ie3=ve3/R['RE3']+ic4/beta; ic3=alpha*ie3
vout=vcc-R['RC4']*ic4
op=[dict(q='Q1',ic=ic1,vb=vb1,ve=ve1,vc=ve2),
    dict(q='Q2',ic=ic2,vb=vb2,ve=ve2,vc=vc2),
    dict(q='Q3',ic=ic3,vb=vb3,ve=ve3,vc=vcc),
    dict(q='Q4',ic=ic4,vb=ve3,ve=ve4,vc=vout)]
for d in op:d.update(vce=d['vc']-d['ve'],gm=d['ic']/vt,rpi=beta*vt/d['ic'],ro=100/d['ic'])
nodes=['b1','e1','x1','b2','c2','e3','e4','out']; n=len(nodes)
def assemble():
 y=np.zeros((n,n)); idx={x:i for i,x in enumerate(nodes)}
 def st(a,b,g):
  if a!='0':y[idx[a],idx[a]]+=g
  if b!='0':y[idx[b],idx[b]]+=g
  if a!='0' and b!='0':y[idx[a],idx[b]]-=g;y[idx[b],idx[a]]-=g
 for a,b,name in [('b1','0','R1'),('b1','0','R2'),('b1','0','RS'),('e1','0','RE1'),('b2','0','R5'),('b2','0','R6'),('c2','0','RC2'),('c2','0','R4'),('c2','0','R3'),('e3','0','RE3'),('e4','0','RE4'),('out','0','RC4')]:st(a,b,1/R[name])
 for d,(c,b,e) in zip(op,[('x1','b1','e1'),('c2','b2','x1'),('0','c2','e3'),('out','e3','e4')]):
  st(b,e,1/d['rpi']);st(c,e,1/d['ro'])
  for row,sgn in [(c,1),(e,-1)]:
   if row=='0':continue
   if b!='0':y[idx[row],idx[b]]+=sgn*d['gm']
   if e!='0':y[idx[row],idx[e]]-=sgn*d['gm']
 return y,idx
y,idx=assemble(); rhs=np.zeros(n);rhs[idx['b1']]=1/R['RS'];v=np.linalg.solve(y,rhs)
iv=(v[idx['b1']]-v[idx['e1']])/op[0]['rpi']
it=(1-v[idx['b1']])/R['RS']
rhs[:]=0;rhs[idx['out']]=1;zout=np.linalg.solve(y,rhs)[idx['out']]
sat_i=(vcc-.2)/(R['RC4']+R['RE4']/alpha); vmin=vcc-R['RC4']*sat_i
result=dict(resistors=R,op=op,vth1=vth1,rt1=rt1,vth3=vth3,rt3=rt3,
            gain=float(v[idx['out']]),gain_base=float(v[idx['out']]/v[idx['b1']]),
            gain_cascode=float(v[idx['c2']]/v[idx['b1']]),
            gain_buffer=float(v[idx['e3']]/v[idx['c2']]),gain_ce=float(v[idx['out']]/v[idx['e3']]),
            rin_base=float(v[idx['b1']]/iv),rin_port=float(v[idx['b1']]/it),zout=float(zout),
            vout_min=vmin,swing_plus=vcc-vout,swing_minus=vout-vmin,
            swing=min(vcc-vout,vout-vmin))
(OUT/'theory.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))

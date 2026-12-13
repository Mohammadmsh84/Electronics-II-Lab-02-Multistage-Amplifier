from pathlib import Path
import re, json
ROOT=Path(__file__).resolve().parents[1]
LT=ROOT/'ltspice'
PINS={
 'res':[(16,16),(16,96)],'cap':[(16,0),(16,64)],
 'voltage':[(0,16),(0,96)],'current':[(0,0),(0,80)],'npn':[(64,0),(0,48),(64,96)]}
def world(p,s):
 x,y=p;rot=s['rot']
 if rot=='R270':x,y=y,-x
 elif rot!='R0':raise ValueError(rot)
 return (x+s['x'],y+s['y'])
def parse(path):
 lines=path.read_text(encoding='ascii').splitlines();sy=[];ws=[];flags=[]
 for ln in lines:
  a=ln.split()
  if not a:continue
  if a[0]=='SYMBOL':sy.append(dict(kind=a[1],x=int(a[2]),y=int(a[3]),rot=a[4],attrs={}))
  elif a[0]=='SYMATTR':sy[-1]['attrs'][a[1]]=' '.join(a[2:])
  elif a[0]=='WIRE':ws.append(((int(a[1]),int(a[2])),(int(a[3]),int(a[4]))))
  elif a[0]=='FLAG':flags.append(((int(a[1]),int(a[2])),a[3]))
 points=set(p for w in ws for p in w)|{p for p,n in flags}
 for s in sy:s['pins']=[world(p,s) for p in PINS[s['kind']]];points.update(s['pins'])
 parent={p:p for p in points}
 def find(x):
  if parent[x]!=x:parent[x]=find(parent[x])
  return parent[x]
 def union(a,b):parent[find(a)]=find(b)
 def on(p,a,b):return (a[0]==b[0]==p[0] and min(a[1],b[1])<=p[1]<=max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<=p[0]<=max(a[0],b[0]))
 for a,b in ws:
  for p in points:
   if on(p,a,b):union(a,p)
 names={}
 for p,name in flags:
  if name in names:union(p,names[name])
  names[name]=p
 roots={}
 for name,p in names.items():
  root=find(p)
  if root in roots and roots[root]!=name:raise ValueError(f'Shorted labels {roots[root]} {name}')
  roots[root]=name
 nets={}
 for s in sy:
  pins=[]
  for p in s['pins']:
   root=find(p)
   if root not in roots:raise ValueError(f'Unlabelled/floating pin {s} {p}')
   pins.append(roots[root])
  nets[s['attrs']['InstName'].upper()]=(pins,s['attrs']['Value'])
 return nets,sy,ws,flags

expect={}
for ln in (LT/'circuit.inc').read_text().splitlines():
 a=ln.split()
 if not a or a[0][0] not in 'RQCVI' or a[0].startswith('*'):continue
 num=3 if a[0].startswith('Q') else 2
 expect[a[0].upper()]=(a[1:1+num], ' '.join(a[1+num:]))
for p in sorted(LT.glob('*.asc')):
 nets,sy,ws,flags=parse(p)
 ee=expect.copy()
 if p.stem=='04_zout':ee['ITEST']=(['0','out'],'AC 1')
 assert set(nets)==set(ee),(p,set(nets)^set(ee))
 for name,(pins,value) in nets.items():
  ep,ev=ee[name];assert pins==ep,(p.name,name,pins,ep)
  if name=='V1':ev=ev.removesuffix(' AC {ACin}')
  assert value==ev,(p.name,name,value,ev)
 print(p.name,':',len(sy),'components; all pin nets and values match circuit.inc')

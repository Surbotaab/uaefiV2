import os,re,json,shapely as sh,collections,numpy as np
from shapely.affinity import scale
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
pads=json.load(open('padlist'));holes=json.load(open('holes'));pl={(r,k):sh.from_wkb(bytes.fromhex(t)) for r,k,t in json.load(open('modulkobber.json'))}
keys=['GTL','G1','G2','GBL'];layers=['F.Cu','In1.Cu','In2.Cu','B.Cu']
parent=[];info=[];planes=[[] for k in keys];ids=[[]for k in keys]
def put(poly,L,tag='',net=''):
 i=len(parent);parent.append(i);info.append((tag,net))
 for l in L:planes[l].append(poly);ids[l].append(i)
def root(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
def join(i,j):
 i,j=root(i),root(j)
 if i!=j:parent[j]=i
for l,q in json.load(open('zs')):
 z=sh.Polygon(q).buffer(0)
 for part in sh.get_parts(z):put(part,[layers.index(l)],'zone '+l,'GND')
for r,num,n,x,y,w,h,dx,L in pads:
 if not n:continue
 geo=sh.box(x-w/2,y-h/2,x+w/2,y+h/2) if abs(w-h)>.00001 or dx==0 else sh.Point(x,y).buffer(w/2)
 if not dx:
  for l in L:put(geo,[keys.index(l)],r+'.'+num+' '+l,n)
 else:put(geo,range(4),r+'.'+num,n)
pcb=Path('../highend_mcu144.kicad_pcb').read_text()
names={i:s for i,s in re.findall(r'^\(net (\d+) "([^"]+)"',pcb,re.M)}
for ln in pcb.splitlines():
 if not ln.startswith(('(segment','(via')):continue
 n=names[re.search(r'\(net (\d+)\)',ln)[1]]
 if ln.startswith('(segment'):
  x,y,u,v,w=map(float,re.findall(r'[0-9.]+',ln.split('(net')[0])[:5])
  put(sh.LineString([(x,y),(u,v)]).buffer(w/2),[layers.index(re.search(r'layer "(.*?)"',ln)[1])],'track',n)
 else:
  x,y=map(float,re.findall(r'[0-9.]+',ln)[:2])
  put(sh.Point(x,y).buffer(.325),range(4),'via',n)
host=len(parent)
pl={};holes=[]
for (r,l),poly in pl.items():
 for z in sh.get_parts(scale(poly,1,-1,origin=(0,0))):put(z,[keys.index(l)],r+' '+l)
for r,x,y,w,p in holes:
 if p==False or (not p and abs(w-.0390)<1e-5):continue
 put(sh.Point(x,y).buffer(w*12.7),range(4),r+' drill')
for polys,ii in zip(planes,ids):
 t=sh.STRtree(polys)
 for i,j in zip(*t.query(polys,predicate='intersects')):
  if i<j:join(ii[i],ii[j])
nets=collections.defaultdict(set);groups=collections.defaultdict(set);connections=collections.defaultdict(list)
for i,(t,n) in enumerate(info[:host]):
 if n and not n.startswith('unconnected-'):
  g=root(i);nets[n].add(g);groups[g].add(n);connections[g].append(i)
print('Host copper objects',host,'all objects',len(parent),'named nets',len(nets))
for g,v in groups.items():
 if len(v)>1:print('Cross-net',sorted(v))
for n,v in nets.items():
 if len(v)==1:continue
 print('Split',n,len(v))
 for k in sorted(v,key=lambda g:-len(connections[g]))[:40]:
  print(len(connections[k]),[info[i][0] for i in connections[k][:10]])

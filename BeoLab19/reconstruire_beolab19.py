#!/usr/bin/env python3
# Reconstruction parametrique des 12 panneaux Beolab 19.
# Dependances : Python, numpy, cadquery et OCP (OpenCASCADE).
# Le STEP source sans conges doit se trouver a cote de ce script.
import cadquery as cq, numpy as np, math, os
from itertools import combinations
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRep import BRep_Tool
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs, STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from pathlib import Path
BASE = Path(__file__).resolve().parent
src=str(BASE / 'beolab_19_sans_conges(1).step')
shape=cq.importers.importStep(src).val()
faces=shape.Faces()
# use center of solid as interior reference
solid_center=np.array(shape.Center().toTuple())
planes=[]; faceverts=[]
for f in faces:
 # extract planar via underlying OCP
 from OCP.BRepAdaptor import BRepAdaptor_Surface
 from OCP.GeomAbs import GeomAbs_Plane
 a=BRepAdaptor_Surface(f.wrapped)
 p=a.Plane(); n=p.Axis().Direction(); nn=np.array([n.X(),n.Y(),n.Z()],float); pt=p.Location(); pp=np.array([pt.X(),pt.Y(),pt.Z()])
 # orient normal outward from center
 if np.dot(nn, np.array(f.Center().toTuple())-solid_center)<0: nn=-nn
 d=np.dot(nn,pp)
 planes.append((nn,d))
 faceverts.append([np.array(v.toTuple()) for v in f.Vertices()])
# shared edges by matching vertex coordinate endpoints; identify adjacency
adj=[{} for _ in faces]
def keypt(p): return tuple(round(float(x),5) for x in p)
edge_owners={}
for i,f in enumerate(faces):
 for e in f.Edges():
  vs=[np.array(v.toTuple()) for v in e.Vertices()]
  if len(vs)!=2: continue
  k=tuple(sorted([keypt(vs[0]),keypt(vs[1])]))
  edge_owners.setdefault(k,[]).append((i,vs))
# planes for each panel: outer, inner, 5 miter halfspaces. inequalities represented a.x <= b
panels=[]; report=[]
for i,(n,d) in enumerate(planes):
 # outer: n.x <= d; inner: -n.x <= -(d-30)
 cons=[(n,d),(-n,-(d-30.0))]
 # identify each face's edges and neighbor
 neigh=[]
 for e in faces[i].Edges():
  vs=[np.array(v.toTuple()) for v in e.Vertices()]
  if len(vs)!=2: continue
  k=tuple(sorted([keypt(vs[0]),keypt(vs[1])]))
  owners=edge_owners.get(k,[])
  for j,vv in owners:
   if j!=i:
    neigh.append((j,vv)); break
 # remove duplicate neighbor? each edge distinct, okay
 for j,vv in neigh:
  nj,dj=planes[j]
  m=n-nj; m=m/np.linalg.norm(m)
  c=np.dot(m,vv[0])
  # choose halfspace containing face centroid
  fc=np.array(faces[i].Center().toTuple())
  if np.dot(m,fc)<=c: cons.append((m,c))
  else: cons.append((-m,-c))
 # enumerate triple intersections
 verts=[]
 for comb in combinations(range(len(cons)),3):
  A=np.array([cons[k][0] for k in comb]); b=np.array([cons[k][1] for k in comb])
  if abs(np.linalg.det(A))<1e-9: continue
  x=np.linalg.solve(A,b)
  if all(np.dot(a,x)<=bb+1e-5 for a,bb in cons):
   if not any(np.linalg.norm(x-y)<1e-4 for y in verts): verts.append(x)
 # faces on each constraint, sort polygon around normal and build planar faces
 if len(verts)<4: raise RuntimeError(f'panel {i} only {len(verts)} verts')
 outfaces=[]
 for a,b in cons:
  pts=[v for v in verts if abs(np.dot(a,v)-b)<1e-4]
  # unique
  uniq=[]
  for v in pts:
   if not any(np.linalg.norm(v-u)<1e-4 for u in uniq): uniq.append(v)
  if len(uniq)<3: continue
  cen=np.mean(uniq,axis=0); normal=a/np.linalg.norm(a)
  u=uniq[0]-cen; u=u/np.linalg.norm(u); v=np.cross(normal,u)
  uniq.sort(key=lambda x: math.atan2(np.dot(x-cen,v),np.dot(x-cen,u)))
  # ensure wire closed
  poly=BRepBuilderAPI_MakePolygon()
  for x in uniq: poly.Add(gp_Pnt(*map(float,x)))
  poly.Close(); wire=poly.Wire()
  face=BRepBuilderAPI_MakeFace(wire).Face()
  outfaces.append(face)
 sewing=BRepBuilderAPI_Sewing(1e-5)
 for f in outfaces: sewing.Add(f)
 sewing.Perform(); sewn=sewing.SewedShape()
 # extract shell and make solid
 from OCP.TopExp import TopExp_Explorer
 from OCP.TopAbs import TopAbs_SHELL
 ex=TopExp_Explorer(sewn,TopAbs_SHELL)
 if not ex.More(): raise RuntimeError(f'no shell panel {i}')
 shell=TopoDS.Shell_s(ex.Current())
 ms=BRepBuilderAPI_MakeSolid(shell)
 from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid
 sol=ms.Solid()
 # use cadquery shape and ensure valid
 sh=cq.Shape(sol)
 if not sh.isValid():
  # reverse shell if needed
  shell.Reverse(); sol=BRepBuilderAPI_MakeSolid(shell).Solid(); sh=cq.Shape(sol)
 if not sh.isValid(): raise RuntimeError(f'invalid panel {i}; faces {len(outfaces)} verts {len(verts)}')
 panels.append(sh)
 report.append((i,len(verts),sh.Volume(),sh.BoundingBox().xlen,sh.BoundingBox().ylen,sh.BoundingBox().zlen, len(neigh)))
print('source',len(faces),len(shape.Edges()),shape.isValid(),shape.BoundingBox().xlen,shape.BoundingBox().ylen,shape.BoundingBox().zlen)
print('panels',len(panels))
for r in report: print(r)
# export compound
comp=cq.Compound.makeCompound(panels)
cq.exporters.export(comp,str(BASE / 'beolab19_12_panneaux_biseautes.step'),exportType='STEP')
# reimport and verify
re=cq.importers.importStep(str(BASE / 'beolab19_12_panneaux_biseautes.step')).val()
print('REIMPORT solids',len(re.Solids()),'faces',len(re.Faces()),'valid',re.isValid(),'bbox',re.BoundingBox().xlen,re.BoundingBox().ylen,re.BoundingBox().zlen)
for i,p in enumerate(panels): print('solid',i,'valid',p.isValid(),'vol',p.Volume(),'faces',len(p.Faces()))

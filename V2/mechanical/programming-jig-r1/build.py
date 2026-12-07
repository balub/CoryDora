"""Build the simple programming bridge with FreeCAD's bundled Python.
Coordinates: underside facing viewer, USB at bottom; TP1 is leftmost.
"""
import argparse, json, math
from pathlib import Path
import FreeCAD as App
import Part, MeshPart

p=argparse.ArgumentParser()
p.add_argument('--pin-hole', type=float, default=0.8, help='Pilot by default; set to measured barrel fit')
a=p.parse_args()
assert 0 < a.pin_hole <= 2.2, 'Keep a useful ligament between pins at 3 mm pitch'
out=Path(__file__).resolve().parent
width,depth,thickness=76.2,11.2,6.0
mounts=[(5.6,5.6),(70.6,5.6)]
pins=[(30+3*i,5.7) for i in range(5)]
shape=Part.makeBox(width,depth,thickness)
for x,y in mounts+pins:
 d=2.2 if (x,y) in mounts else a.pin_hole
 shape=shape.cut(Part.makeCylinder(d/2,thickness+2,App.Vector(x,y,-1)))
assert shape.isValid() and len(shape.Solids)==1
expected=width*depth*thickness-thickness*math.pi*(2*1.1**2+5*(a.pin_hole/2)**2)
assert abs(shape.Volume-expected)<1e-5
shape.exportStep(str(out/'bridge.step'))
mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=0.03,AngularDeflection=0.15,Relative=False)
assert mesh.isSolid()
mesh.write(str(out/'bridge-pilot.stl' if a.pin_hole==0.8 else out/'bridge-sized.stl'))
# One layer; cut twice in 3 mm sheet. Uncompensated nominal geometry.
def contours_svg():
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" height="{depth}mm" viewBox="0 0 {width} {depth}">\n<g fill="none" stroke="black" stroke-width="0.05">\n<rect x="0" y="0" width="{width}" height="{depth}"/>\n'
 for x,y in mounts+pins:
  d=2.2 if (x,y) in mounts else a.pin_hole
  s+=f'<circle cx="{x}" cy="{y}" r="{d/2}"/>\n'
 return s+'</g></svg>\n'
(out/'laser-layer-cut-2.svg').write_text(contours_svg())
dxf=['0','SECTION','2','HEADER','9','$INSUNITS','70','4','0','ENDSEC','0','SECTION','2','ENTITIES']
for x1,y1,x2,y2 in [(0,0,width,0),(width,0,width,depth),(width,depth,0,depth),(0,depth,0,0)]:
 dxf+=['0','LINE','8','CUT','10',str(x1),'20',str(y1),'11',str(x2),'21',str(y2)]
for x,y in mounts+pins:
 d=2.2 if (x,y) in mounts else a.pin_hole
 dxf+=['0','CIRCLE','8','CUT','10',str(x),'20',str(depth-y),'40',str(d/2)]
dxf+=['0','ENDSEC','0','EOF']
(out/'laser-layer-cut-2.dxf').write_text('\n'.join(dxf)+'\n')
# Verify against freshly exported positions from the current PCB.
import csv
rows={r['Ref']:r for r in csv.DictReader(open(out/'reference/current-positions.csv'))}
for ref,xy in dict(zip(['H3','H4'],mounts),**dict(zip(['TP1','TP2','TP3','TP4','TP5'],pins))).items():
 r=rows[ref]
 transformed=(float(r['PosX'])-100+2,127.2+float(r['PosY'])+2)
 assert all(abs(v-w)<1e-6 for v,w in zip(xy,transformed)), (ref,transformed,xy)
result=dict(valid_solid=True,watertight_mesh=True,volume_mm3=shape.Volume,
 plate_mm=[width,depth,thickness],mount_holes_mm=2.2,pin_holes_mm=a.pin_hole,
 pin_pitch_mm=3,mount_span_mm=65,current_position_export_matches=True,
 physical_fit_tested=False,pogo_size_confirmed=False,
 board_source='CoryDoraV2.kicad_pcb',board_sha256=__import__('hashlib').sha256((out.parents[1]/'CoryDoraV2.kicad_pcb').read_bytes()).hexdigest())
(out/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))

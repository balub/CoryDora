import adsk.core, adsk.fusion, math, json, os, traceback
ROOT='/Users/balubabu/projects/hardware/CoryDora/V2'
OUT=ROOT+'/mechanical/smoke-case-r2'
P=adsk.core.Point3D.create
V=adsk.core.ValueInput.createByString

def run(context):
 app=adsk.core.Application.get()
 try:
  doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
  des=adsk.fusion.Design.cast(app.activeProduct);des.designType=adsk.fusion.DesignTypes.ParametricDesignType
  root=des.rootComponent
  app.importManager.importToTarget(app.importManager.createSTEPImportOptions(ROOT+'/CoryDora_V2.step'),root)
  pcb=root.occurrences.item(0)
  pcbBodies=[b for o in root.allOccurrences for b in o.bRepBodies]
  report={'status':'Engineering concept, battery and purchased controls not specified','pcb_body_count':len(pcbBodies),'parts':[],'collisions':[],'exports':{}}
  def point(x,y,z=0):return P(x/10,y/10,z/10)
  def component(name):
   o=root.occurrences.addNewComponent(adsk.core.Matrix3D.create());o.component.name=name;return o
  def sketch(c,z,name):
   i=c.constructionPlanes.createInput();i.setByOffset(c.xYConstructionPlane,V(f'{z} mm'));p=c.constructionPlanes.add(i);p.isLightBulbOn=False
   s=c.sketches.add(p);s.name=name;return s
  def roundrect(s,box):
   x0,y0,x1,y1,r=box;l=s.sketchCurves.sketchLines;a=s.sketchCurves.sketchArcs
   for start,end in [((x0+r,y0),(x1-r,y0)),((x1,y0+r),(x1,y1-r)),((x1-r,y1),(x0+r,y1)),((x0,y1-r),(x0,y0+r))]:l.addByTwoPoints(point(*start),point(*end))
   for cent,start in [((x1-r,y0+r),(x1-r,y0)),((x1-r,y1-r),(x1,y1-r)),((x0+r,y1-r),(x0+r,y1)),((x0+r,y0+r),(x0,y0+r))]:a.addByCenterStartSweep(point(*cent),point(*start),math.pi/2)
  def circle(s,x,y,r):s.sketchCurves.sketchCircles.addByCenterRadius(point(x,y),r/10)
  def hexagon(s,x,y,r):
   pts=[point(x+r*math.cos(i*math.pi/3),y+r*math.sin(i*math.pi/3)) for i in range(6)]
   for i in range(6):s.sketchCurves.sketchLines.addByTwoPoints(pts[i],pts[(i+1)%6])
  def extr(c,s,h,cut=False):
   coll=adsk.core.ObjectCollection.create()
   if cut:
    for p in s.profiles:coll.add(p)
   else:coll.add(max(list(s.profiles),key=lambda p:(p.profileLoops.count,p.areaProperties().area)))
   inp=c.features.extrudeFeatures.createInput(coll,adsk.fusion.FeatureOperations.CutFeatureOperation if cut else adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
   inp.setDistanceExtent(False,V(f'{h} mm'));f=c.features.extrudeFeatures.add(inp);s.isVisible=False;return f
  def appmat(name,rgb):
   for lib in app.materialLibraries:
    try:base=lib.appearances.itemByName('Plastic - Matte (Black)')
    except:continue
    if base:
     a=des.appearances.addByCopy(base,name);p=adsk.core.ColorProperty.cast(a.appearanceProperties.itemById('opaque_albedo'))
     if p:p.value=adsk.core.Color.create(*rgb,255)
     return a
  charcoal=appmat('R2 satin graphite',(44,47,50));smoke=appmat('R2 smoked acrylic concept',(70,52,40));metal=appmat('R2 metal hardware display',(145,151,154));blue=appmat('R2 placeholder envelope',(55,147,196));gold=appmat('R2 captive nuts',(175,135,62))
  outer=(93,-134.2,179.2,-43,7)
  inner=(99.3,-127.9,172.9,-49.3,4.7)
  caseholes=[(98,-48),(174.2,-48),(98,-129.2),(174.2,-129.2)]
  pcbholes=[(103.6,-53.6),(168.6,-53.6),(103.6,-123.6),(168.6,-123.6)]
  switches=[(115.6,-73.55),(134.65,-73.55),(115.6,-92.6),(134.65,-92.6),(125.125,-111.65),(156.6,-92.6),(156.6,-111.65)]
  acrylic=[];rings=[]
  for name,z,kind in [('01 Removable base',-15,'base'),('02 Bonded ring A',-12,'ring'),('03 Bonded ring B',-9,'ring'),('04 Bonded ring C - USB',-6,'port'),('05 Bonded ring D - USB',-3,'port'),('06 Bonded ring E - captive nuts',0,'nut'),('07 Satin faceplate',3,'face')]:
   o=component(name+' - 3mm');c=o.component;s=sketch(c,z,name+' profile')
   box=(93.5,-133.7,178.7,-43.5,6.5) if kind=='base' else outer
   roundrect(s,box)
   if kind in ('ring','port','nut'):roundrect(s,inner)
   if kind!='face':
    for x,y in caseholes:
     if kind=='nut':hexagon(s,x,y,4.3/math.sqrt(3))
     else:circle(s,x,y,1.2)
   if kind=='base':
    for x,y in pcbholes:circle(s,x,y,1.2)
   if kind=='face':
    for x,y in switches:roundrect(s,(x-8,y-8,x+8,y+8,0.8))
    roundrect(s,(147.5,-81.3,165.1,-65.8,1))
    for x in [112.77,128.35,143.94,159.43]:circle(s,x,-58.5,1)
   f=extr(c,s,3);b=f.bodies.item(0);b.name=name
   if kind in ('port','nut'):
    sk=sketch(c,z,'USB cable opening 14mm');sk.sketchCurves.sketchLines.addTwoPointRectangle(point(129.1,-50),point(143.1,-41));extr(c,sk,3,True)
   if kind=='face':
    sk=sketch(c,3,'Two blind underside JST lead reliefs - secondary operation')
    for yy in [-101.125,-103.125]:circle(sk,169,yy,0.9)
    extr(c,sk,0.8,True)
   b.appearance=charcoal if kind in ('base','face') else smoke
   acrylic.append((o,b));
   if kind in ('ring','port','nut'):rings.append(o)
   if kind=='base':baseOcc=o
   if kind=='face':faceOcc=o
   face=max([q for q in b.faces if abs(q.boundingBox.maxPoint.z-q.boundingBox.minPoint.z)<1e-6],key=lambda q:q.pointOnFace.z)
   ds=c.sketches.add(face);ds.name=name+' - cutting profile';ds.saveAsDXF(OUT+'/'+name.replace(' ','_')+'.dxf');ds.isVisible=False
   report['parts'].append({'name':name,'z_mm':[z,z+3],'volume_mm3':b.volume*1000})
  supports=component('08 PCB supports - four M2 x 12mm female spacers')
  for i,(x,y) in enumerate(pcbholes):
   s=sketch(supports.component,-12,'Spacer '+str(i+1));circle(s,x,y,2);circle(s,x,y,1);b=extr(supports.component,s,12).bodies.item(0);b.appearance=metal
  nuts=component('09 Captive M2 nuts - insert before bonding faceplate')
  for i,(x,y) in enumerate(caseholes):
   s=sketch(nuts.component,0,'Nut '+str(i+1));hexagon(s,x,y,4/math.sqrt(3));circle(s,x,y,1);b=extr(nuts.component,s,1.6).bodies.item(0);b.appearance=gold
  def cylinder(c,name,x,y,z,r,h,mat,hole=0):
   s=sketch(c,z,name);circle(s,x,y,r)
   if hole:circle(s,x,y,hole)
   b=extr(c,s,h).bodies.item(0);b.name=name;b.appearance=mat;return b
  bottomScrews=component('10 Base screws - M2 x 18mm plus 0.5mm washers - simplified')
  for i,(x,y) in enumerate(caseholes):
   cylinder(bottomScrews.component,'Case screw shank '+str(i+1),x,y,-15.5,1,18,metal)
   cylinder(bottomScrews.component,'Case screw head '+str(i+1),x,y,-17,1.8,1.5,metal)
   cylinder(bottomScrews.component,'Case washer '+str(i+1),x,y,-15.5,2.2,0.5,metal,1.1)
  boardScrews=component('11 PCB screws - simplified M2 low-profile heads')
  for i,(x,y) in enumerate(pcbholes):
   cylinder(boardScrews.component,'PCB top screw shank '+str(i+1),x,y,-2,1,3.51,metal)
   cylinder(boardScrews.component,'PCB top screw head '+str(i+1),x,y,1.51,1.7,1.2,metal)
   cylinder(boardScrews.component,'Spacer base screw shank '+str(i+1),x,y,-15,1,5,metal)
   cylinder(boardScrews.component,'Spacer base screw head '+str(i+1),x,y,-16.2,1.7,1.2,metal)
  feet=component('12 Adhesive feet - 3mm reference')
  for x,y in [(109,-60),(163,-60),(109,-117),(163,-117)]:cylinder(feet.component,'Rubber foot',x,y,-18,3,3,charcoal)
  battery=component('13 PLACEHOLDER ONLY - battery envelope 40 x 30 x 5mm - NOT selected')
  s=sketch(battery.component,-11.5,'Provisional battery envelope');roundrect(s,(116,-119,156,-89,1));b=extr(battery.component,s,5).bodies.item(0);b.appearance=blue;b.opacity=0.65
  pad=component('14 PLACEHOLDER - 0.5mm insulating mounting pad')
  s=sketch(pad.component,-12,'Insulation placeholder');roundrect(s,(115.5,-119.5,156.5,-88.5,1));b=extr(pad.component,s,0.5).bodies.item(0);b.appearance=charcoal
  # Conservative removable visual cap envelopes, not replacement purchased-part models.
  caps=component('15 CONCEPT ONLY - keycaps; actual stem fit and travel unverified')
  for i,(x,y) in enumerate(switches):
   w=37.2 if i==4 else 18.1
   s=sketch(caps.component,9.5,'Cap '+str(i+1));roundrect(s,(x-w/2,y-9.05,x+w/2,y+9.05,2));b=extr(caps.component,s,4).bodies.item(0);b.appearance=charcoal
   s=sketch(caps.component,9.5,'Underside switch clearance');roundrect(s,(x-7.5,y-7.5,x+7.5,y+7.5,1));extr(caps.component,s,2.3,True)
  knob=component('16 CONCEPT ONLY - tall knob for supplied 26.14mm shaft tip')
  cylinder(knob.component,'Knob sleeve - bore fit provisional',156.6,-73.55,14,8.5,13,metal,3.3)
  cylinder(knob.component,'Knob top',156.6,-73.55,27,8.5,2,metal)
  tmp=adsk.fusion.TemporaryBRepManager.get()
  def check(name,a,b):
   ab,bb=a.boundingBox,b.boundingBox
   if any(getattr(ab.maxPoint,k)<=getattr(bb.minPoint,k)+1e-7 or getattr(bb.maxPoint,k)<=getattr(ab.minPoint,k)+1e-7 for k in ('x','y','z')):return
   t,u=tmp.copy(a),tmp.copy(b)
   if tmp.booleanOperation(t,u,adsk.fusion.BooleanTypes.IntersectionBooleanType) and t.volume>1e-7:report['collisions'].append({'check':name,'a':a.name,'b':b.assemblyContext.fullPathName+'/'+b.name if b.assemblyContext else b.name,'volume_mm3':t.volume*1000})
  for o,b in acrylic:
   for pb in pcbBodies:check('acrylic versus supplied PCB STEP',b,pb)
  for o in [supports,nuts,battery,pad,bottomScrews,boardScrews]:
   for b in o.bRepBodies:
    for pb in pcbBodies:check(o.component.name+' versus supplied PCB',b,pb)
    for ac,ab in acrylic:check(o.component.name+' versus acrylic',b,ab)
  # Save clean assembled CAD before presentation manipulations.
  def view(filename,eye=(240,-250,190),target=(136.1,-88.6,0)):
   cam=app.activeViewport.camera;cam.isSmoothTransition=False;cam.eye=point(*eye);cam.target=point(*target);cam.upVector=adsk.core.Vector3D.create(0,0,1);cam.isFitView=True;app.activeViewport.camera=cam;app.activeViewport.fit();adsk.doEvents();app.activeViewport.saveAsImageFile(OUT+'/'+filename,1800,1450)
  view('01-assembled.png')
  ex=des.exportManager
  report['exports']['assembled_f3d']=ex.execute(ex.createFusionArchiveExportOptions(OUT+'/CoryDora_SMOKE_R2_assembled.f3d'))
  report['exports']['assembled_step']=ex.execute(ex.createSTEPExportOptions(OUT+'/CoryDora_SMOKE_R2_assembled.step'))
  # Open-top view demonstrates board seating and the captive nut locations.
  for o in [faceOcc,caps,knob]:o.isLightBulbOn=False
  view('02-face-removed.png')
  # Looking up through the removable bottom shows battery and board underside.
  for o in [baseOcc,bottomScrews,feet,pad]:o.isLightBulbOn=False
  view('03-bottom-open.png',eye=(225,-240,-175),target=(136.1,-88.6,-4))
  # Explode actual components as separate editable occurrences in a second archive.
  for o in [faceOcc,caps,knob,baseOcc,bottomScrews,feet,pad]:o.isLightBulbOn=True
  def move(o,dx=0,dy=0,dz=0):
   t=o.transform2;t.translation=adsk.core.Vector3D.create(dx/10,dy/10,dz/10);o.transform2=t
  move(baseOcc,dy=-25,dz=-38);move(feet,dy=-25,dz=-38);move(bottomScrews,dy=-25,dz=-53)
  for i,o in enumerate(rings):move(o,dx=112,dz=i*9)
  move(nuts,dx=112,dz=4*9)
  move(faceOcc,dz=48);move(caps,dz=62);move(knob,dz=62)
  move(battery,dy=-18,dz=-17);move(pad,dy=-18,dz=-19)
  view('04-exploded.png',eye=(335,-360,245),target=(186,-91,18))
  report['exports']['exploded_f3d']=ex.execute(ex.createFusionArchiveExportOptions(OUT+'/CoryDora_SMOKE_R2_exploded.f3d'))
  report['exports']['exploded_step']=ex.execute(ex.createSTEPExportOptions(OUT+'/CoryDora_SMOKE_R2_exploded.step'))
  report['faceplate_secondary_operation']='Two diameter 1.8mm blind underside reliefs, 0.8mm deep, at PCB coordinates X169 Y101.125 and Y103.125 for supplied JST leads. Not in laser outline.'
  report['keycap_display_clearance']='Concept cap bottoms Z9.5; 3.5mm to face at rest. Actual keycap stem attachment, travel and knob retention not specified.'
  report['battery_envelope_mm']=[40,30,5];report['battery_confirmed']=False
  with open(OUT+'/verification.json','w') as f:json.dump(report,f,indent=2)
  if os.path.exists(OUT+'/error.txt'):os.remove(OUT+'/error.txt')
 except:
  with open(OUT+'/error.txt','w') as f:f.write(traceback.format_exc())

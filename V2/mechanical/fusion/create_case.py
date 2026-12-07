import adsk.core, adsk.fusion, math, json, os, traceback
ROOT='/Users/balubabu/projects/hardware/CoryDora/V2'
OUT=ROOT+'/mechanical/acrylic-case-r1'
os.makedirs(OUT,exist_ok=True)
P=adsk.core.Point3D.create
V=adsk.core.ValueInput.createByString

def run(context):
 app=adsk.core.Application.get()
 try:
  app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
  design=adsk.fusion.Design.cast(app.activeProduct)
  design.designType=adsk.fusion.DesignTypes.ParametricDesignType
  app.importManager.importToTarget(app.importManager.createSTEPImportOptions(ROOT+'/CoryDora_V2.step'),design.rootComponent)
  root=design.rootComponent
  if not root.occurrences.count: raise RuntimeError('Open the imported PCB reference first.')
  # Build a fresh review document, preserving earlier open documents.
  report={'revision':'R1 fit-check prototype','layers':[],'interferences':[]}
  pcb_bodies=[]
  for occ in root.allOccurrences:
   for b in occ.bRepBodies: pcb_bodies.append(b)
  params=design.userParameters
  for n,e,c in [('sheet','3 mm','Nominal acrylic thickness; measure stock before cutting'),('pcb_gap','0.7 mm','Lateral PCB clearance'),('cavity','9 mm','PCB underside to base top'),('case_w','88.2 mm','Overall case width'),('case_d','93.2 mm','Overall case depth')]:
   if not params.itemByName(n):params.add(n,V(e),'mm',c)
  outer=(92,-135.2,180.2,-42,9)
  inner=(99.3,-127.9,172.9,-49.3,4.7)
  caseholes=[(98,-48),(174.2,-48),(98,-129.2),(174.2,-129.2)]
  pcbholes=[(103.6,-53.6),(168.6,-53.6),(103.6,-123.6),(168.6,-123.6)]
  def pt(x,y):return P(x/10,y/10,0)
  def rounded(sk,box):
   x0,y0,x1,y1,r=box; l=sk.sketchCurves.sketchLines; a=sk.sketchCurves.sketchArcs
   l.addByTwoPoints(pt(x0+r,y0),pt(x1-r,y0))
   a.addByCenterStartSweep(pt(x1-r,y0+r),pt(x1-r,y0),math.pi/2)
   l.addByTwoPoints(pt(x1,y0+r),pt(x1,y1-r))
   a.addByCenterStartSweep(pt(x1-r,y1-r),pt(x1,y1-r),math.pi/2)
   l.addByTwoPoints(pt(x1-r,y1),pt(x0+r,y1))
   a.addByCenterStartSweep(pt(x0+r,y1-r),pt(x0+r,y1),math.pi/2)
   l.addByTwoPoints(pt(x0,y1-r),pt(x0,y0+r))
   a.addByCenterStartSweep(pt(x0+r,y0+r),pt(x0,y0+r),math.pi/2)
  def sketch(comp,z,name):
   pl=comp.constructionPlanes.createInput(); pl.setByOffset(comp.xYConstructionPlane,V(str(z)+' mm'))
   plane=comp.constructionPlanes.add(pl); plane.isLightBulbOn=False
   s=comp.sketches.add(plane);s.name=name;return s
  def extr(comp,sk,dist,cut=False):
   coll=adsk.core.ObjectCollection.create()
   if cut:
    for pr in sk.profiles:coll.add(pr)
   else:
    best=max(list(sk.profiles),key=lambda x:(x.profileLoops.count,x.areaProperties().area));coll.add(best)
   inp=comp.features.extrudeFeatures.createInput(coll,adsk.fusion.FeatureOperations.CutFeatureOperation if cut else adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
   inp.setDistanceExtent(False,V(dist));f=comp.features.extrudeFeatures.add(inp);sk.isVisible=False;return f
  def appearance(name,rgb):
   for lib in app.materialLibraries:
    try: base=lib.appearances.itemByName('Plastic - Matte (Black)')
    except: continue
    if base:
     ap=design.appearances.addByCopy(base,name)
     cp=adsk.core.ColorProperty.cast(ap.appearanceProperties.itemById('opaque_albedo'))
     if cp:cp.value=adsk.core.Color.create(*rgb,255)
     return ap
   return None
  black=appearance('Graphite acrylic',(38,42,47));accent=appearance('Frosted pale cyan acrylic',(110,205,214))
  layers=[]
  for i,(name,z,ring,notch) in enumerate([
    ('L01 Base',-12,False,False),('L02 Lower spacer',-9,True,False),('L03 USB spacer',-6,True,True),('L04 USB spacer',-3,True,True),('L05 Open face rim',0,True,True)]):
   occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create());comp=occ.component;comp.name=name+' - 3mm acrylic'
   sk=sketch(comp,z,name+' outline');rounded(sk,outer)
   if ring:rounded(sk,inner)
   for x,y in caseholes+(pcbholes if not ring else []):sk.sketchCurves.sketchCircles.addByCenterRadius(pt(x,y),0.12)
   f=extr(comp,sk,'sheet');body=f.bodies.item(0);body.name=name
   if notch:
    s=sketch(comp,z,name+' USB cable mouth 14mm')
    s.sketchCurves.sketchLines.addTwoPointRectangle(pt(129.1,-50),pt(143.1,-40))
    extr(comp,s,'sheet',True)
   if (accent if i==1 else black):body.appearance=accent if i==1 else black
   # Project the finished planar perimeter; export only final cut geometry.
   face=max([fa for fa in body.faces if abs(fa.boundingBox.maxPoint.z-fa.boundingBox.minPoint.z)<1e-6],key=lambda fa:fa.pointOnFace.z)
   cutsk=comp.sketches.add(face);cutsk.name=name+' LASER CUT 1-to-1 mm'
   ok=cutsk.saveAsDXF(OUT+'/'+name.replace(' ','_')+'.dxf');cutsk.isVisible=False
   if not ok:raise RuntimeError('DXF export failed: '+name)
   layers.append((occ,body))
   report['layers'].append({'name':name,'z_mm':[z,z+3],'volume_mm3':body.volume*1000,'dxf':name.replace(' ','_')+'.dxf'})
  # Non-cut purchased hardware references: four M2 female standoffs, 9 mm long.
  occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create());comp=occ.component;comp.name='REFERENCE - M2 x 9mm standoffs (4)'
  for i,(x,y) in enumerate(pcbholes):
   s=sketch(comp,-9,'Standoff '+str(i+1));s.sketchCurves.sketchCircles.addByCenterRadius(pt(x,y),0.2);s.sketchCurves.sketchCircles.addByCenterRadius(pt(x,y),0.1)
   extr(comp,s,'cavity')
  # Exact boolean intersections between imported STEP solids and acrylic.
  tmp=adsk.fusion.TemporaryBRepManager.get()
  for occ,body in layers:
   for pb in pcb_bodies:
    a,b=body.boundingBox,pb.boundingBox
    if any(getattr(a.maxPoint,k)<=getattr(b.minPoint,k)+1e-7 or getattr(b.maxPoint,k)<=getattr(a.minPoint,k)+1e-7 for k in ('x','y','z')):continue
    t=tmp.copy(body);u=tmp.copy(pb)
    if tmp.booleanOperation(t,u,adsk.fusion.BooleanTypes.IntersectionBooleanType) and t.volume>1e-7:
     report['interferences'].append({'layer':body.name,'pcb_body':pb.name,'occurrence':pb.assemblyContext.fullPathName if pb.assemblyContext else '', 'volume_mm3':t.volume*1000})
  report['source_step']='CoryDora_V2.step';report['battery']='Not specified; battery fit unverified'
  camera=app.activeViewport.camera;camera.viewOrientation=adsk.core.ViewOrientations.IsoTopRightViewOrientation;camera.isFitView=True;app.activeViewport.camera=camera
  app.activeViewport.fit();adsk.doEvents()
  app.activeViewport.saveAsImageFile(OUT+'/assembly.png',1800,1400)
  exports=design.exportManager
  report['f3d_export']=exports.execute(exports.createFusionArchiveExportOptions(OUT+'/CoryDora_V2_Acrylic_R1.f3d'))
  report['step_export']=exports.execute(exports.createSTEPExportOptions(OUT+'/CoryDora_V2_Acrylic_R1.step'))
  if os.path.exists(OUT+'/error.txt'):os.remove(OUT+'/error.txt')
  with open(OUT+'/verification.json','w') as fp:json.dump(report,fp,indent=2)
 except:
  with open(OUT+'/error.txt','w') as fp:fp.write(traceback.format_exc())

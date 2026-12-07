import adsk.core, adsk.fusion, json

def run(context):
 app=adsk.core.Application.get();des=adsk.fusion.Design.cast(app.activeProduct)
 if not des:raise RuntimeError('No active Fusion design')
 occurrences=[o for o in des.rootComponent.occurrences if o.component.name[:2].isdigit()]
 if len(occurrences)!=16:raise RuntimeError('Expected the 16 Smoke case components; no changes made')
 for o in occurrences:
  o.transform2=adsk.core.Matrix3D.create();o.isLightBulbOn=True
 cam=app.activeViewport.camera;cam.isSmoothTransition=False
 cam.eye=adsk.core.Point3D.create(24,-25,19);cam.target=adsk.core.Point3D.create(13.61,-8.86,0);cam.upVector=adsk.core.Vector3D.create(0,0,1);cam.isFitView=True
 app.activeViewport.camera=cam;app.activeViewport.fit();adsk.doEvents()
 with open('/Users/balubabu/projects/hardware/CoryDora/V2/mechanical/smoke-case-r2/reassembly-status.json','w') as f:json.dump({'restored_components':len(occurrences),'all_identity':all(o.transform2.isEqualTo(adsk.core.Matrix3D.create()) for o in occurrences)},f)

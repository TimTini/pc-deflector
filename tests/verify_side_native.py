"""Native gate for the final magnetic side deflector; run inside Fusion."""
import importlib.util,json,math,hashlib,os
import adsk.core,adsk.fusion
ROOT=r'H:\OpenSCAD\projects\pc-deflector'
SOURCE=ROOT+r'\fusion\PcDeflectorSide\PcDeflectorSide.py'
OUT=ROOT+r'\out\side-magnetic'


def parameters(design):
    return {p.name:p.value*10 for p in design.userParameters}


def gate(design,builder):
    p=parameters(design)
    c=design.rootComponent
    assert c.bRepBodies.count==1
    body=c.bRepBodies.item(0)
    assert body.isSolid
    errors=[design.timeline.item(i).name for i in range(design.timeline.count)
            if design.timeline.item(i).healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    assert not errors,errors
    audit=builder.sketch_audit(design)
    outside=adsk.fusion.PointContainment.PointOutsidePointContainment
    inside=adsk.fusion.PointContainment.PointInsidePointContainment
    def at(x,y,z):return body.pointContainment(builder.pt(x,y,z))
    r,depth,h,t=p['bend_r'],p['depth'],p['height'],p['wall_t']
    checks={}
    for z in (15,h/2,h-15):
        radius=r+depth/2
        path=[(x,depth/2,z) for x in range(0,61)]
        path += [(radius*math.cos(math.pi/2+i*math.pi/200),-r+radius*math.sin(math.pi/2+i*math.pi/200),z) for i in range(101)]
        path += [(-radius,-r-p['outlet_len']*i/20,z) for i in range(21)]
        checks['airway_z%.1f'%z]=all(at(*point)==outside for point in path)
    inner_round=p['corner_r']-t
    zlow=t+2
    dz=p['corner_r']-zlow
    radial=p['bend_r']+depth-p['corner_r']+math.sqrt(inner_round**2-dz**2)
    continuous=[]
    for z in (zlow,h-zlow):
        for angle in (math.pi*.52,math.pi*.65,math.pi*.75,math.pi*.85,math.pi*.98):
            continuous.append(at((radial-.5)*math.cos(angle),-r+(radial-.5)*math.sin(angle),z)==outside)
            continuous.append(at((radial+.5)*math.cos(angle),-r+(radial+.5)*math.sin(angle),z)==inside)
        continuous.append(at(-radial+.5,-r-p['outlet_len']/2,z)==outside)
        continuous.append(at(-radial-.5,-r-p['outlet_len']/2,z)==inside)
        continuous.append(at(50,radial-r-.5,z)==outside)
        continuous.append(at(50,radial-r+.5,z)==inside)
    checks['continuous_inner_round_to_outlet']=all(continuous)
    checks['main_side_inlet_open']=at(60,.1,h/2)==outside
    checks['upper_side_inlet_open']=at(p['top_width']-25,.1,h-p['top_band']/2)==outside
    checks['inner_curve_removed']=all(at((r+1)*math.cos(a),-r+(r+1)*math.sin(a),h/2)==outside for a in (math.pi*.55,math.pi*.75,math.pi*.95))
    checks['extension_inner_open']=at(-r-1,-r-p['outlet_len']/2,h/2)==outside
    checks['outer_wall_retained']=at(-r-depth+t/2,-r-p['outlet_len']/2,h/2)==inside
    checks['return_rear_seam_closed']=all(at(x,depth-t/2,z)==inside for x in (-.1,.1,1,5,10) for z in (15,h/2,h-15))
    checks['back_wall_retained']=at(60,depth-t/2,h/2)==inside
    for i,(x,z) in enumerate(((20,p['magnet_pad']/2),(p['face_width']-20,p['magnet_pad']/2),
                              (20,h-p['magnet_pad']/2),(p['top_width']-22,h-p['magnet_pad']/2))):
        pr=p['magnet_hole_d']/2
        checks['magnet_%d_open'%i]=all(at(x,y,z)==outside for y in (.1,p['magnet_hole_depth']-.1))
        checks['magnet_%d_radius'%i]=at(x+pr-.1,1,z)==outside and at(x+pr+.1,1,z)==inside
        checks['magnet_%d_floor'%i]=at(x,p['magnet_hole_depth']+p['magnet_rim']/2,z)==inside
        checks['magnet_%d_rim'%i]=at(x+pr+p['magnet_rim']/2,1,z)==inside
        y=p['magnet_pad_depth']+2
        surface=p['magnet_pad']-2 if i<2 else h-p['magnet_pad']+2
        lower=surface-.2 if i<2 else surface+.2
        upper=surface+.2 if i<2 else surface-.2
        checks['magnet_%d_45deg_ramp'%i]=at(x,y,lower)==inside and at(x,y,upper)==outside

    cylinders=[];radii=[]
    for face in body.faces:
        if face.geometry.surfaceType==adsk.core.SurfaceTypes.CylinderSurfaceType:
            cylinder=face.geometry
            radii.append(round(cylinder.radius*10,6))
            if abs(abs(cylinder.axis.y)-1)<1e-6 and abs(cylinder.radius*20-p['magnet_hole_d'])<1e-5:
                cylinders.append(cylinder.radius*20)
    checks['four_magnet_bores']=len(cylinders)==4
    checks['outer_R10_present']=any(abs(rr-p['corner_r'])<1e-5 for rr in radii)
    checks['inner_R6_present']=any(abs(rr-(p['corner_r']-t))<1e-5 for rr in radii)
    assert all(checks.values()),{k:v for k,v in checks.items() if not v}
    box=body.boundingBox
    bounds=[round(v*10,4) for v in (box.minPoint.x,box.maxPoint.x,box.minPoint.y,box.maxPoint.y,box.minPoint.z,box.maxPoint.z)]
    expected=[-r-depth,p['top_width'],-r-p['outlet_len'],depth,0,h]
    assert all(abs(a-b)<.001 for a,b in zip(bounds,expected)),(bounds,expected)
    return dict(parameters=p,sketches=audit,body_count=1,solid=True,timeline_errors=errors,
                checks=checks,bounds_mm=bounds,cylinder_radii_mm=sorted(set(radii)),
                volume_mm3=body.physicalProperties.volume*1000)


def run(context):
    os.makedirs(OUT,exist_ok=True)
    spec=importlib.util.spec_from_file_location('side_magnetic_final',SOURCE)
    builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
    app=adsk.core.Application.get();builder.build(app)
    design=adsk.fusion.Design.cast(app.activeProduct)
    report={'source':SOURCE,'baseline':gate(design,builder),'recompute':[]}
    cases=[('depth','35 mm'),('height','190 mm'),('magnet_d','8 mm'),('corner_r','12 mm')]
    for name,expression in cases:
        param=design.userParameters.itemByName(name);original=param.expression
        try:
            param.expression=expression;design.computeAll()
            report['recompute'].append(dict(name=name,expression=expression,result=gate(design,builder)))
        finally:
            param.expression=original;design.computeAll()
        restored=gate(design,builder)
        assert restored['bounds_mm']==report['baseline']['bounds_mm']
        assert abs(restored['volume_mm3']-report['baseline']['volume_mm3'])<.01
    manager=design.exportManager;body=design.rootComponent.bRepBodies.item(0)
    stl=OUT+r'\pc-side-magnetic.stl';f3d=OUT+r'\pc-side-magnetic.f3d'
    options=manager.createSTLExportOptions(body,stl);options.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    options.surfaceDeviation=.001
    options.normalDeviation=.05
    assert manager.execute(options)
    assert manager.execute(manager.createFusionArchiveExportOptions(f3d))
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(f3d))
    read=adsk.fusion.Design.cast(app.activeProduct)
    report['f3d_readback']=gate(read,builder)
    param=read.userParameters.itemByName('depth');original=param.expression
    param.expression='35 mm';read.computeAll();report['f3d_recompute']=gate(read,builder)
    param.expression=original;read.computeAll();report['f3d_restored']=gate(read,builder)
    doc.close(False)
    report['source_sha256']=hashlib.sha256(open(SOURCE,'rb').read()).hexdigest()
    report['success']=True
    with open(OUT+r'\native.json','w',encoding='utf-8') as f:json.dump(report,f,indent=2)

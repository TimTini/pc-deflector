"""Side PC return deflector, driven sketches and case-facing magnet pockets."""
import math
import adsk.core
import adsk.fusion

DEFAULTS=dict(face_width=125,top_width=172,height=180,top_band=40,depth=30,
              wall_t=4,bend_r=10,outlet_len=10,corner_r=10,
              magnet_d=6,magnet_h=3,magnet_clearance=.15,magnet_rim=2)
H=adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
V=adsk.fusion.DimensionOrientations.VerticalDimensionOrientation


def pt(x,y,z=0):
    return adsk.core.Point3D.create(x/10,y/10,z/10)


def value(expression):
    return adsk.core.ValueInput.createByString(expression)


def mm(component,expression):
    return component.parentDesign.unitsManager.evaluateExpression(expression,'mm')*10


def dimension(sketch,a,b,direction,expression):
    p,q=a.geometry,b.geometry
    dim=sketch.sketchDimensions.addDistanceDimension(a,b,direction,
        adsk.core.Point3D.create((p.x+q.x)/2+.3,(p.y+q.y)/2+.3,0))
    dim.parameter.expression=expression
    return dim


def only_profile(sketch):
    if not sketch.isFullyConstrained:
        raise RuntimeError('Unconstrained sketch: '+sketch.name)
    if sketch.profiles.count!=1:
        raise RuntimeError('Expected one profile: '+sketch.name)
    return sketch.profiles.item(0)


def locate(sketch,point,x,y,component,xz=False):
    a,b=mm(component,x),mm(component,y)
    if abs(a)<1e-7 and abs(b)<1e-7:
        sketch.geometricConstraints.addCoincident(point,sketch.originPoint)
        return
    for coordinate,expression,direction,axis in (
        (a,x,H,component.zConstructionAxis if xz else component.yConstructionAxis),
        (b,y,V,component.xConstructionAxis)):
        if abs(coordinate)<1e-7:
            sketch.geometricConstraints.addCoincident(point,sketch.project(axis).item(0))
        else:
            dimension(sketch,sketch.originPoint,point,direction,
                      '-('+expression+')' if coordinate<0 else expression)


def rectangle(c,name,width,depth,x='0 mm',y='0 mm',xz=False):
    s=c.sketches.add(c.xZConstructionPlane if xz else c.xYConstructionPlane)
    s.name=name
    xx,yy=mm(c,x),mm(c,y)
    points=[pt(xx,yy),pt(xx+1,yy),pt(xx+1,yy+1),pt(xx,yy+1)]
    lines=s.sketchCurves.sketchLines
    edges=[lines.addByTwoPoints(points[0],points[1])]
    for point in points[2:]:edges.append(lines.addByTwoPoints(edges[-1].endSketchPoint,point))
    edges.append(lines.addByTwoPoints(edges[-1].endSketchPoint,edges[0].startSketchPoint))
    g=s.geometricConstraints
    for edge in (edges[0],edges[2]):g.addHorizontal(edge)
    for edge in (edges[1],edges[3]):g.addVertical(edge)
    locate(s,edges[0].startSketchPoint,x,y,c,xz)
    dimension(s,edges[0].startSketchPoint,edges[0].endSketchPoint,H,width)
    dimension(s,edges[1].startSketchPoint,edges[1].endSketchPoint,V,depth)
    return only_profile(s)


def elbow(c,inner,outer,name):
    s=c.sketches.add(c.xYConstructionPlane);s.name=name
    curves=s.sketchCurves;g=s.geometricConstraints
    r=mm(c,'bend_r');ri,ro=mm(c,inner),mm(c,outer)
    a=curves.sketchArcs.addByCenterStartSweep(pt(0,-r),pt(0,ro-r),math.pi/2)
    b=curves.sketchArcs.addByCenterStartSweep(pt(0,-r),pt(0,ri-r),math.pi/2)
    g.addConcentric(a,b)
    locate(s,a.centerSketchPoint,'0 mm','-bend_r',c)
    for arc,expression in ((a,outer),(b,inner)):
        dim=s.sketchDimensions.addRadialDimension(arc,pt(-ro/2,ro/2-r))
        dim.parameter.expression=expression
    left=curves.sketchLines.addByTwoPoints(a.endSketchPoint,b.endSketchPoint)
    top=curves.sketchLines.addByTwoPoints(b.startSketchPoint,a.startSketchPoint)
    g.addHorizontal(left);g.addVertical(top)
    g.addCoincident(a.startSketchPoint,s.project(c.yConstructionAxis).item(0))
    guide=curves.sketchLines.addByTwoPoints(a.centerSketchPoint,a.endSketchPoint)
    guide.isConstruction=True;g.addHorizontal(guide)
    return only_profile(s)


def extrude(c,profile,start,length,operation,name):
    args=c.features.extrudeFeatures.createInput(profile,operation)
    args.startExtent=adsk.fusion.OffsetStartDefinition.create(value(start))
    args.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(value(length)),
                         adsk.fusion.ExtentDirections.PositiveExtentDirection)
    feature=c.features.extrudeFeatures.add(args);feature.name=name
    if feature.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
        raise RuntimeError(name+': '+feature.errorOrWarningMessage)
    return feature


def sketch_audit(design):
    sketches=[(c.name,s) for c in design.allComponents for s in c.sketches]
    missing=[owner+'/'+s.name for owner,s in sketches if not s.isFullyConstrained]
    if missing:raise RuntimeError('Unconstrained sketches: '+str(missing))
    return dict(total=len(sketches),unconstrained=missing)


def magnet_ramp(c,x,upper,index):
    s=c.sketches.add(c.yZConstructionPlane);s.name='Self-support magnet ramp %d'%index
    pad,wall,depth=mm(c,'magnet_pad'),mm(c,'wall_t'),mm(c,'magnet_pad_depth')
    first='-height + magnet_pad' if upper else '-magnet_pad'
    second='-height + wall_t' if upper else '-wall_t'
    points=[pt(mm(c,first),depth),pt(mm(c,second),depth),pt(mm(c,second),depth+pad-wall)]
    lines=s.sketchCurves.sketchLines
    a=lines.addByTwoPoints(points[0],points[1])
    b=lines.addByTwoPoints(a.endSketchPoint,points[2])
    lines.addByTwoPoints(b.endSketchPoint,a.startSketchPoint)
    s.geometricConstraints.addHorizontal(a)
    s.geometricConstraints.addVertical(b)
    locate(s,a.startSketchPoint,first,'magnet_pad_depth',c)
    dimension(s,a.startSketchPoint,a.endSketchPoint,H,'magnet_pad - wall_t')
    dimension(s,b.startSketchPoint,b.endSketchPoint,V,'magnet_pad - wall_t')
    extrude(c,only_profile(s),x+' - magnet_pad / 2','magnet_pad',
            adsk.fusion.FeatureOperations.JoinFeatureOperation,'45 degree magnet ramp %d'%index)


def add_magnets(c):
    join=adsk.fusion.FeatureOperations.JoinFeatureOperation
    cut=adsk.fusion.FeatureOperations.CutFeatureOperation
    centers=[('20 mm','magnet_pad / 2'),('face_width - 20 mm','magnet_pad / 2'),
             ('20 mm','height - magnet_pad / 2'),('top_width - 22 mm','height - magnet_pad / 2')]
    for i,(x,z) in enumerate(centers):
        pad=rectangle(c,'Magnet pad %d'%i,'magnet_pad','magnet_pad',
                      x+' - magnet_pad / 2','-('+z+') - magnet_pad / 2',True)
        extrude(c,pad,'0 mm','magnet_pad_depth',join,'Case magnet pad %d'%i)
        magnet_ramp(c,x,i>=2,i)
        s=c.sketches.add(c.xZConstructionPlane);s.name='Magnet pocket %d'%i
        circle=s.sketchCurves.sketchCircles.addByCenterRadius(pt(mm(c,x),-mm(c,z)),mm(c,'magnet_hole_d')/20)
        locate(s,circle.centerSketchPoint,x,'-('+z+')',c,True)
        dim=s.sketchDimensions.addDiameterDimension(circle,pt(mm(c,x)+5,-mm(c,z)+5))
        dim.parameter.expression='magnet_hole_d'
        extrude(c,only_profile(s),'0 mm','magnet_hole_depth',cut,'Magnet pocket %d'%i)
    return centers


def validate(p):
    if not all(math.isfinite(v) for v in p.values()):raise ValueError('Nonfinite input')
    if p['wall_t']<2 or p['magnet_rim']<2:raise ValueError('Minimum material 2 mm')
    if not 0<p['face_width']<p['top_width']:raise ValueError('Invalid face widths')
    if min(p['top_band'],p['height']-p['top_band'],p['depth'])<=2*p['wall_t']:raise ValueError('No cavity')
    if p['bend_r']<p['wall_t'] or p['outlet_len']<=0:raise ValueError('Invalid elbow')
    if min(p['magnet_d'],p['magnet_h'],p['magnet_clearance'])<=0:raise ValueError('Invalid magnet')
    if p['corner_r']<=p['wall_t'] or 2*p['corner_r']>=min(p['top_band'],p['height']-p['top_band'],p['face_width']):
        raise ValueError('Corner radius leaves no straight shell segment')
    pad=p['magnet_d']+2*p['magnet_clearance']+2*p['magnet_rim']
    pad_depth=p['magnet_h']+p['magnet_clearance']+p['magnet_rim']
    if pad>=20 or pad_depth+pad-p['wall_t']>=p['depth']-p['corner_r']:
        raise ValueError('Magnet pad overlaps a corner or exceeds the mounting margin')



def build(app,overrides=None):
    p=dict(DEFAULTS);overrides=overrides or {}
    if set(overrides)-p.keys():raise ValueError('Unknown parameters: '+str(set(overrides)-p.keys()))
    p.update(overrides);validate(p)
    doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType);doc.name='PC side magnetic return'
    d=adsk.fusion.Design.cast(app.activeProduct);d.designType=adsk.fusion.DesignTypes.ParametricDesignType
    for key,number in p.items():d.userParameters.add(key,value(str(number)+' mm'),'mm','Side deflector '+key)
    for key,expression in [('magnet_hole_d','magnet_d + 2 * magnet_clearance'),
        ('magnet_hole_depth','magnet_h + magnet_clearance'),
        ('magnet_pad','magnet_hole_d + 2 * magnet_rim'),
        ('magnet_pad_depth','magnet_hole_depth + magnet_rim')]:
        d.userParameters.add(key,value(expression),'mm',key)
    c=d.rootComponent;new=adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    join=adsk.fusion.FeatureOperations.JoinFeatureOperation;cut=adsk.fusion.FeatureOperations.CutFeatureOperation
    for w,z,h,op in [('face_width','0 mm','height - top_band',new),('top_width','height - top_band','top_band',join)]:
        extrude(c,rectangle(c,'Stepped outer block',w,'depth'),z,h,op,'Stepped outer block')
    extrude(c,elbow(c,'bend_r','bend_r + depth','Return outer'), '0 mm','height',join,'Return outer')
    extrude(c,rectangle(c,'Outlet extension','depth','outlet_len','-bend_r - depth','-bend_r - outlet_len'),
            '0 mm','height',join,'Outlet extension')
    body=c.bRepBodies.item(0)
    edges=adsk.core.ObjectCollection.create()
    depth=mm(c,'depth')/10;radius=mm(c,'bend_r')/10;height=mm(c,'height')/10
    for edge in body.edges:
        box=edge.boundingBox
        back=(abs(box.minPoint.y-depth)<1e-6 and abs(box.maxPoint.y-depth)<1e-6
              and not (abs(box.minPoint.x)<1e-6 and abs(box.maxPoint.x)<1e-6))
        cap=(abs(box.minPoint.z)<1e-6 and abs(box.maxPoint.z)<1e-6 or
             abs(box.minPoint.z-height)<1e-6 and abs(box.maxPoint.z-height)<1e-6)
        outer_arc=(edge.geometry.curveType==adsk.core.Curve3DTypes.Arc3DCurveType and
                   abs(edge.geometry.radius-(radius+depth))<1e-6)
        outer_extension=(abs(box.minPoint.x+radius+depth)<1e-6 and abs(box.maxPoint.x+radius+depth)<1e-6)
        if back or cap and (outer_arc or outer_extension):edges.add(edge)
    if edges.count!=9:raise RuntimeError('Expected nine continuous outer edges, got '+str(edges.count))
    fillet_input=c.features.filletFeatures.createInput()
    fillet_input.edgeSetInputs.addConstantRadiusEdgeSet(edges,value('corner_r'),False)
    fillet=c.features.filletFeatures.add(fillet_input);fillet.name='Continuous outer round R10'
    if fillet.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
        raise RuntimeError('Outer fillet: '+fillet.errorOrWarningMessage)
    openings=adsk.core.ObjectCollection.create()
    mouth=-radius-mm(c,'outlet_len')/10
    for face in body.faces:
        geom=face.geometry;box=face.boundingBox
        if geom.surfaceType==adsk.core.SurfaceTypes.CylinderSurfaceType:
            if (abs(geom.radius-radius)<1e-6 and abs(abs(geom.axis.z)-1)<1e-6
                    and abs(geom.origin.x)<1e-6 and abs(geom.origin.y+radius)<1e-6):openings.add(face)
        elif geom.surfaceType==adsk.core.SurfaceTypes.PlaneSurfaceType:
            front=abs(box.minPoint.y)<1e-6 and abs(box.maxPoint.y)<1e-6
            end=abs(box.minPoint.y-mouth)<1e-6 and abs(box.maxPoint.y-mouth)<1e-6
            inner=abs(box.minPoint.x+radius)<1e-6 and abs(box.maxPoint.x+radius)<1e-6
            if front or end or inner:openings.add(face)
    if openings.count!=4:raise RuntimeError('Expected four open faces, got '+str(openings.count))
    shell_input=c.features.shellFeatures.createInput(openings,False)
    shell_input.insideThickness=value('wall_t')
    shell=c.features.shellFeatures.add(shell_input);shell.name='Continuous R6 cavity'
    if shell.healthState!=adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
        raise RuntimeError('Shell: '+shell.errorOrWarningMessage)
    centers=add_magnets(c)
    audit=sketch_audit(d)
    body=c.bRepBodies.item(0);box=body.boundingBox
    return dict(parameters=p,magnet_centers=centers,body_count=c.bRepBodies.count,solid=body.isSolid,
                sketches=audit,volume_mm3=body.physicalProperties.volume*1000,
                bounds_mm=[round(v*10,3) for v in (box.minPoint.x,box.maxPoint.x,box.minPoint.y,box.maxPoint.y,box.minPoint.z,box.maxPoint.z)])


def run(context):
    build(adsk.core.Application.get())

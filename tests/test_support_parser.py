"""Check support accounting for absolute/relative extrusion, resets and retractions."""
import importlib.util,math
from pathlib import Path
root=Path(__file__).parents[1]
spec=importlib.util.spec_from_file_location('support',root/'work/printability/gcode_support.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
folder=root/'work/printability';folder.mkdir(parents=True,exist_ok=True)
fixture=folder/'support-parser-check.gcode'
fixture.write_text('''M82
G92 E0
G1 X0 Y0 Z0.2
;TYPE:Support material
G1 X1 Y0 E1
G92 E0
; FEATURE: Support material interface
G1 X2 Y0 E0.5
M83
G1 X3 Y0 E0.25
G1 E-0.5
G1 E0.5
;TYPE:Perimeter
G1 X4 Y0 E1
''',encoding='utf-8')
result,segments=module.analyze(fixture)
area=math.pi*(1.75/2)**2
assert abs(result['support_volume_mm3']-1.75*area)<.001,result
assert abs(result['deposited_path_volume_mm3']-2.75*area)<.001,result
assert len(segments)==4 and sum(s[-1] for s in segments)==3
print('Support parser absolute/relative/reset/retraction checks passed')

fixture.write_text("M83\nG1 X10 Y10 Z.2\n; FEATURE: Support\nG3 X10 Y10 I1 J0 E2\nG2 X12 Y10 I1 J0 E1\n",encoding='utf-8')
arc_result,arc_segments=module.analyze(fixture)
assert abs(arc_result['support_volume_mm3']-3*area)<.001
assert len(arc_segments)>70
print('Support parser CW/CCW/full-circle arc extrusion checks passed')

for arc in ("G2 X12 Y10 R1 E1", "G3 X12 Y10 Z.4 I1 J0 E1"):
 fixture.write_text("M83\nG1 X10 Y10 Z.2\n; FEATURE: Support\n"+arc+"\n",encoding='utf-8')
 try:module.analyze(fixture)
 except ValueError:pass
 else:raise AssertionError('Unsupported arc accepted: '+arc)
print('Unsupported radius-only/helical arc checks passed')

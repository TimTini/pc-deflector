"""Offline input validation for the upright side intake; geometry needs Fusion."""
import ast
import math
from pathlib import Path
source=(Path(__file__).parents[1]/'fusion/PcDeflectorSide/PcDeflectorSide.py').read_text(encoding='utf-8')
tree=ast.parse(source)
nodes=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='DEFAULTS' for t in n.targets) or isinstance(n,ast.FunctionDef) and n.name=='validate']
ns={'math':math}
exec(compile(ast.Module(body=nodes,type_ignores=[]),'<side-inputs>','exec'),ns)
p=ns['DEFAULTS']
for change in ({},{'depth':100},{'top_band':50},{'bend_r':20}):
 ns['validate'](dict(p,**change))
for change in ({'magnet_d':30},{'magnet_h':30},{'corner_r':4},{'outlet_len':0},{'bend_r':0},{'depth':0},{'wall_t':1.9},{'top_band':181},{'top_width':120},{'height':float('nan')}):
 try:ns['validate'](dict(p,**change))
 except ValueError:pass
 else:raise AssertionError(change)
print('Magnetic side input boundary checks passed; native geometry checked separately')

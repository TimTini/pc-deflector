"""Measure support extrusion from Prusa G-code and save an actual layer preview."""
import json,math,re,struct,zlib,sys
from pathlib import Path

def analyze(path,target=None):
 x=y=z=e=0.;relative=False;kind='';totals={};layers={};segments={}
 with path.open(encoding='utf-8',errors='replace') as handle:
  for line in handle:
   if line.startswith(';TYPE:'):kind=line[6:].strip();continue
   if line.startswith('M83'):relative=True;continue
   if line.startswith('M82'):relative=False;continue
   if line.startswith('G92'):
    match=re.search(r'\bE([-+0-9.]+)',line)
    if match:e=float(match[1])
    continue
   if not line.startswith(('G0 ','G1 ')):continue
   fields={m[1]:float(m[2]) for m in re.finditer(r'\b([XYZE])([-+0-9.]+)',line.split(';')[0])}
   nx,ny,nz=fields.get('X',x),fields.get('Y',y),fields.get('Z',z)
   de=fields.get('E',0) if relative else fields.get('E',e)-e
   if 'E' in fields:e=e+fields['E'] if relative else fields['E']
   if de>0 and math.hypot(nx-x,ny-y)>1e-7:
    totals[kind]=totals.get(kind,0)+de
    layer=round(nz,3)
    if 'support' in kind.lower():
     layers[layer]=layers.get(layer,0)+de
    segments.setdefault(layer,[]).append((x,y,nx,ny,'support' in kind.lower()))
   x,y,z=nx,ny,nz
 area=math.pi*(1.75/2)**2
 support=sum(v for k,v in totals.items() if 'support' in k.lower())*area
 worst=max(layers,key=layers.get) if layers else min(segments)
 result={'file':path.name,'support_volume_mm3':round(support,3),'support_mass_g':round(support*.001*1.27,4),'support_by_type_mm3':{k:round(v*area,3) for k,v in totals.items() if 'support' in k.lower()},'deposition_z_levels':len(segments),'worst_support_layer_z':worst,'all_extrusion_volume_mm3':round(sum(totals.values())*area,3),'analysis_only_not_print_ready':True}
 if target is not None:
  worst=min(segments,key=lambda z:abs(z-target))
  result['preview_layer_z']=worst
 return result,segments[worst]

def preview(path,segments):
 width=height=900;pixels=bytearray([250])*(width*height*3)
 def pixel(x,y,color):
  if 0<=x<width and 0<=y<height:pixels[(y*width+x)*3:(y*width+x)*3+3]=bytes(color)
 for support in (False,True):
  for x,y,nx,ny,is_support in segments:
   if support!=is_support:continue
   a,b,c,d=[round(v/256*850+25) for v in (x,y,nx,ny)];b=height-b;d=height-d
   steps=max(abs(c-a),abs(d-b),1);color=(220,55,40) if support else (45,95,160)
   for i in range(steps+1):pixel(round(a+(c-a)*i/steps),round(b+(d-b)*i/steps),color)
 def chunk(tag,data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
 raw=b''.join(b'\0'+pixels[y*width*3:(y+1)*width*3] for y in range(height))
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))

if __name__=='__main__':
 path=Path(sys.argv[1]);target=float(sys.argv[2]) if len(sys.argv)>2 else None;result,segments=analyze(path,target)
 path.with_suffix('.support.json' if target is None else '.layer.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 preview(path.with_suffix('.support.png' if target is None else '.layer.png'),segments)
 print(json.dumps(result))

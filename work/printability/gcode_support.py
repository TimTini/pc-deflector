"""Measure support extrusion from Prusa G-code and save an actual layer preview."""
import json,math,re,struct,zlib,sys
from pathlib import Path

def moves(path):
 x=y=z=e=0.;relative=False;kind=''
 with path.open(encoding='utf-8',errors='replace') as handle:
  for line in handle:
   if line.startswith(';TYPE:'):kind=line[6:].strip();continue
   if line.startswith('; FEATURE:'):kind=line[10:].strip();continue
   if line.startswith('M83'):relative=True;continue
   if line.startswith('M82'):relative=False;continue
   if line.startswith('G92'):
    match=re.search(r'\bE([-+0-9.]+)',line)
    if match:e=float(match[1])
    continue
   cmd=line.split(' ',1)[0]
   if cmd not in ('G0','G1','G2','G3'):continue
   fields={m[1]:float(m[2]) for m in re.finditer(r'\b([XYZEIJ])([-+0-9.]+)',line.split(';')[0])}
   nx,ny,nz=fields.get('X',x),fields.get('Y',y),fields.get('Z',z)
   de=fields.get('E',0) if relative else fields.get('E',e)-e
   if 'E' in fields:e=e+fields['E'] if relative else fields['E']
   if de>0 and (cmd in ('G2','G3') or math.hypot(nx-x,ny-y)>1e-7):
    if cmd in ('G2','G3'):
     if not ('I' in fields or 'J' in fields):raise ValueError('Arc preview requires relative I/J centers')
     if abs(nz-z)>1e-6:raise ValueError('Helical arc preview is not supported')
    yield kind,round(nz,3),de,(x,y,nx,ny),cmd,fields
   x,y,z=nx,ny,nz


def analyze(path,target=None):
 totals={};layers={};levels=set()
 for kind,z,de,coords,cmd,fields in moves(path):
  totals[kind]=totals.get(kind,0)+de;levels.add(z)
  if 'support' in kind.lower():layers[z]=layers.get(z,0)+de
 area=math.pi*(1.75/2)**2
 support=sum(v for k,v in totals.items() if 'support' in k.lower())*area
 worst=max(layers,key=layers.get) if layers else min(levels)
 chosen=min(levels,key=lambda z:abs(z-target)) if target is not None else worst
 segments=[]
 for kind,z,de,coords,cmd,fields in moves(path):
  if z!=chosen:continue
  x,y,nx,ny=coords;is_support='support' in kind.lower()
  if cmd in ('G2','G3'):
   cx,cy=x+fields.get('I',0),y+fields.get('J',0)
   start=math.atan2(y-cy,x-cx);finish=math.atan2(ny-cy,nx-cx)
   delta=(finish-start)%(2*math.pi) if cmd=='G3' else -((start-finish)%(2*math.pi))
   if abs(delta)<1e-8:delta=2*math.pi if cmd=='G3' else -2*math.pi
   radius=math.hypot(x-cx,y-cy);steps=max(1,math.ceil(abs(delta)/math.radians(5)))
   for i in range(1,steps+1):
    angle=start+delta*i/steps;xx,yy=cx+radius*math.cos(angle),cy+radius*math.sin(angle)
    segments.append((x,y,xx,yy,is_support));x,y=xx,yy
  else:segments.append((x,y,nx,ny,is_support))
 result={'file':path.name,'support_volume_mm3':round(support,3),'support_mass_g':round(support*.001*1.27,4),'support_by_type_mm3':{k:round(v*area,3) for k,v in totals.items() if 'support' in k.lower()},'deposition_z_levels':len(levels),'worst_support_layer_z':worst,'deposited_path_volume_mm3':round(sum(totals.values())*area,3),'analysis_only_not_print_ready':True,'preview_layer_z':chosen}
 return result,segments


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

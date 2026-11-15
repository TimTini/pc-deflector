"""Create a bed-positioned binary STL; Fusion source stays in its assembly frame."""
import json,struct,hashlib
from pathlib import Path

ROOT=Path(__file__).parents[1]
TRANSFORM=[[1,0,0,62],[0,0,1,38],[0,-1,0,30],[0,0,0,1]]

def position(x,y,z):return x+62,z+38,30-y


def prepare(source,target):
    data=source.read_bytes()
    count=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+50*count,'Expected binary STL'
    result=bytearray(b'PC side, back Y30 on bed; rotate X -90 degrees'.ljust(80,b' '))+struct.pack('<I',count)
    low=[float('inf')]*3;high=[-float('inf')]*3
    for i in range(count):
        row=struct.unpack_from('<12fH',data,84+50*i)
        vertices=[position(*row[j:j+3]) for j in (3,6,9)]
        for point in vertices:
            low=[min(a,b) for a,b in zip(low,point)];high=[max(a,b) for a,b in zip(high,point)]
        result.extend(struct.pack('<12fH',row[0],row[2],-row[1],*(x for point in vertices for x in point),row[12]))
    assert all(abs(a-b)<.001 for a,b in zip(low,[22,38,0])),low
    assert all(abs(a-b)<.001 for a,b in zip(high,[234,218,50])),high
    assert low[0]-5>=0 and low[1]-5>=0 and high[0]+5<=256 and high[1]+5<=256
    target.write_bytes(result)
    report={'orientation':'back Y=30 on bed; rotate X -90 degrees','transform_mm':TRANSFORM,
            'bounds_min_mm':low,'bounds_max_mm':high,'bed_mm':[256,256,256],
            'brim_mm':5,'fits_bed_with_brim':True,'source_sha256':hashlib.sha256(data).hexdigest(),
            'output_sha256':hashlib.sha256(result).hexdigest(),'triangles':count}
    target.with_suffix('.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


if __name__=='__main__':
    assert position(0,30,0)==(62,38,0)
    assert position(0,0,180)==(62,218,30)
    print(json.dumps(prepare(ROOT/'out/side-magnetic/pc-side-magnetic.stl',ROOT/'out/side-magnetic/pc-side-magnetic-print.stl')))

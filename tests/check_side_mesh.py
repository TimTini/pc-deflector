"""Check the exported binary STL against the native report without extra libraries."""
import json
import struct
from collections import Counter
from pathlib import Path

root = Path(__file__).parents[1]
data = (root / 'out/side-magnetic/pc-side-magnetic.stl').read_bytes()
count = struct.unpack_from('<I', data, 80)[0]
assert len(data) == 84 + 50 * count
edges = Counter()
adjacency = {}
vertices = set()
volume = 0
for i in range(count):
    raw = struct.unpack_from('<12fH', data, 84 + 50 * i)[3:12]
    a, b, c = [tuple(raw[j:j+3]) for j in (0, 3, 6)]
    vertices.update((a, b, c))
    for u, v in ((a,b), (b,c), (c,a)):
        edges[u,v] += 1
        adjacency.setdefault(u,set()).add(v)
        adjacency.setdefault(v,set()).add(u)
    volume += (a[0]*(b[1]*c[2]-b[2]*c[1]) + a[1]*(b[2]*c[0]-b[0]*c[2]) + a[2]*(b[0]*c[1]-b[1]*c[0]))/6
assert all(n == 1 and edges[v,u] == 1 for (u,v),n in edges.items()), 'Nonmanifold or inconsistent winding'
unseen = set(vertices)
components = 0
while unseen:
    components += 1
    stack = [unseen.pop()]
    while stack:
        for vertex in adjacency[stack.pop()]:
            if vertex in unseen:
                unseen.remove(vertex)
                stack.append(vertex)
assert components == 1
bounds = [q for i in range(3) for q in (min(v[i] for v in vertices), max(v[i] for v in vertices))]
assert bounds == [-40,172,-20,30,0,180]
native = json.loads((root/'out/side-magnetic/native.json').read_text(encoding='utf-8'))
assert native['success']
assert abs(abs(volume)-native['baseline']['volume_mm3']) / native['baseline']['volume_mm3'] < 0.001, (volume,native['baseline']['volume_mm3'])
result = dict(triangles=count, connected_components=components, closed_oriented_edges=True,
              bounds_mm=bounds, volume_mm3=round(abs(volume),2), self_intersection='not_run')
(root/'out/side-magnetic/mesh.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(result)

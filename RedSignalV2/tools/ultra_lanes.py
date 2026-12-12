"""Rebuild after the per-entity surface survey; import only through Studio."""
import ultra_lines,ultra_edges
from studio_v2 import read,write
from geometry import Model
if __name__=='__main__':
 scene=read('ultra_plant_done')
 m=Model()
 stats=ultra_lines.build(m,scene)
 print(stats['counts'])
 assert all(abs(q[2]-1)<.001 for q in stats['crossings'])
 write('ultra_stripes',stats)
 slots=ultra_edges.build(m,scene)
 write('ultra_slots',slots)
 m.save('RS46Street',reuse=True)

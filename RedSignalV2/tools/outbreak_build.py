"""Build one packed material, 14 replacement traffic batches and street dressing."""
from studio_v2 import read, write
from geometry import Model
import outbreak_cars, outbreak_layout, outbreak_props, outbreak_surface, outbreak_ground

KEY='RS54Outbreak'

def replacements(scene):
 lookup={e['name']:e for e in scene}
 ids={lookup[f'RS46Traffic Queue{i:02}']['id']:f'Jam54{i:02}' for i in range(14)}
 assert len(ids)==14
 return ids

def build():
 scene=read('outbreak_before')
 model=Model()
 groups=outbreak_layout.plan(scene)
 j=0
 for name,g in zip(replacements(scene).values(),groups):
  model.group(name,(round(sum(c['x'] for c in g)/len(g),2),0,round(sum(c['z'] for c in g)/len(g),2)))
  for c in g:
   outbreak_cars.draw(model,c,j)
   j+=1
 outbreak_props.build(model,scene)
 details=outbreak_ground.build(model,scene,groups)
 write(KEY+'_details',details)
 write(KEY+'_layout',groups)
 model.save(KEY,atlas_fn=outbreak_surface.atlas)

if __name__=='__main__':build()

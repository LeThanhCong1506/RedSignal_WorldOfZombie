from studio_v2 import read,write,D,vec
def run(s,cmd,args):
 if cmd=='before':
  write('old-camera',s.call('camera-get-state'))
  s.photo('before/original')
  b={}
  for i in 'Ojzwx1QW QK7wdlqH iLBeawXE lRfbDGFY dvR82P3X esAcJyJ9 QjFQlS3V FaMWnMVX nLmS8MPe BZfU0J0n gUSXK2Xi'.split():
   b[i]=s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=i)
  write('bounds',b)
  s.resource('game-tools')
  write('surface',s.call('asset-get',assetId=next(e['materials'][0] for e in read('baseline') if e['name']=='RS29 RescueBays')))
  for n,p,r in read('cameras'):
   if not (D/('before/'+n+'.png')).exists():s.shot('before/'+n,p,r,940,590)
   print(n,flush=True)
 else:
  from install import execute
  execute(s,cmd,args)

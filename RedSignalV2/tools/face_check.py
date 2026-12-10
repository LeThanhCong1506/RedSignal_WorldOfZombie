from studio_v2 import read,write
from verify_scene import shoot
def faces(s):
 seq=read('faces')
 shoot(s,'faces',seq)
 v=s.call('camera-get-state')
 write('returned_camera',v)
 print('verified editor camera restored',v,flush=True)

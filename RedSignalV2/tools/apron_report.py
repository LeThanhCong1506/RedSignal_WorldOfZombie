"""Side-by-side MCP evidence without redrawing the ground or editing out gizmos."""
from media import face,Image,ImageDraw,bg,ivory,mint,gold,grey
from studio_v2 import D,read
from apron_qa import Q
from publish import eq
import json,zipfile
titles={
 'current':'Góc người chơi gửi  /  Nhìn về trạm A',
 'angle':'Từ đường phía bắc về sân tiếp nhận',
 'north':'Mặt bằng lô cũ  /  Bắc ở trên',
 'area':'Gara mới và lô cũ hai bên đường V17',
 'garage':'Cửa gara nhìn ra vạch qua đường',
 'island':'Dải đi bộ phía đông và lối sang khu y tế',
 'road':'Từ cửa chợ về điểm rẽ',
 'back':'Từ đường công cộng nhìn về trạm',
 'tent':'Sân phía tây và lều cứu thương',
 'zebra':'Từ M35 nhìn về gara',
 'bays':'Ô xe cứu thương và lối cáng',
 'junction':'Lối rẽ giữa chợ và đại lộ',
 'west':'Phía tây trạm và lối vào sân'}
def report():
 Q.mkdir(exist_ok=True,parents=True)
 seq=read('apron_pre_poses');after=read('yard_ready_poses')
 assert seq==after[:len(seq)] and set(titles)=={q[0] for q in seq}
 assert read('yard_ready_build')['success']
 for j,(n,p,r) in enumerate(seq,1):
  left,right=[Image.open(D/f/(n+'.png')).convert('RGB') for f in ['apron_pre','yard_ready']]
  assert right.convert('L').getextrema()[1]-right.convert('L').getextrema()[0]>45
  assert left.size==right.size==(1120,760)
  w,h=left.size
  out=Image.new('RGB',(2*w+78,h+195),bg);d=ImageDraw.Draw(out)
  d.rectangle((27,25,38,60),fill='#ec624f')
  d.text((57,18),'REDSIGNAL    /    '+titles[n],font=face(34),fill=ivory)
  d.text((out.width-28,30),'RESCUE  07     /     %02d'%j,font=face(22),fill=grey,anchor='ra')
  for x,tag,shot,k in [(26,'TRƯỚC',left,gold),(52+w,'SAU',right,mint)]:
   d.text((x,79),tag,font=face(22),fill=k)
   out.paste(shot,(x,117))
  d.text((26,h+141),'Camera Craftland Studio cùng tọa độ và góc xoay. Ảnh giữ nguyên các ký hiệu của editor.',font=face(21,False),fill=grey)
  out.save(Q/(n+'.jpg'),quality=94,subsampling=0)
  if n in ['north','current','area','junction']:right.save(Q/(n+'-sau.jpg'),quality=96,subsampling=0)
 for n,p,r in after[len(seq):]:
  im=Image.open(D/'yard_ready'/(n+'.png')).convert('RGB')
  im.save(Q/(n+'.jpg'),quality=95,subsampling=0)
 names=['yard_ready_build','apron_final_edits','apron_pre_camera','yard_ready_camera','apron_pre_poses','yard_ready_poses','RS45StationTrim','RS45StationTrim_lib','RS35District_signs','apron_bounds']
 for k in ['resource','server','editor','build','client']:
  key='yard_ready_log_'+k
  assert read(key)==[]
  names.append(key)
 with zipfile.ZipFile(Q/'mcp.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  z.write(D/'apron_before.json','before.json')
  z.write(D/'yard_ready_saved.json','after.json')
  z.write(D/'apron_verified.json','verification.json')
  for n in names:z.write(D/(n+'.json'),n+'.json')
 r=read('apron_verified')
 assert not r['review'] and not r['building_failures']
 (Q/'kiem-tra.json').write_text(json.dumps({k:r[k] for k in ('areas_before','areas_after','changed','review','local')},ensure_ascii=False,indent=2),encoding='utf8')
 print('camera pairs',len(seq),'extra checks',len(after)-len(seq),'edits',len(r['changed']))
if __name__=='__main__':report()

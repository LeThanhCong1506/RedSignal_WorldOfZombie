"""Camera comparisons and an offline, self-contained index for the team."""
from studio_v2 import D,ROOT,read
from media import board,face,Image,ImageDraw,bg,ivory,mint,grey,gold,sample
from publish import eq
import av,json,zipfile
from fractions import Fraction
Q=ROOT/'QA/RedSignal_M1/Inside'
Q.mkdir(exist_ok=True,parents=True)
FINAL='fit_stable'
def after(k):
 return (FINAL if (D/FINAL/(k+'.png')).exists() else 'fit_final')+'/'+k
areas=[
 ('Gara cứu hộ A','garage',[
 ('garageDesk','Bàn dụng cụ và tủ đồ'),('radio','Trực điều phối ca đêm'),
 ('garageMedic','Tủ tiếp tế và cửa sổ'),('garageDoor','Khoang xe và cửa ra'),
 ('Aentry','Từ sân nhìn vào')]),
 ('Chợ Westside','shop',[
 ('shopShelf','Kệ thực phẩm và nhãn giá'),('shopN','Lối nhận hàng và bảng tin'),
 ('shopS','Cửa ra phố và quầy thu ngân'),('shopCooler','Tủ lạnh và quầy nhận hàng'),
 ('shopTill','Máy in hóa đơn'),('Mentry','Từ vỉa hè nhìn vào')]),
 ('Meridian B  /  sảnh','hall',[
 ('hallEast','Đăng ký và ghế chờ'),('hallDesk','Quầy trực đêm'),
 ('triage','Bảng điều phối sơ tán'),('relay','Cầu dao'),('shutter','Cửa cuốn lên sân đáp'),
 ('arrival','Từ cửa chính nhìn vào')]),
 ('Meridian B  /  văn phòng','security',[
 ('desk','Ba màn hình minh họa cố định'),('securityW','Tủ chìa khóa và kệ vật tư'),
 ('office','Phòng trực hướng về thang'),('rearRoom','Kệ hồ sơ và hộp lưu trữ'),
 ('rearExit','Dãy tủ khóa phía tây'),('store','Lối giữa kho hồ sơ')]),
 ('Meridian B  /  thang D','',[
 ('southTurn','Khoảng trống trên chiếu nghỉ'),('skyDoor','Cửa lên sân đáp'),
 ('steps','Nhìn từ chân thang'),('turn','Đổi hướng giữa hai vế thang'),
 ('lookout','Tầm nhìn về tháp C')]),
 ('Tháp C  /  North Park','atrium',[
 ('atriumLift','Sảnh thang máy và bảng tầng'),('atriumDesk','Quầy khách đến'),
 ('Centry','Cửa công viên nhìn vào')]),
 ('Ga Đông','concourse',[
 ('board','Bảng hủy chuyến cuối'),('ticket','Quầy bán vé và ô chuyển vé'),
 ('kiosk','Máy bán vé ngừng hoạt động'),('waiting','Ghế chờ và bản đồ tuyến'),
 ('Eentry','Từ lối vào nhìn về sân ga')])]
featured='garageDesk radio garageMedic shopShelf shopCooler shopS hallEast desk securityW rearRoom rearExit southTurn skyDoor atriumLift atriumDesk board ticket waiting'.split()
def frames():
 for place,prefix,details in areas:
  for k,sub in details:yield k,place,sub
  if not prefix:continue
  for side,direction in zip('NESWU',['Bắc','Đông','Nam','Tây','Trần']):
   k=prefix+side
   if k not in dict(details):yield k,place,direction
def video():
 stream=av.open(str(Q/'noi-that.mp4'),'w')
 v=stream.add_stream('libx264',rate=10)
 v.width=1600;v.height=720;v.pix_fmt='yuv420p';v.options={'crf':'18','preset':'veryfast','threads':'3'}
 for j,k in enumerate(featured):
  im=Image.open(Q/(k+'.jpg')).convert('RGB')
  for a in range(30):
   fr=av.VideoFrame.from_image(im)
   fr.pts=j*30+a;fr.time_base=Fraction(1,10)
   for b in v.encode(fr):stream.mux(b)
 for b in v.encode():stream.mux(b)
 stream.close()
 with av.open(str(Q/'noi-that.mp4')) as clip:assert sum(1 for _ in clip.decode(video=0))==len(featured)*30
def poster(keys,file):
 w=528;h=332
 page=Image.new('RGB',(w*2+74,112+(h+62)*len(keys)),bg)
 d=ImageDraw.Draw(page)
 d.rectangle((26,26,36,57),fill='#ee6b57')
 d.text((52,21),'REDSIGNAL     /     NỘI THẤT MÀN 1',font=face(27),fill=ivory)
 for j,(k,place,sub) in enumerate(keys):
  y=78+j*(h+62)
  d.text((26,y),place+'    ·    '+sub,font=face(19),fill=ivory)
  for i,(folder,text,col) in enumerate([('fit_before','TRƯỚC',gold),(after(k).split('/')[0],'SAU',mint)]):
   x=26+i*(w+22)
   sample(page,folder+'/'+k,(x,y+34),w,h)
   d.rectangle((x,y+34,x+89,y+65),fill=bg)
   d.text((x+9,y+37),text,font=face(16),fill=col)
 d.text((26,page.height-40),'Camera MCP trong Craftland Studio  /  Cùng vị trí và hướng nhìn',font=face(16,False),fill=grey)
 page.save(Q/file,quality=94,subsampling=0)
def render():
 seq=list(frames());look={v[0]:v for v in seq}
 poses=read('fit_final_poses')
 assert all(q in poses for q in read(FINAL+'_poses'))
 assert all(after(k).startswith(FINAL) for k in look if k=='Mentry' or k.startswith('shop'))
 assert len(look)==len(seq)==len(poses) and set(look)=={v[0] for v in poses}
 assert poses==read('fit_before_poses')
 datasets=['fit_before','fit_after','fit_rebind','fit_details','fit_final',FINAL+'_test',FINAL]
 for name in datasets:
  assert eq(read(name+'_camera'),read(name+'_restored'),.0005)
 assert read(FINAL+'_build')['success']
 rows=[]
 for j,(k,title,note) in enumerate(seq,1):
  a='fit_before/'+k;b=after(k)
  left=Image.open(D/(a+'.png'));right=Image.open(D/(b+'.png'))
  assert left.size==right.size==(940,590)
  im=board(title+'   ·   '+note,'Cùng góc camera trong Studio. Vòng xanh, biểu tượng loa và trục tọa độ là ký hiệu của editor.',a,b,j)
  im.save(Q/(k+'.jpg'),quality=92,subsampling=0)
  rows.append(dict(key=k,title=title,caption=note,source=b))
 poster([('garageE','Gara cứu hộ A','Khu tiếp tế và đường khí nén')]+[look[k] for k in ['shopShelf','hallEast','skyDoor']],'tong-hop.jpg')
 poster([look[k] for k in ['desk','atriumLift','board']],'phong-truc.jpg')
 for k,first in [('desk','fit_after'),('southTurn','fit_after'),('shopS','fit_details')]:
  board(look[k][1]+'   ·   '+look[k][2],'Lượt kiểm lại trong Studio sau khi hiệu chỉnh vật liệu, trần sảnh và biển chỉ đường.',first+'/'+k,FINAL+'/'+k,1,('LƯỢT ĐẦU','BẢN ĐÃ SỬA')).save(Q/('fix-'+k+'.jpg'),quality=93)
 index(rows);video()
 names=['inside_before','inside_metrics','inside_groups','RS42Inside','RS43InteriorTrim','RS42Inside_lib','RS43InteriorTrim_lib','RS42Inside_signs','inside_mat_new','fit_final_edits']
 for cat in ('server','client','build','editor','resource'):
  names.append(FINAL+'_log_'+cat)
  assert read(names[-1])==[]
 for dataset in datasets:
  names.extend(dataset+'_'+item for item in ('camera','restored','poses'))
 with zipfile.ZipFile(Q/'mcp.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  z.write(D/(FINAL+'_saved.json'),'final.json')
  for key in names+[FINAL+'_build']:z.write(D/(key+'.json'),key+'.json')
 manifest=dict(angles=poses,video=featured,comparisons=rows)
 (Q/'goc-chup.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
 print('Verified pairs',len(rows),'video',3*len(featured),'seconds')
def index(rows):
 blocks=[];nav=[]
 for j,(area,_,_) in enumerate(areas):
  nav.append(f'<a href="#r{j}">{area}</a>')
  links=''.join(f'<a href="{r["key"]}.jpg"><img loading="lazy" width="1600" height="720" alt="{r["caption"]}" src="{r["key"]}.jpg"><span>{r["caption"]}</span></a>' for r in rows if r['title']==area)
  blocks.append(f'<section id="r{j}"><h2>{area}</h2><div>{links}</div></section>')
 (Q/'index.html').write_text('''<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RedSignal · Nội thất</title>
<style>body{background:#101b23;color:#f2f4ee;font:17px/1.5 "Segoe UI",sans-serif;max-width:1580px;margin:auto;padding:3vw}p{color:#bed1d5}a{color:#8de4c2;text-decoration:none}nav{display:flex;gap:12px;flex-wrap:wrap}nav a{border:1px solid #33515a;padding:6px 13px;border-radius:5px}div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(570px,100%),1fr));gap:18px}div a{display:grid;gap:10px;background:#172730;padding:8px 8px 15px}a:hover{outline:1px solid #ffc170}span{padding-left:12px}img{width:100%;height:auto}h2{color:#ffbf73;margin-top:50px}</style>
<h1>RedSignal &nbsp; / &nbsp; Nội thất màn 1</h1>
<p>63 cặp ảnh camera trong Craftland Studio. Bấm vào từng cặp để xem lớn. <a href="noi-that.mp4">Xem video đối chiếu 54 giây</a></p><nav>'''+''.join(nav)+'</nav>'+''.join(blocks)+'</html>',encoding='utf8')
if __name__=='__main__':render()

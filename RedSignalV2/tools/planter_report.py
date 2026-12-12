"""Side-by-side editor evidence for both the finished road and the six gardens."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from media import board
from studio_v2 import read,ROOT,D
Q=ROOT/'QA/RedSignal_M1/GardenA'
pages=[
 ('user','Gara A  /  Từ góc ban đầu','Tim đường, vạch dừng, lối sang đường và các bồn cây sau hai lượt sửa.'),
 ('long','Lối bộ cạnh trạm cứu hộ','Cụm lá thấp dọc viền, lá cao ở giữa. Dải dẫn hướng bên trái vẫn thông.'),
 ('longtop','Bồn dài  /  Nhìn thẳng từ trên','Cây và cỏ được giới hạn trong bồn dài 6,92 m tại góc sân cứu hộ.'),
 ('seat','Ghế trên vỉa hè phía đông','Bổ sung giá đỡ tựa, nẹp ghế, bản đế và hai tầng cây sau lưng ghế.'),
 ('entry','Từ mép nút giao','Đầu vạch ngang và lối dẫn vào chợ vẫn trống.'),
 ('close','Góc thấp dọc thành bồn','Viền đá chia đốt, gờ gỗ, lớp lót và đất thấp hơn miệng bồn.'),
 ('mulch','Góc sát mặt đất','Gân lá, cỏ nhỏ và lá khô trong lớp đất phủ.'),
 ('foot','Chân ghế sát mặt lát','Bốn chân ghế có bản đế tiếp đất. Thanh đứng đỡ hai nan tựa lưng.'),
 ('benchwide','Hai bồn phía đông  /  Từ trên','Cả hai ghế quay vào vỉa hè. Bụi cây nằm phía sau ghế.'),
 ('east','Từ bên kia vỉa hè','Nhìn từ phía đường qua bồn thứ hai tới lối dành cho người đi bộ.'),
 ('sign','Sát biển Rescue Station 07','Tán lá nằm dưới biển, không che tên trạm.'),
 ('west','Phía tây sân','Bồn phía kho nhìn từ sân hậu cần.'),
 ('tent','Lối vào khu cứu hộ','Bụi cây phía lều nhìn từ lối vào.'),
 ('longside','Nhìn ngang qua bồn dài','Kiểm tra tầm nhìn sang phía xe cứu thương.'),
 ('gate','Từ cổng gara A','Vạch qua đường, cọc chắn và khoảng trống quanh lối lên vỉa hè.')]
def report():
 Q.mkdir(parents=True,exist_ok=True)
 assert read('garden_final_poses')==read('garden_pre_poses')
 assert read('garden_build')['success']
 qa=read('garden_reopen_qa')
 road=read('junction_qa_garden_reopen')
 assert not any(read('garden_log_'+cat) for cat in ['client','server','editor','resource','build'])
 text=['# Gara A  /  Đường vào trạm và bồn cây','',
       '[14 góc liên quan đến giao lộ](../JunctionA/README.md) · [Video giao lộ trước khi thay cây](../JunctionA/doi-chieu.mp4)','',
       '## Kiểm tra sau khi lưu và mở lại','',
       'Hai chiều mỗi bên 3 m. Cả ba vạch đi bộ rộng 2,40 m. Trên ảnh 1.120 × 760 px nhìn thẳng xuống, ba đoạn tim ngang cùng giữa hàng 453 và sáu phần tim dọc cùng giữa cột 559 và 560. Đây là kết quả tại các vùng đo trong ảnh editor.',
       '','Không ghi nhận thiếu nền trong 335.121 điểm đo đường và mép nối. Kiểm lại 21 vệt di chuyển quanh trạm cùng 8.851 mẫu trên đường của đội. Không phát hiện vật cản theo dữ liệu va chạm đã thu được. Còn 64 mesh toàn scene thiếu dữ liệu mặt chi tiết.',
       '','Sáu bồn có '+str(sum(q['clusters'] for q in qa['beds']))+' cụm lá chính và '+str(sum(q['groundcover'] for q in qa['beds']))+' cụm thấp. Kiểm tra 1.350 điểm đáy bồn cùng bốn vị trí chân ghế. Không đổi 27 vùng va chạm của sân và không thêm vùng va chạm cho cây.',
       '',f"So với mốc sau khi sửa đường, cả khu tăng {qa['added_entities']} đối tượng và {qa['triangle_delta']:,} tam giác hiển thị.".replace(',','.')+' Một vật liệu dùng chung cho cả sáu bồn cây. Số tam giác không cho biết Cost hay FPS.',
       '','Build release thành công. Năm nhóm log MCP không trả lỗi tại thời điểm lấy mẫu. Ảnh và phép đo từ Studio. Chưa chạy Play 1 Client, chưa đọc được Cost sau thay đổi.','',
       '## Ảnh camera Studio','',
       '| Góc trước và sau | Nội dung |','| --- | --- |']
 for i,(name,title,note) in enumerate(pages,1):
  left='garden_pre/'+name
  if name in ('user','gate'):
   assert read('junction_pre_poses')[0]==next(p for p in read('garden_final_poses') if p[0]=='user')
   assert {p[0]:p for p in read('junction_pre_poses')}[name]==next(p for p in read('garden_final_poses') if p[0]==name)
   left='junction_pre/'+name
  right='garden_final/'+name
  with Image.open(D/(left+'.png')) as a, Image.open(D/(right+'.png')) as b:
   assert a.size==b.size==(1120,760)
   if name in ('long','longtop','seat','east','sign','west','tent','close'):
    img=np.asarray(b.convert('RGB'),float)
    pixels=int(np.sum((img[:,:,1]>img[:,:,2]+6)&(img[:,:,1]>img[:,:,0]+3)))
    print(name,pixels)
    assert pixels>300,name
  board(title,note,left,right,i).save(Q/(name+'.jpg'),quality=95,subsampling=0)
  text.append(f'| [{title}]({name}.jpg) | {note} |')
 (Q/'README.md').write_text('\n'.join(text)+'\n',encoding='utf8')
 (Q/'kiem-tra.json').write_text(json.dumps(dict(geometry=qa,roads=road['road'],team=road['nav'],views=read('garden_final_poses')),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 film()

def film():
 import av
 cut=[('user','Gara A  /  Góc ban đầu'),('cross','Nút chữ T nhìn thẳng từ trên'),
      ('approach','Trục đường vào trạm'),('gate','Từ cổng gara'),
      ('entry','Vỉa hè cạnh lối đi bộ'),('long','Bồn dài trước trạm'),
      ('longtop','Cụm cây nhìn thẳng từ trên'),('seat','Ghế phía đông')]
 notes={n:note for n,title,note in pages}
 notes.update(cross='Một tim đường ngang. Vạch dừng chỉ nằm trên làn xe đi tới nút giao.',
              approach='Hàng xe nằm trong một làn. Làn còn lại thông về phía gara.')
 path=Q/'gara-a.mp4'
 with av.open(str(path),'w') as mux:
  st=mux.add_stream('libx264',rate=10)
  st.width,st.height,st.pix_fmt=1600,720,'yuv420p'
  st.options={'threads':'3','preset':'veryfast','crf':'17'}
  for j,(n,title) in enumerate(cut):
   left=('junction_pre/' if j<4 else 'garden_pre/')+n
   right=('junction_final/' if n in ('cross','approach') else 'garden_final/')+n
   rgb=np.asarray(board(title,notes[n],left,right,j+1))
   for _ in range(30):
    for pkt in st.encode(av.VideoFrame.from_ndarray(rgb,format='rgb24')):mux.mux(pkt)
  for pkt in st.encode():mux.mux(pkt)
 with av.open(str(path)) as video:
  assert sum(1 for frame in video.decode(video=0))==240
 with (Q/'README.md').open('a',encoding='utf8') as f:
  f.write('\n[Video đối chiếu 24 giây](gara-a.mp4) ghép từ ảnh tĩnh. Hai góc từ trên nhìn phần vạch đường được chụp sau khi sửa giao lộ, trước khi thay cây.\n')
  f.write('\nBản cuối dùng khung RS50Garden, lưới cây RS50Leaf, texture RS50Shade và vật liệu RS50Botanical0. Các tài nguyên thử còn lại vẫn ở thư viện Studio. Chúng không còn gắn với bồn cây trong scene.\n')
if __name__=='__main__':report()

"""Evidence from unmodified paired Studio captures. Use the post-refresh view only."""
from PIL import Image,ImageDraw
import numpy as np, av,json
from studio_v2 import D,read
from media import board,face
from outbreak_map import Q,draw

BOOK=[
 ('jamTop','Meridian   /   Nhìn thẳng xuống','Bốn xe đỗ dọc một bên được thay bằng bảy xe dồn thành hai cụm. Giữa hai cụm còn khoảng hở.'),
 ('broad','Meridian   /   Đầu phố','Xe dừng chéo theo hai hướng. Rào chuyển làn và đồ rơi kéo dài tới chỗ xe chết máy.'),
 ('jam','Meridian   /   Tầm mắt','Giữ lối nhìn dọc đại lộ. Đầu xe quay ngang, cửa mở và vệt phanh cho thấy hàng xe bị vỡ.'),
 ('patrol','Phòng khám   /   Xe cứu trợ','Cụm đèn trên nóc bị vỡ một đầu. Cửa xe mở về phía mặt đường.'),
 ('luggage','Cổng gara   /   Xe chở đồ','Vali cột bằng đai trên giá nóc. Thân sơn tróc và giấy sơ tán dán phía hông.'),
 ('medGate','Trạm 07   /   Phân loại cấp cứu','Cáng, túi cứu thương và cọc đổ nằm bên cạnh đường ra của đội.'),
 ('marketRail','Chợ   /   Điểm hết hàng','Chắn cửa phụ, đóng gỗ vào ô kính và để vài hộp đồ ăn cạnh sọt. Giữ lối chính xuyên chợ.'),
 ('spilled','Chợ   /   Điểm giao hàng','Xe đẩy đổ, đồ hộp lăn ra mép sân, một cọc bị hất nằm ngang.'),
 ('cut','Đại lộ   /   Chốt chuyển hướng','Đặt rào sau vệt phanh, lệch khỏi vạch qua đường và trục đi bộ.'),
 ('close','Đường lên chợ   /   Taxi bỏ lại','Ô kính bên hông và kính sau có mức hư hại riêng. Giấy tờ vương dọc thân xe.'),
 ('coffee','Dusk Coffee   /   Mặt tiền','Quán bị niêm phong. Bàn nước và ghế ngã nằm phía trong dải vỉa hè.'),
 ('checkin','Meridian   /   Quầy đăng ký','Chốt bỏ dở nằm phía trái cửa. Đường vào sảnh ở bên phải.'),
 ('railWide','Ga Đông   /   Trước chốt','Sáu xe kẹt ở hai phía. Hướng dừng và khoảng cách giữa các xe thay đổi theo chiều tới ga.'),
 ('railPass','Ga Đông   /   Làn sát chốt','Hai xe quay ngang, kính vỡ và mảnh cản rơi trên mặt đường.'),
 ('lostBags','Ga Đông   /   Chuyến cuối','Hành lý nằm dưới bảng hủy chuyến. Vali mở nắp, quần áo và vé rơi còn ở đó.'),
 ('south','Đường lên chợ   /   Làn đối diện','Giữ một làn đi bộ qua hàng xe. Chừa vạch sang đường và khoảng tránh ở đầu chợ.'),
 ('parked','Chợ   /   Ngã tư','Xe quay ngang sau chỗ giao nhau, chừa khoảng trống để băng qua.'),
 ('evac','Đại lộ   /   Từ ngoài chợ','Đội vẫn thấy tín hiệu cứu hộ giữa các khối nhà.'),
 ('north','Đường phía bắc','Xe nằm rải rác ở rìa thành phố. Giữa các sự cố có đoạn đường vắng.'),
 ('dock','Khu bến hàng','Kiểm tra hướng xe và tầm nhìn sát rìa phía tây.'),
 ('ne','Phía đông bắc','Đối chiếu các xe cạnh đường nối và khoảng trống còn lại trên làn.'),
 ('arcade','Khu mua sắm','Rà cụm xe ở phía đông chợ và lối đi cạnh cửa hàng.'),
 ('park','Công viên','Kiểm tra các xe dừng ở phía nam công viên và trục nhìn qua khu phố.'),
 ('eastHigh','Ga Đông   /   Nhìn thẳng xuống','Kiểm tra khoảng hở giữa các thân xe, mép đường và lối tới nhà ga.'),
 ('cross','Meridian   /   Hướng nhìn ngược','Nhìn về phía xe van chở hành lý. Khung xanh và trục màu là ký hiệu của Studio.')]
def run():
 q=read('outbreak_qa_reopen')
 assert not q['failed'] and read('outbreak_build')['success']
 logs={k:read('outbreak_log_'+k) for k in ('editor','client','server','resource','build')}
 assert not any(logs.values()),str(logs)[:200]
 pre={k:(p,r) for k,p,r in read('outbreak_pre_poses')}
 post={k:(p,r) for k,p,r in read('outbreak_review_poses')}
 Q.mkdir(parents=True,exist_ok=True)
 draw()
 pages=[];diff={}
 for j,(name,title,note) in enumerate(BOOK):
  assert pre[name]==post[name]
  left='outbreak_pre/'+name;right='outbreak_review/'+name
  with Image.open(D/(left+'.png')) as a,Image.open(D/(right+'.png')) as b:
   assert a.size==b.size==(1120,760)
   diff[name]=round(float(np.mean(np.abs(np.asarray(a.convert('RGB'),float)-np.asarray(b.convert('RGB'),float)))),4)
  assert face(23,False).getlength(note)<=1536,note
  board(title,note,left,right,j+1).save(Q/(name+'.jpg'),quality=95,subsampling=0)
  pages.append(f'| [{title}]({name}.jpg) | {note} |')
 print('paired',len(BOOK),'image differences',diff)
 cut=('jamTop','broad','patrol','medGate','luggage','marketRail','close','cut','coffee','checkin','railWide','lostBags')
 with av.open(str(Q/'doi-chieu.mp4'),'w') as mux:
  st=mux.add_stream('libx264',rate=10)
  st.width,st.height,st.pix_fmt=1600,720,'yuv420p'
  st.options={'threads':'3','preset':'veryfast','crf':'17'}
  for name in cut:
   with Image.open(Q/(name+'.jpg')) as img:pixels=np.asarray(img.convert('RGB'))
   for _ in range(30):
    for pkt in st.encode(av.VideoFrame.from_ndarray(pixels,format='rgb24')):mux.mux(pkt)
  for pkt in st.encode():mux.mux(pkt)
 with av.open(str(Q/'doi-chieu.mp4')) as video:assert sum(1 for _ in video.decode(video=0))==len(cut)*30
 q.update(glass=read('RS54Fleet_stats'),comparison_cameras={n:pre[n] for n in diff},image_deltas=diff,
  release_build=True,error_logs=logs,playtested=False,studio_cost=None,fps=None,car_groups=read('RS54Outbreak_layout'))
 (Q/'kiem-tra.json').write_text(json.dumps(q,indent=2,ensure_ascii=False),encoding='utf8')
 intro=['# RedSignal · Phố sơ tán','',
  '[Bố trí 48 xe](bo-tri-xe.png) · [Video so sánh 36 giây](doi-chieu.mp4) · [Tọa độ và số liệu](kiem-tra.json)','',
  'Các góc chụp từ camera Craftland Studio dùng cùng vị trí và hướng nhìn. Video ghép từ 12 cặp ảnh. Khung xanh, mũi tên màu và biểu tượng là lớp hiển thị của Studio.',
  '','## Phân bố xe và dấu vết','',
  'Giữ khoảng lặng ở các tuyến vòng ngoài. Tập trung hai hàng xe vỡ đội hình trên đại lộ Meridian và trước ga Đông. Một số hành khách còn để vali trên nóc, một số bỏ xe mở cửa. Mảnh cản và kính tập trung ở đầu xe móp. Vệt phanh đi theo hướng bánh sau.',
  '',
  'Mô hình và texture được tạo cho RedSignal. Bốn ảnh tham khảo người chơi gửi giúp định hướng chốt sơ tán, mật độ xe và khoảng trống. Cách dùng xe và mảnh vụn để dẫn mắt cũng tham khảo [Brooklyn Streets](https://www.artstation.com/artwork/1NVYL2).',
  '','## Kiểm tra','',
  '- 14 nhóm gồm 28 sedan, 15 xe van, 5 taxi. Có 18 xe bị bỏ lại với hư hại nhẹ, 16 xe hư hại sau va chạm và 14 xe hư hại nặng. 17 xe mở hé cửa. Xe cứu thương và các xe có sẵn ở khu khác nằm ngoài số này.',
  '- Rà 12.528 điểm mặt đường, trong đó có 384 điểm ở lốp. Đối chiếu với 89 vị trí vạch qua đường và bến đỗ. Khoảng cách nhỏ nhất từ vỏ xe hoặc cửa đến tim tuyến đã đo là 1,45 m.',
  '- Kiểm tra 37.350 điểm đỡ cho chi tiết đường. Có chi tiết trên 82 trong 85 đoạn khảo sát. Chừa trống ba đoạn hẹp M37, M38 và M39.',
  '- 8.851 mẫu trên hai tuyến không gặp va chạm hộp, vật thể có sẵn đã đo hoặc mặt đường bị thiếu. 48 phép kiểm tra công trình đạt. Phép đo có giới hạn ở các bề mặt và va chạm đã nhận diện. Còn 64 mesh chưa có dữ liệu hình học đầy đủ trong bộ kiểm tra tuyến.',
  '- Scene tăng từ 2.103 lên 2.127 đối tượng. Tái sử dụng 14 nhóm xe và tắt bốn xe xếp hàng cũ. Dùng chung một vật liệu cho 38 nhóm hiển thị ở đợt này. Thông tin này chưa cho biết Cost hay FPS.',
  '- Build Release thành công. Đọc log lỗi của editor, build, tài nguyên, client và server sau build. Chưa chạy Play 1 Client hoặc thử đội nhiều người.',
  '','## Đối chiếu từng góc','','| Góc chụp | Nội dung |','|---|---|']
 (Q/'README.md').write_text('\n'.join(intro+pages)+'\n',encoding='utf8')
if __name__=='__main__':run()

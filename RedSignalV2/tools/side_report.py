"""Matched evidence of district evacuation damage seen from the street."""
from PIL import Image
from studio_v2 import ROOT,D,read
from media import board,face
import json,av,numpy as np

Q=ROOT/'QA/RedSignal_M1/Street55'
BOOK=[
 ('patrol','North Clinic   /   Xe cứu trợ','So với đầu đợt chỉnh, xe quay khỏi hàng, cửa bỏ mở. Mặt tiền phòng khám mang thông báo hết giường.'),
 ('broad','Đại lộ Meridian   /   Hai phía đường','Xe dừng chéo, chốt chuyển hướng và kính vỡ. Từ đây vẫn thấy hành lang giữa các cụm xe.'),
 ('jamTop','Meridian   /   Bố trí xe','Tổ chức lại đội hình xe dồn về chốt. Khung xanh là ký hiệu của Studio.'),
 ('close','Làn lên chợ   /   Cận cảnh','Các tấm kính có mức hư hại khác nhau. Ca pô bật lên, giấy tờ rơi cạnh xe.'),
 ('railWide','Ga Đông   /   Lối đi bộ','Cụm xe dồn về rào chắn phía trước ga. Vali bỏ lại bên bảng chuyến cuối.'),
 ('marketTurn','Ngã tư chợ   /   Đường ngang','Xe quay đầu giữa làn, chiếc phía sau dừng lệch về sát lề.'),
 ('evac','Đại lộ   /   Đường tới Meridian','Rà tín hiệu cứu hộ từ lối lên đại lộ sau khi đổi hướng xe.'),
 ('rx','Westridge   /   Nhà thuốc','Đóng ván ô kính hỏng, thông báo hết thuốc và thùng đồ bỏ lại bên cửa.'),
 ('rxSide','Westridge   /   Nhìn dọc vỉa hè','Rà chỗ tiếp đất của thùng và những vật rơi trước cửa kính.'),
 ('press','Foundry   /   Cửa tiệm in','Bảng tìm người được ghim ngay mặt tiền. Báo chưa phát còn để ngoài cửa.'),
 ('court','Park East   /   Lối vào','Bàn đăng ký có sổ và bộ đàm, rào phân luồng lệch khỏi cửa.'),
 ('lantern','Lantern   /   Khách sạn','Xe đẩy hành lý, giấy báo ở cửa và ô kính hỏng ở bên trái.'),
 ('hotelWide','Lantern   /   Từ bên kia phố','Băng cầu cứu treo phía trên lối vào. Vali vẫn còn trên xe đẩy.'),
 ('glass','Lantern   /   Xe đẩy hành lý','Đối chiếu hành lý bỏ lại bên ô kính còn nguyên và bậc trước khách sạn.'),
 ('drip','Lantern   /   Ống thoát','Đoạn ống dưới bị gãy. Vệt bẩn chạy dưới chỗ gãy xuống sát chân công trình.'),
 ('louver','Lantern   /   Lưới thông gió phía sau','Các lá chắn bị bẻ lệch. Tấm lưới rơi tựa vào chân tường.'),
 ('lanternRear','Lantern   /   Mặt sau','Kiểm tra cửa thông gió, ô kính, đường ống và vệt bẩn phía sân sau.'),
 ('lanternWest','Lantern   /   Hông tây','Góc đối chứng ở hông tây. Giữ nguyên cụm cửa này giữa các điểm hỏng ở chân tường và góc nhà.'),
 ('lanternEast','Lantern   /   Hông đông','Đối chiếu các ô kính hỏng cục bộ và những ô còn nguyên.'),
 ('hotelSide','Lantern   /   Mái đón và ô cửa','Thanh viền bung khỏi mái phía trên cửa vỡ. Vali bỏ lại sát cửa đối diện.'),
 ('upper','Lantern   /   Tầng cao','Kiểm tra phần kính còn lại giữa khung dọc và đố ngang.'),
 ('postBack','East Line   /   Chân tường','Vết xước ở dải dưới cửa sổ phía sau, phần kính phía trên vẫn còn nguyên.'),
 ('eastPost','East Line   /   Bưu cục','Cửa cuốn cong ở phần dưới, bưu kiện chưa nhận nằm cạnh cửa.'),
 ('queueClose','East Line   /   Mặt bên cửa cuốn','Xem độ nhô của các nan kim loại và bưu kiện trên vỉa hè.'),
 ('bank','Union   /   Ngân hàng','Dán băng cảnh báo và thông báo ngừng hoạt động, chặn phần kính vỡ bằng thanh gỗ.'),
 ('bankTop','Union   /   Phía trên mái đón','Các ô hỏng phân bố theo từng tầng. Giữ nguyên những dãy kế bên.'),
 ('bankBack','Union   /   Phía sân sau','Giữ lại nhiều ô kính nguyên, tập trung hư hại ở một vài khoang.'),
 ('westFront','Tiệm giặt   /   Dãy phía tây','Mặt kính được chắn tạm và dây cáp võng dưới mái.'),
 ('clinicDetail','North Clinic   /   Cận cảnh','Rà hư hại ở cửa, các tấm kính và chi tiết dưới mái đón.'),
 ('workshop','West Garage   /   Lối vào','Cửa cuốn kẹt giữa chừng. Ray dẫn và bậc bê tông nối xuống sân trước.'),
 ('grocer','Pioneer Print   /   Mặt tiền','Kiểm tra bề mặt cửa kính và cách mặt tiền tiếp giáp lối đi.'),
 ('relay','Điểm phân loại   /   Cơ sở phụ','Dấu niêm phong và hướng dẫn đổi điểm tiếp nhận.'),
 ('m01Wait','Meridian   /   Trạm chờ','Hành lý bỏ lại và ô kính vỡ dưới biển tạm dừng dịch vụ.'),
 ('m12Wait','Civic Park   /   Trạm chờ','Xe lăn và vật tư y tế cạnh hàng ghế, giữ lối dọc vỉa hè.'),
 ('cAid','Công viên   /   Trạm cứu trợ','Mái bạt, giường xếp và bàn tìm người ở một bên lối tới tháp C.'),
 ('parkClose','Công viên   /   Bảng tìm người','Sổ ghi tên, giường và vật tư bên trong lều cứu trợ.'),
 ('parkLine','Công viên   /   Từ đường đi bộ','Đối chiếu khoảng trống trước trạm và lối đi qua bãi cỏ.'),
 ('backdock','Chợ   /   Hẻm giao hàng','Xe đẩy vào sát tường và thùng hàng bị bung cạnh cửa giao nhận.'),
 ('dockclose','Chợ   /   Nền hẻm','Đối chiếu các món rơi và phần đường còn lại ở chân tường.'),
 ('servicecourt','Sân phía tây   /   Tiếp tế','Mái che sập một góc và vật tư bỏ dở ở sân sau.'),
 ('reliefclose','Sân phía tây   /   Khu chăm sóc','Giường xếp, đồ sơ cứu và giấy tờ còn trên nền.')]
def run():
 q=read('side_qa_reopen')
 assert read('side_build')['success'] and not q['failed']
 logs={k:read('side_log_'+k) for k in ('editor','client','server','resource','build')}
 assert read('side_rebuild_build')['success']
 previous=read('side_before_rebuild')
 errors=read('side_after_rebuild')
 edge=max([v['id'] for v in previous]+[-1])
 recorded=[dict(id=z['id'],resource=z['content'].replace(chr(92),'/').split('/')[-1]) for z in logs['resource']]
 late=[v['id'] for v in errors if v['type']=='error' and v['id']>edge]
 assert not late and all(not read('side_rebuild_log_'+k) for k in ('editor','client','server','build'))
 assert len(recorded)==10
 logs=dict(first_cache_errors=recorded,new_resource_errors=late,second_release_build=True)
 Q.mkdir(exist_ok=True,parents=True)
 poses={k:{n:(p,r) for n,p,r in read(k+'_poses')} for k in ('side_pre','side_final','side_hero','outbreak_pre')}
 pages=[];ev={}
 for j,(n,title,note) in enumerate(BOOK):
  l,r=('outbreak_pre','side_hero') if n in poses['side_hero'] else ('side_pre','side_final')
  assert poses[l][n]==poses[r][n]
  assert face(23,False).getlength(note)<1500
  def view(k):
   with Image.open(D/k/(n+'.png')) as source:
    assert source.size==(1120,760)
    return np.asarray(source.convert('RGB'),float)
  delta=float(np.mean(abs(view(r)-view(l))))
  ev[n]=dict(pose=poses[l][n],change=round(delta,3),before=l,after=r)
  if delta<.7:print('small changes',n,delta)
  board(title,note,l+'/'+n,r+'/'+n,j+1).save(Q/(n+'.jpg'),quality=95,subsampling=0)
  pages.append(f'| [{title}]({n}.jpg) | {note} |')
 cut=('jamTop','patrol','broad','close','rx','press','hotelWide','hotelSide','drip','eastPost','workshop','m12Wait','cAid','backdock','servicecourt','railWide')
 with av.open(str(Q/'doi-chieu.mp4'),'w') as mux:
  st=mux.add_stream('libx264',rate=10)
  st.width,st.height,st.pix_fmt=1600,720,'yuv420p'
  st.options={'threads':'3','preset':'veryfast','crf':'17'}
  for n in cut:
   with Image.open(Q/(n+'.jpg')) as img:pixels=np.asarray(img.convert('RGB'))
   for _ in range(30):
    for pkt in st.encode(av.VideoFrame.from_ndarray(pixels,format='rgb24')):mux.mux(pkt)
  for pkt in st.encode():mux.mux(pkt)
 with av.open(str(Q/'doi-chieu.mp4')) as video:assert sum(1 for _ in video.decode(video=0))==len(cut)*30
 q.update(views=ev,release=True,logs=logs,playtested=False,cost=None,fps=None,traffic=read('outbreak_qa_reopen')['vehicles'])
 (Q/'kiem-tra.json').write_text(json.dumps(q,indent=2,ensure_ascii=False),encoding='utf8')
 intro=['# RedSignal · Quận sau sơ tán','',
  '[So sánh 48 giây](doi-chieu.mp4) · [Sơ đồ 48 xe](../Outbreak54/bo-tri-xe.png) · [Kiểm tra và góc máy](kiem-tra.json) · [Đợt xe và chốt](../Outbreak54/README.md)','',
  'Bảy cặp ảnh đầu đối chiếu với trước khi thay xe. Những ảnh kế tiếp so với thời điểm đã đặt xe và chưa sửa hai bên phố. Vị trí và hướng camera khớp theo từng cặp. Trục, khung xanh và biểu tượng là dấu hiển thị của editor. Video ghép từ ảnh camera Studio.',
  '','## Những gì đã kiểm tra','',
  '- Giữ cùng mặt bằng quận, góc sương và ánh sáng. Ba mức hư hại cho 48 xe trong 14 nhóm. Đã có dấu sơ tán ở ga, chợ, trạm cứu hộ, trạm chờ, công viên, hẻm và sân giao hàng.',
  '- 8 nhà bổ sung được xét từng mặt theo kích thước khoang kính, 5 mặt tiền cũ có chi tiết riêng. Một số mặt và ô cửa được giữ nguyên. Các tòa phụ không được mở thêm nhiệm vụ.',
  '- Đợt hai thêm 23 nhóm hiển thị và 33 hộp va chạm. Hai đợt nâng tổng số đối tượng từ 2.103 lên 2.150, đã tắt bốn xe xếp hàng cũ. Hai bộ vật liệu mới dùng chung theo đợt.',
  '- Mở lại scene sau build Release. Các nhóm mới khớp kích thước dự kiến, các đối tượng đợt xe giữ nguyên. Lần đầu ghi 10 lỗi đọc bộ nhớ đệm FFMC. Sau dòng nhập FBX thành công, build Release lần hai không ghi thêm lỗi. Các dòng cũ vẫn được giữ trong log. Chưa có số Cost, FPS hoặc lượt chơi bằng nhân vật.',
  '- Rà 8.851 điểm trên hai tuyến và 48 kiểm tra công trình. Các mẫu đã đo đều có mặt đỡ và không vướng hộp va chạm. 64 mesh chưa có hồ sơ va chạm đầy đủ trong phép kiểm tra. Dấu kiểm tra đỉnh thấp ở gara và lều công viên gồm cả ray gắn tường, mặt trên bậc, khung giường và vải treo cao hơn nền.',
  '','## Ảnh chụp cùng góc','','| Vị trí | Ghi chú |','|---|---|']
 (Q/'README.md').write_text('\n'.join(intro+pages)+'\n',encoding='utf8')
 print('reviewed',len(ev),'pairs')
if __name__=='__main__':run()

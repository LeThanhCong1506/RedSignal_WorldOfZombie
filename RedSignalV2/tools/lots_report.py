"""Matched image review from Craftland Studio and the surveyed plot map."""
import av,json
from PIL import Image
import numpy as np
from studio_v2 import D,ROOT,read
from media import board
from lots_map import draw
from lots_build import KEY
Q=ROOT/'QA/RedSignal_M1/Quarter53'
BOOK=[
 ('dispatch','Gara A   /   Bàn điều phối','Bốn tờ phiếu đã nằm trên bàn, có kẹp và vạch ghi chú. Đệm mới đỡ bộ đàm.'),
 ('workbay','Gara A   /   Khu bảo dưỡng','Bổ sung thanh đỡ và kẹp giữ cho tám dụng cụ treo trên bảng.'),
 ('marketentry','Chợ B   /   Quầy thu ngân','Giữ nguyên khay hàng và máy tính tiền đã căn ở lần trước.'),
 ('marketback','Chợ B   /   Cửa sau','Giữ thùng hàng trong ô nhận hàng, chừa lối qua cửa sau.'),
 ('hallDesk','Meridian   /   Quầy trực','Đưa thùng tiếp tế về phía trong quầy và đặt chân thùng đúng cao độ sàn.'),
 ('desk','Meridian   /   Phòng bảo vệ','Lùi bàn khỏi nẹp tường, căn màn hình và bàn phím để thấy cả ba camera.'),
 ('office','Meridian   /   Lối vào phòng','Kiểm tra vị trí ghế, bàn và hành lang đi về phía cầu dao.'),
 ('turn','Meridian   /   Chiếu nghỉ','Giữ lối quay trên thang và tầm nhìn qua cửa sổ.'),
 ('skyDoor','Meridian   /   Cửa lên mái','Biển chỉ hướng B-07 nằm trên tường đối diện cửa ra mái.'),
 ('atriumDesk','Tháp C   /   Sảnh','Bổ sung đế đỡ biển và tấm lót trên quầy tiếp khách.'),
 ('ticket','Ga Đông   /   Quầy vé','Bổ sung giá treo biển đóng cửa và chân đỡ thiết bị đọc thẻ.'),
 ('waiting','Ga Đông   /   Phòng chờ','Căn đế các hàng ghế, giữ nguyên kiện hành lý bỏ lại.'),
 ('westLot','01   /   Westridge','Xây ở nửa lô phía đông. Các ô đỗ xe còn nguyên bên trái.'),
 ('eastLot','02   /   RailSide','Đặt tòa bên phải cầu cạn. Giữ khoảng trống phía đường ray.'),
 ('southLot','03   /   Lantern','Giữ lối đi bên khu nhận hàng của chợ.'),
 ('westPost','04 và 05   /   Phố phía tây','Foundry và Union bổ sung mặt tiền ở hai bên đại lộ.'),
 ('northLot','06 và 07   /   Sau công viên','Hai dãy nhà lùi về hai phía, giữ khoảng mở sau tháp C.'),
 ('railLot','08   /   Khu đường sắt','Giữ các vạch đỗ xe ở phía nam tòa Signal.'),
 ('streetW','Westridge   /   Phố phía tây','Mặt tiền hiệu thuốc, mái che, cửa cuốn và dải gờ chia tầng.'),
 ('eastStreet','RailSide   /   Phố phía đông','Khối đế hai tầng, cửa kính và các hàng cửa sổ trên thân nhà.'),
 ('streetS','Lantern   /   Sau chợ','Khách sạn nằm bên cạnh điểm nhận hàng, phía ngoài tuyến xuyên chợ.'),
 ('postStreet','Union   /   Đại lộ','Mặt tiền ngân hàng và khoảng lùi khỏi lề đường.'),
 ('streetN','Park West','Tòa mới nhìn từ lối băng qua đường phía bắc công viên.'),
 ('parkSide','Park East','Đã dịch tòa 1 m về tây để chừa lối quanh cột đèn.'),
 ('railStreet','Signal   /   Bên đường ray','Kiểm tra tầng trệt và lối đi về phía bắc.'),
 ('annex','West Annex','Cửa, đèn và biển số nhà mới. Mái đón lùi khỏi cột đèn.'),
 ('offices','Civic Archive','Bổ sung khung cửa, biển số và chi tiết hai bên cửa chính.'),
 ('terrace','Dãy nhà phía nam','Khung mái đón, gờ cửa và kính tầng trệt có chiều sâu.'),
 ('shops','Dãy cửa hàng phía tây','Biển quán cà phê, khung kính, tay nắm và ô cửa hai bên.'),
 ('courWide','Khu nhà thấp tầng','Phủ phần nền lưới bằng sân chung, mép lát và lối đi.'),
 ('canal','Khu dân cư ven kênh','Đối chiếu nền sân trước nhà, bậc cửa và lề đường.'),
 ('towers','Khu phố nhìn từ trên cao','Đối chiếu chiều cao các khối và thiết bị kỹ thuật trên mái.'),
 ('high','Tuyến gara tới trung tâm','Kiểm tra khoảng hở giữa các khối cao tầng và đèn cứu hộ.'),
 ('districtHigh','Toàn cảnh phía tây','Kiểm tra mái, đường phố và quan hệ giữa nhà mới và cũ.'),
 ('padPlan','Sân đáp B-07   /   Mặt bằng','Giữ chữ H và vòng trắng. Bổ sung viền vàng, đèn biên và các tấm mặt sân.'),
 ('padGate','B-07   /   Cửa buồng thang','Vạch rẽ, mũi tên, biển chỉ dẫn và tủ cứu hỏa bên ngoài cửa thang.'),
 ('padWalk','B-07   /   Lối ra sân','Đi theo vạch dẫn về phía sân đáp, qua dải chuyển tiếp ở mép sân.'),
 ('padApproach','B-07   /   Khu kỹ thuật','Bổ sung biển nhận diện, cửa gió, đường ống và chi tiết dọc mép sân.'),
 ('padOblique','B-07   /   Toàn sân','Đối chiếu khu đáp, thiết bị ngoại vi, cột đèn và lối đi.'),
 ('padSight','B-07   /   Nhìn về tháp C','Hai tòa phía bắc nằm ngoài trục chính từ mái tới tháp.')]
def run():
 q=read('lots_qa_reopen');cat=read(KEY+'_catalog')
 assert not q['failed'] and read('lots_build')['success']
 logs={k:read('lots_log_'+k) for k in ('editor','client','server','resource','build')}
 assert not any(logs.values()),str(logs)[:390]
 Q.mkdir(parents=True,exist_ok=True)
 pre={k:(p,r) for k,p,r in read('lots_pre_poses')}
 post={k:(p,r) for k,p,r in read('lots_final_poses')}
 assert set(post)=={row[0] for row in BOOK}
 draw(read('lots_reopen')).save(Q/'ban-do.png')
 pages=[]
 for j,(name,title,caption) in enumerate(BOOK):
  assert pre[name]==post[name]
  left='lots_pre/'+name;right='lots_final/'+name
  with Image.open(D/(left+'.png')) as a,Image.open(D/(right+'.png')) as b:
   assert a.size==b.size==(1120,760)
   if name in ('annex','shops','streetW','padPlan','padGate','canal'):
    def rgb(im):return np.asarray(im.convert('RGB'),float)
    with Image.open(D/'lots_fixed'/(name+'.png')) as c:
     mismatch=np.mean(abs(rgb(b)-rgb(c)))
     assert mismatch<6,(name,mismatch)
  board(title,caption,left,right,j+1).save(Q/(name+'.jpg'),quality=94,subsampling=0)
  pages.append(f'| [{title}]({name}.jpg) | {caption} |')
 cut=('dispatch','desk','ticket','westLot','streetW','streetS','shops','annex','high','padGate','padPlan','padSight')
 with av.open(str(Q/'doi-chieu.mp4'),'w') as mux:
  st=mux.add_stream('libx264',rate=10)
  st.width,st.height,st.pix_fmt=1600,720,'yuv420p'
  st.options={'threads':'3','preset':'veryfast','crf':'17'}
  for name in cut:
   with Image.open(Q/(name+'.jpg')) as img:pixels=np.asarray(img.convert('RGB'))
   for _ in range(30):
    for pkt in st.encode(av.VideoFrame.from_ndarray(pixels,format='rgb24')):mux.mux(pkt)
  for pkt in st.encode():mux.mux(pkt)
 with av.open(str(Q/'doi-chieu.mp4')) as video:
  assert sum(1 for _ in video.decode(video=0))==len(cut)*30
 text=['# RedSignal · Quận trung tâm và sân đáp B-07','',
  '[Sơ đồ 8 lô](ban-do.png) · [So sánh 36 giây](doi-chieu.mp4) · [Dữ liệu QA](kiem-tra.json)','',
  'Đối chiếu gara A, chợ B, sảnh và phòng bảo vệ Meridian, thang lên mái, tháp C và ga Đông. Chữ cái của nhóm trong Studio có chỗ khác với tên trên sơ đồ nhiệm vụ nên báo cáo ghi tên địa điểm.',
  '','## Các lô đã xây','',
  'Chọn lô có đủ nền và khoảng lùi, giữ bãi đỗ, đường ray, sân nhận hàng, sân thể thao và công viên. Tám tòa mới là ngoại cảnh có va chạm. Cửa và biển hiệu trên các tòa phụ dùng để trang trí. Chưa tạo nhiệm vụ hoặc nội thất trong các tòa mới.',
  '','| Số | Tòa nhà | X, Z (m) | Số tầng | Cao tới đỉnh mái kỹ thuật (m) |','|---|---|---|---|---|']
 for j,e in enumerate(cat['sites'],1):
  text.append(f"| {j} | {e['name']} | {e['center'][0]}, {e['center'][1]} | {e['storeys']} | {e['height']} |")
 text+=['','## Mặt phố và hiệu năng','',
  'Đã thêm chi tiết cho 95 khối nhà và mái hiện hữu. Trong đó 60 mặt tiền có thêm khung cửa hoặc mái che và 24 khối đế văn phòng được chỉnh riêng. Thêm lối lát và chi tiết sân tại 15 căn nhà nhỏ. Số khối này không cộng dồn với số mặt tiền.',
  '','Bản cập nhật thêm 36 nhóm dùng chung một vật liệu và một ảnh texture 2048 × 2048. Tổng 62.441 tam giác mới. Số đối tượng tăng từ 2.067 lên 2.103. Không suy ra Cost hoặc FPS từ số đối tượng.',
  '','## Kiểm tra','',
  '1. Đọc nền tại 7.688 điểm, kiểm tra 8 mặt bằng trước khi dựng. Đã dịch Park East 1 m để tránh cột đèn.',
  '2. Kiểm tra 2.720 điểm quanh nhà mới, 8.851 điểm hai tuyến đi bộ và 48 phép kiểm kiến trúc. Không thấy hụt sàn hay va chạm chắn lối trong dữ liệu đã xét.',
  '3. Kiểm tra lối từ cầu thang tới tâm chữ H và chiều ngược lại trên ba làn, 1.272 điểm. Bậc cao nhất đo được 5,1 cm.',
  '4. Rà ảnh trong editor, nạp lại texture khi vật liệu hiển thị trắng. Đối chiếu 6 góc đã sửa sau khi mở lại scene.',
  '5. Build release thành công. Không có lỗi trong 5 nhóm log Studio lúc đọc. Đã đối chiếu vị trí, kích thước và vật liệu các nhóm sau khi mở lại scene.',
  '','Kiểm tra hình học dựa trên các hộp va chạm, mặt đường đã đo và vùng ước lượng của một số mẫu. Các đường xanh và biểu tượng âm thanh thuộc editor. Video ghép từ ảnh chụp Studio. Chưa chạy Play bằng nhân vật, chưa đo Cost hoặc FPS mới.',
  '','## 40 cặp ảnh cùng góc','', '| Góc máy | Đối chiếu |','|---|---|',*pages]
 (Q/'README.md').write_text('\n'.join(text)+'\n',encoding='utf8')
 (Q/'kiem-tra.json').write_text(json.dumps(dict(results=q,cameras=post,catalog=cat,release=True,errors=logs),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print('pairs',len(pages),'video OK',len(cut)*3)
if __name__=='__main__':run()

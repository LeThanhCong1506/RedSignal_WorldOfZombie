"""Verified photo pairs and camera itinerary for the end of RedSignal M1."""
import json,re
from pathlib import Path
import numpy as np
from unittest.mock import patch
from PIL import Image
from studio_v2 import D,ROOT,read
from publish import unchanged
import all57_gallery as g
import all57_report as movie
from extraction59_mount import verify

Q=ROOT/'QA'/'RedSignal_M1'/'Extraction59'
SOURCES=[('extraction59_pre_escape','extraction59_post_escape'),
         ('extraction59_pre','extraction59_review'),
         ('extraction59_pre_lift','extraction59_review_lift'),
         ('extraction59_pre_pad','extraction59_post_pad')]
FILM=('exitArrival exitRefusal exitMed exitDoor exitFall exitStreet parkPlan parkCross parkPath '
      'parkCanopy liftLobby liftGroundSill liftGroundIn liftGroundPanel liftRoofOut liftRingEast '
      'padNorth padOrbit padHigh padTruss').split()
BOARDS=FILM+' exitPlan exitFace parkHigh parkNight liftGroundUp liftRoofSill liftRoofIn liftRoofPanel liftRoofDigits padBack'.split()
RAW=g.pairs_from

def caption():
    g.describe('C · Meridian',"""
exitPlan|Sân đáp thứ nhất từ trên cao|Cáng và đồ cứu thương nằm ngoài vòng đáp. Các đường xanh là ký hiệu của Studio.
exitArrival|Meridian · Lối lên mái|Biển đỏ báo đóng sân, chuyển hướng sang D. Mã B-07 cũ vẫn nằm trên tòa Meridian.
exitRefusal|Meridian · Điểm rút lui|Biển báo đỏ, dụng cụ y tế và hướng ra công viên ở phía bên kia sân.
exitCorner|Cửa thoát hiểm cạnh sân|Biển xanh chỉ đường đi qua khung cửa tới buồng thang ngoài trời.
exitMed|Trạm phân loại trên mái|Cáng có tay vịn, bánh xe và đai giữ. Các túi sơ cứu bỏ lại dưới chân biển.
exitDoor|Cửa dẫn ra cầu thang|Quan sát ngưỡng, biển chỉ dẫn và khoảng đi qua khung cửa.
exitBridge|Cầu nối trên mái|Từ ngưỡng cửa tới chiếu nghỉ đầu tiên. Chú ý mép sàn và lan can.
exitFall|Vế thang đầu tiên|Theo tay vịn về phía chiếu nghỉ đổi hướng. Ưu tiên đi một hàng ở đoạn hẹp.
exitSwitch|Chiếu nghỉ đổi hướng|Kiểm tra tay vịn nghiêng, đèn và biển tầng ở đầu vế tiếp theo.
exitLower|Đoạn cuối thang thép|Nhìn dọc theo bậc thấp nhất về lối ra phía đường.
exitBack|Cầu thang ngoài trời từ phía tây|Bốn vế thang, điểm đổi hướng và lối ra ở sân sau.
exitStreet|Cửa ra phố|Tấm thoát nước nối chân thang và vỉa hè. Lối rút đi về phía công viên.
exitFace|Meridian · Mặt sau tòa nhà|Đối chiếu chiếu nghỉ, khung thép và mái đón ở lối ra.
""")
    g.describe('Công viên',"""
parkPlan|Từ Meridian tới tháp D|Lối qua đường và đường lát mới nối từ thang thoát hiểm tới sảnh tháp.
parkCross|Lối đi bộ trên đường M12|Vạch ngang, mép dốc và biển báo nằm giữa trạm chờ và cụm xe bị bỏ lại.
parkPath|Lối rẽ qua công viên|Từ cuối lối đi bộ nhìn về phía trạm y tế và lối chính của tháp D.
parkTurn|Dọc dải cây|Đường lát giữa hàng cây, rào dẫn dòng và khu sơ cứu.
parkAid|Cạnh lều y tế|Xe đẩy và đồ tiếp tế bỏ lại gần cửa lều. Lối giữa vẫn thông.
parkCanopy|Lối vào North Park|Biển Tower D trên mái đón dẫn về sảnh và thang máy.
parkHigh|Công viên từ trên mái|Dải lối đi băng ngang sân cỏ tới trục chính vào tháp.
parkGate|Vỉa hè sau Meridian|Theo dấu sơn tới lối qua đường ở bên trái.
parkBack|Nhìn lại thang thoát hiểm|Từ phía công viên nhìn trở về mặt sau Meridian và lối qua đường.
parkLobby|Ngưỡng sảnh tháp D|Nhìn qua cửa vào sảnh và khung thang máy.
parkReverse|Quay lại từ sảnh|Trục đường lát từ cửa ra lều y tế và đại lộ.
parkSpire|Từ mái đầu nhìn lên tháp D|Kiểm tra đường nét sân đón mới, đèn hiệu và tháp phía sau công viên.
parkRoute|Hai điểm đón trên đường chân trời|Từ trên cao nhìn về phía công viên và tháp D.
parkNight|Từ đường nhìn vào vườn|So dải cây, lối đi ngang và các biển chỉ hướng.
""")
    g.describe('D · Sảnh và vành tháp',"""
liftApproach|D · Dưới mái đón|Biển lối vào dẫn đến sảnh đón và cửa thang máy ở cuối trục.
liftLobby|D · Sảnh chính|Từ lối vào nhìn thẳng tới cabin. Hai cửa giả cũ đã được thay bằng một cửa mở có nội thất.
liftDesk|D · Bàn tiếp tân|Nhìn sát bàn trực và vách thang mới, kiểm tra khoảng đi bên quầy.
liftLobbyOut|D · Từ cửa thang quay về sảnh|Kiểm tra tuyến ngược qua quầy trực tới công viên.
liftRingEast|D · Vành tháp phía đông|Cabin trên mái mở ra vành ngoài. Lối đi vòng qua khoảng trống trung tâm.
liftTowerBack|D · Mặt sau công trình|Kiểm tra phần vỏ và kết cấu phía sau buồng thang máy.
""")
    for name,title in [('Ground','Tầng trệt'),('Roof','Tầng 09')]:
        for i,label in [('Sill','Ngưỡng cửa và rãnh trượt'),('In','Từ cửa bước vào cabin'),
                        ('Back','Vách trong và tay vịn'),('West','Vách bên trái'),('East','Vách bên phải'),
                        ('Out','Từ trong nhìn ra cửa'),('Panel','Bảng điều khiển và liên lạc'),
                        ('Up','Trần sáng và khe thông gió'),('Digits','Hiển thị tầng')]:
            g.CAPTIONS['lift'+name+i]='D · '+title,title+' · '+label,(
                'Góc trước nằm trong vách hoặc phía sau cửa giả. Ảnh sau chụp tại cùng tọa độ bên trong cabin.'
                if name=='Ground' else 'Ảnh trước chụp trên vành trống. Cabin mới cùng kích thước và hướng với cabin dưới sảnh.')
    g.describe('D · Sân đáp thứ hai',"""
padNorth|D2 · Tiến vào sân|Dốc nối vành tháp với sân mới. Hai bên lối vào có biển hướng dẫn.
padHigh|D2 · Sân đáp nhìn thẳng từ trên|Sân rộng 16 × 16 m với vòng đáp, chữ H, viền và mã sân D2.
padOrbit|D2 · Sân đáp và vành tháp|Nhìn chéo để đối chiếu kích thước sân, đường ra từ cabin và khoảng trống ở giữa.
padBack|D2 · Nhìn về phía cabin|Qua chữ H và lối vào tới bên kia vành tháp.
padTruss|D2 · Khung đỡ bên dưới|Các dầm và giằng nghiêng nối phần sàn vươn ra với thân tháp.
padJoin|D2 · Ngưỡng dốc|Chi tiết tiếp giáp từ cao độ 33,50 m lên 33,64 m qua dốc dài 1 m.
padCorner|D2 · Mép ngoài|Đối chiếu góc sân, đèn và khoảng trống trên mặt sàn.
""")

def pairs(root,sources):
    rows=RAW(root,sources)
    assert len(rows)==58
    matches=g.capture_set(root,'extraction59_review_roofs')
    assert len(matches)==6
    for q in rows:
        if q['id'] in matches:
            assert matches[q['id']]==q['pose']
            q['right']=root/'extraction59_review_roofs'/(q['id']+'.png')
        for side in ['left','right']:
            with Image.open(q[side]) as im:
                p=np.array(im.convert('RGB'),dtype=np.int16)
                assert p.shape==(656,1008,3)
            if side=='right':
                assert p.std()>5 and (np.max(abs(p-[105,116,141]),axis=2)<3).mean()<.38,q['id']
    return rows

def build():
    caption()
    html=g.HTML.replace('Đối chiếu toàn quận','Từ Meridian đến sân đáp D2')
    html=html.replace('Chọn một góc máy rồi kéo vạch chia. Ảnh thu nhỏ hiển thị lần chụp sau.',
                      'C · Mái Meridian → thang thoát hiểm → công viên → D · sảnh và cabin → sân D2')
    html=html.replace('Ảnh chụp từ trình biên tập. Hai lượt dùng cùng vị trí và hướng nhìn. Ánh sáng và sương có thể khác nhau.',
                      'Chọn ảnh và kéo vạch chia để xem cùng góc trước và sau. Hai cabin chưa có chức năng chuyển tầng.')
    with patch.object(g,'pairs_from',pairs),patch.object(g,'HTML',html):
        rows,chosen=g.build(boards=BOARDS,output=Q,sources=SOURCES)
    assert chosen==BOARDS
    movie.Q=Q
    movie.film(FILM)
    old=read('extraction59_release')
    now={e['id']:e for e in read('extraction59_final')}
    assert verify(now)==len(old) and all(unchanged(now[e['id']],e) for e in old)
    r=read('extraction59_checks')
    assert read('extraction59_final_build')['success']
    r['logs']={k:len(v) for k,v in read('extraction59_log_final').items()}
    assert not any(r['logs'].values())
    r['photos']=dict(pairs=len(rows),repeat=44,video_seconds=3*len(FILM))
    r['mode']='Craftland Studio camera and static geometry. No Play session.'
    r['replaced_checks']={'old':r.pop('prior_checks'),'new':['Lift59Lobby, 22 boxes','D2 deck Y=33.64']}
    r['edge']['ok']=r['edge']['finish']==33.64 and not r['edge']['hits']
    (Q/'kiem-tra.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    from extraction59_notes import text
    (Q/'README.md').write_text(text(r),encoding='utf8')

if __name__=='__main__':build()

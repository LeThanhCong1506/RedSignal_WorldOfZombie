"""Editor pictures and verification of landing, walkway and pulse markers."""
import json
import numpy as np
from studio_v2 import D,read
from lights64_model import positions,KEY,POD,C
from lights64_fx import validate
from lights64_studio import BASE
import park62_check as route
from park62_pad import check
import all57_gallery as g
from PIL import Image

Q=D.parent/'QA'/'RedSignal_M1'/'Signals64'

def clearance():
    base=read(BASE)
    after=read('lights64_final')
    count=validate({e['id']:e for e in after})
    floor=check(after)
    assert floor==check(base)
    walk=route.test(after)
    assert not walk['failed'] and not walk['door_errors']
    greens,amber=positions()
    assert len(greens)==len({tuple(p) for p,a in greens})==21
    assert len(amber)==8
    assert min(np.linalg.norm((p-C)[::2]) for p,a in greens)>7.5
    assert min(abs(p[0]-C[0])-.085 for p in amber)>.94
    t=read('lights64_pulse_saved')
    assert t['Material'] and t['Loop'] and t['Radius']==0 and t['StartSpeed']==0 and t['LifetimeRandomness']==0
    rate=t['RateOverTime']*t['SimulationSpeed']
    assert rate==1 and 0<t['Lifetime']<.5
    assert read('lights64_final_build')['success'] and not any(read('lights64_logs').values())
    return dict(scene=[len(base),count],build=True,cost=None,playtest=False,
                green=len(greens),amber=len(amber),amber_crossbars=6,roof_lights=len(POD),
                configured_pulses_per_sec=rate,lifetime=t['Lifetime'],pad=floor,
                door_checks=walk['door_checks'],path_checks=walk['total'],
                path_errors=walk['failed'],door_errors=walk['door_errors'])

def album():
    g.describe('Sân đáp D2',"""
padOrbit62|Sân đáp tháp D|Hai đèn cảnh báo đỏ trên nóc cabin và đèn xanh dọc tám cạnh sân.
padHigh62|Nhìn thẳng xuống sân|Kiểm tra vòng đáp, chữ H và khoảng trống dẫn vào cabin.
padRoof62|Nhìn về tâm sân|Hai hàng đèn vàng bên lối đi dẫn đến mũi tên.
padLift62|Nhìn ngược về thang máy|Hai đèn đỏ trên nóc cabin và lối về cửa thang máy.
doors|Từ ngưỡng cabin|Đèn vàng hai bên và sáu vạch ngang ở cuối lối ra.
lamp|Cận cảnh đèn cảnh báo|Thân đèn, chân bắt vít, nắp và ống kính. Ảnh tĩnh không xác nhận nhịp chớp.
edge|Cạnh phía tây|Đèn xanh nằm trên các đế có sẵn, ngoài vùng đáp.
park|Từ đường qua công viên|Từ dưới thấp, vành sân che nóc cabin.
approach|Từ phía nam|Nhìn qua sương tới tháp D và sân đáp.
""")
    g.HTML=g.HTML.replace('Đối chiếu toàn quận','Đèn hiệu sân đáp D2').replace('Tìm khu vực, địa điểm hoặc mã đường…','Tìm góc máy…')
    boards='padOrbit62 doors lamp padLift62 park approach'.split()
    assert read('lights64_pre_poses')==read('lights64_post_poses')
    rows,out=g.build(boards,output=Q,root=D,sources=[('lights64_pre','lights64_post')])
    assert len(rows)==9 and out==boards
    for key,_,_ in read('lights64_pre_poses'):
        with Image.open(D/'lights64_post'/(key+'.png')) as im:
            assert im.size==(1024,640) and np.asarray(im)[:,:,:3].std()>3
    return len(rows)

if __name__=='__main__':
    result=clearance()
    result['pairs']=album()
    if (D/'lights64_samples.json').is_file():
        samples=read('lights64_samples')
        result['static_editor_samples']=samples
        result['observed_lens_change']=any(x['rgb']!=samples[0]['rgb'] for x in samples)
    print(result)
    (Q/'kiem-tra.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')

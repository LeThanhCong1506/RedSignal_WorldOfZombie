"""Visual parity evidence for the optimization pass, separate from the art update."""
import json
from unittest.mock import patch
from studio_v2 import D,read
from compact61_mount import verify,unchanged
import all57_gallery as g
import route60_report
from compact61_check import photos
Q=D.parent/'QA/RedSignal_M1/Compact61'
FEATURED='parkWide groundB padOrbit A_aid B_shelves C_triage D_landing Tower_desk liftRoofOut station carDelivery carPark'.split()
def generate():
    shots=photos(True)
    src=read('compact61_final')
    live={q['id']:q for q in read('compact61_readback')}
    assert len(src)==len(live) and all(unchanged(live[q['id']],q) for q in src)
    stats=verify(live,'clean')
    from navigation import active_list
    base,final=[list(active_list(s)) for s in (read('compact61_before'),src)]
    collider_counts=[sum(len(q.get('colliders',[])) for q in s) for s in (base,final)]
    assert collider_counts==[1752,1752]
    assert all(sum(bool(q.get('scripts')) for q in s)==6 for s in (base,final))
    r=read('compact61_final_audit')
    assert r['static']==stats and r['build'] and not any(r['errors'].values())
    r['comparisons']=shots
    r['all_active_collider_entries']=collider_counts
    r['cost']=None
    r['client_playtested']=False
    r['fps']=None
    r['mode']='MCP · Craftland Studio'
    r['images_with_low_visibility']=['district','A_dispatch']
    r['retired_tests']={'legacy':r.pop('prior_checks'),'current':['Lift59Lobby','Pad60 @ 33.64']}
    r['edge']['ok']=r['edge']['finish']==33.64 and not r['edge']['hits'] and not r['edge']['first']
    # Keep the artist pass and the optimization delta separate.
    for key in ('net','culled','removed'):r.pop(key,None)
    r['old_box_triangles']=stats['triangles']
    r['new_block_triangles']=sum(q['triangles'] for q in read('RS61Blocks'))
    route60_report.captions()
    def pairs(root,sources):
        rows=[]
        for k,q in shots.items():
            if k in r['images_with_low_visibility']:continue
            group,title,note=g.text_for(k,q['pose'])
            title={'eastRoof':'Đường trước nhà ga','parkWide':'Meridian và công viên từ trên cao',
                   'station':'Mặt tiền ga phía đông','D_landing':'Chiếu nghỉ Meridian',
                   'D_exit':'Từ buồng thang ra sân thứ nhất','Tower_desk':'Quầy tiếp tân tại tháp D'}.get(k,title)
            grp='Trên cao' if q['pose'][1][0]>80 else 'Tầm mắt' if q['pose'][0][1]<4 else 'Từ trên mái'
            note='Đối chiếu trước và sau khi gộp mô hình. Cả hai lượt đều đã có xe mới và sân D2 thu gọn.'
            rows.append(dict(id=k,group=grp,title=title,note=note,pose=q['pose'],
                             left=root/q['before']/(k+'.png'),right=root/q['after']/(k+'.png')))
        return rows
    html=g.HTML.replace('Đối chiếu toàn quận','Kiểm tra hình ảnh sau tối ưu').replace(
        'Chọn một góc máy rồi kéo vạch chia. Ảnh thu nhỏ hiển thị lần chụp sau.',
        'Trước và sau khi gộp khối tĩnh. Cả hai bên đã cập nhật mật độ xe và sân D2.')
    with patch.object(g,'pairs_from',pairs),patch.object(g,'HTML',html):
        rows,chosen=g.build(boards=FEATURED,output=Q)
    assert len(rows)==28 and FEATURED==chosen
    (Q/'kiem-tra.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (Q/'README.md').write_text(f"""# RedSignal · Kiểm tra tối ưu sau khi cập nhật tuyến

[Xem {len(rows)} cặp ảnh trong Studio](index.html) · [Số liệu](kiem-tra.json) · [So sánh riêng phần mỹ thuật](../Route60/index.html)

| Chỉ số | Trước | Sau |
|---|---:|---:|
| Đối tượng trong scene | {r['entities'][0]} | {r['entities'][1]} |
| Đối tượng hoạt động | {r['active'][0]} | {r['active'][1]} |
| Phần kiến trúc tĩnh được gộp | 283 | 39 |
| Khối va chạm thuộc các phần này | 83 | 83 |
| Mục va chạm trên toàn scene hoạt động | 1.752 | 1.752 |
| Tam giác của phần gộp | 3.396 | 3.396 |

Bảy vật liệu một màu được giữ lại. Đối chiếu tọa độ, hướng và kích thước toàn bộ các hộp va chạm trước khi dọn phần trùng. Bật ClassicBatch cho 154 phần đường và 144 phần mặt nhà. Các mô hình này giữ nguyên ID, lưới, vị trí và va chạm. Giữ riêng các cửa, bảng tầng, cầu dao, điểm xuất phát và mô hình có logic riêng.

So 30 vị trí camera. Ảnh cao 253 m bị sương che và một góc bàn trực bị biểu tượng Studio che nên không dùng làm bằng chứng chất lượng. Trong bộ ảnh có các góc ở hai sân đáp, trong nhà và trên đường. Các ảnh đối chứng dùng lại khung hình đã chụp ngay sau khi tăng mật độ xe ở những góc có tọa độ trùng khớp. Sau bước dọn, chụp lại chín góc và kiểm tra scene đã lưu.

Rà 85 tuyến, 234 đoạn, 140 đầu lối qua đường, 10 đội hình, 120 phép kiểm cửa thang máy và 28.256 điểm trên sân, dốc, vành tháp. Build Release thành công. Không thấy lỗi trong năm nhóm log khi kiểm tra. Chưa chạy Play 1 Client, chưa đo FPS hay Cost. Không thể xác nhận mốc 35.000 bằng số lượng đối tượng.
""",encoding='utf8')
if __name__=='__main__':generate()

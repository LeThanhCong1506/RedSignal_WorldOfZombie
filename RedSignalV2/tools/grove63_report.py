"""Build the portable, matched-view park album from three Studio passes."""
from collections import Counter
import json
from pathlib import Path
from PIL import Image
import all57_gallery as g
import all57_report as movie
from studio_v2 import D,read
from grove63_finish import confirm
from park62_finish import supported

Q=D.parent/'QA'/'RedSignal_M1'/'Grove63'
CUT='corridor crown gold grass bed flower palmLeaf deadwood hedge canopy rear court park62Sky'.split()

def labels():
    g.describe('Lối vào từ Meridian',"""
corridor|Lối qua công viên đến D|Đối chiếu hai bên lối đi, biển sơ tán và tầm nhìn về cửa tháp D.
south|Cạnh hồ tưởng niệm|Tán cây sau hồ và điểm chuyển từ hàng cây sang lối vào sảnh.
cross|Từ lối qua đường|Nhìn qua dải cây phía nam đến lều cứu hộ.
southWalk|Hàng ghế phía nam|Mép bồn dọc ghế nghỉ và khoảng trống trước lều.
hedge|Bồn cạnh ghế nghỉ|So dáng bụi thấp, cỏ mọc xen và khoảng đất giữa các cụm hoa.
canopy|Dưới tán cây phía nam|Nhìn từ lối đi lên qua các nhánh bên cột đèn.
palms|Từ hàng ghế nhìn ra bãi cỏ|So gốc cọ, cụm hoa quanh cây khô và đường chân trời giữa hai tòa.
southPlan|Dải vườn phía nam|Góc thẳng đứng để kiểm tra khoảng cách với các lối đi.
""")
    g.describe('Vườn tưởng niệm',"""
park62Entry|Khúc rẽ vào vườn|Nhìn theo dải cây bên phải lối đi từ Meridian.
park62Ribbon|Băng qua vườn|Đối chiếu hoa bên đường, hàng cây và tầm nhìn tới sảnh tháp.
park62Pool|Mép hồ và hàng ghế|Tán cây và bồn sau mặt nước.
cascade|Nhìn chéo qua hồ|So chiều cao và khoảng cách giữa tán cây, đường đi và biển chỉ dẫn.
Dusk|Lối đi cạnh đèn thấp|Giữ lối đi mở ở đoạn đổi hướng.
refuge|Hồ và điểm hẹn|Đối chiếu nền cây ở phía sau khu tưởng niệm.
crown|Hai tầng tán xanh và vàng|Nhìn lên cành phân nhánh và mép tán từ đường dẫn vào hồ.
gold|Dưới tán cây lá vàng|Quan sát mặt dưới tán, chỗ chia cành và những chùm lá rủ.
grass|Bồn hoa bên lối đi|Cánh hoa trắng, tím, lá cong và những cụm cỏ đan xen.
bank|Bờ hồ phía bắc|Đối chiếu mép bồn và mặt nước từ lối về.
westPlan|Vườn phía tây|Hai cây cọ trên thảm cỏ và mép bồn cạnh khu tưởng niệm.
""")
    g.describe('Bãi cỏ phía đông',"""
flower|Gốc cọ trên bãi cỏ|So chỗ rễ chạm đất và lớp cỏ thấp sát gốc.
bed|Bồn cây lá đỏ|Nhìn gần từ rìa bồn về phía đường xe chạy.
skyward|Tán xanh nhìn từ dưới|Đối chiếu nhánh chính và khoảng trời giữa hai tòa.
eastPlan|Dải cây phía đông|Mép bồn dọc đoạn đường chéo và hai tán cây sát lối phụ.
eastLawn|Bãi cỏ nhìn về tây|Quan sát khoảng trống giữa cây khô và ghế nghỉ.
palmRoot|Chân cây và viền đất|Kiểm tra độ cao chân cọ và lá rụng trong bồn tròn.
palmLeaf|Tàu cọ phía đông|Đối chiếu lá chét, độ võng tàu lá, đốt thân và bẹ khô.
deadwood|Cây khô ở rìa công viên|So cành khô, các nhánh nhỏ và những lá cuối mùa.
""")
    g.describe('Sân tháp D',"""
reverse|Từ cửa D nhìn về Meridian|Đối chiếu khung nhìn giữa các cây dọc lối về.
shelter|Cạnh điểm đoàn tụ|So các bồn quanh khu vực chờ và lối đi trước bảng tin.
court|Sân bên tháp D|Lớp cây thấp dưới thân cây và khoảng trống cạnh ghế.
rear|Phía sau điểm hẹn|Nhìn ngược lên tán sát góc tòa nhà.
""")
    g.describe('Toàn cảnh',"""
park62Plan|Nhìn thẳng xuống hồ|Kiểm tra độ phủ tán và lối đi chính xuyên qua công viên.
park62Sky|Dải vườn nhìn về D|Góc cao cho thấy mối liên hệ giữa khu tưởng niệm, nhà chờ và sảnh.
west|Nhìn từ phía tây|Quan sát khoảng trống giữa các tầng cây và vỉa hè.
town|Công viên trong toàn cảnh khu phố|Kiểm tra dáng cây khi nhìn từ xa qua lớp sương.
""")

def album():
    labels()
    p={a:[b,c] for a,b,c in read('grove63_pre_poses')}
    assert len(p)==35 and all(a in g.CAPTIONS for a in p)
    for tag in ('pre','post','last'):
        assert {a:[b,c] for a,b,c in read('grove63_'+tag+'_poses')}==p
        for key in p:
            with Image.open(D/('grove63_'+tag)/(key+'.png')) as im:
                assert im.size==(1120,700)
                im.verify()
    g.HTML=g.HTML.replace('Đối chiếu toàn quận','Công viên giữa Meridian và tháp D').replace(
        'Tìm khu vực, địa điểm hoặc mã đường…','Tìm theo cây, bồn hoa hoặc góc máy…').replace(
        '</header>','</header><div class="actions"><a href="doi-chieu.mp4">Video đối chiếu</a>'
        '<a href="kiem-tra.json">Kết quả kiểm tra</a></div>')
    pairs,cut=g.build(CUT,output=Q,root=D,sources=[('grove63_pre','grove63_last')])
    assert len(pairs)==35 and cut==CUT
    movie.Q=Q
    movie.film(cut)
    return len(pairs)

def results():
    scene=read('grove63_release')
    confirm(scene)
    q=read('grove63_qa_release')
    assert not q['contact_faces'] and all(q['prior']['compact61_matches'].values())
    assert not q['trace']['failed'] and not q['trace']['door_errors']
    for tag,logs in [('final','logs'),('release','release_logs')]:
        assert read('grove63_'+tag+'_build')['success']
        assert not any(read('grove63_'+logs).values())
    hits=read('grove63_hits')
    walk=read('grove63_walk')
    snag=read('grove63_old_tree')
    assert len(walk)==444 and all(supported(x) for x in walk)
    assert len(hits)==40 and all(x['hit'] and not x['isSea'] for x in hits)
    stats=read('grove63_edge')
    assert len(stats['trees'])==12 and len(stats['palms'])==9 and len(stats['beds'])==19
    assert stats['flowers']==172
    counts=stats['compact']
    sweep=read('grove63_sweep')
    assert not sweep['contacts'] and sweep['samples']==q['trace']['total']
    assert snag['hit'] and snag['hitName']=='RS63Boughs Snag63'
    from grove63_build import observed, BASE
    from all57_budget import _library
    meshes=_library()[0]
    counts_by_pass=[sum(meshes[t['mesh']][2] for t in observed(stage).values())
                    for stage in (read(BASE),scene)]
    result=dict(camera='Craftland Studio',angles=35,passes=['pre','post','last'],
                builds=2,client_played=False,cost=None,fps=None,entities=len(scene),
                plantings=dict(trees=12,palms=9,dry=1,raised_beds=19,blossoms=172,lawn_wells=4),
                walk_hits=dict(Counter(x['hitName'] for x in walk)),
                plant_hits=dict(Counter(x['hitName'] for x in hits)),snag_sample=snag,
                shared_materials=1,existing_colliders=59,sweep=sweep,
                garden_mesh_triangles=counts_by_pass,
                removed_faces=sum(x['before']-x['after'] for x in counts.values()),
                vertex_savings=sum(x['source_verts']-x['final_verts'] for x in counts.values()),
                note='Triangle totals only include matched meshes. Coverage changed. These are not Studio Cost readings.',
                checks=q)
    Q.mkdir(exist_ok=True,parents=True)
    (Q/'kiem-tra.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print({k:v for k,v in result.items() if k!='checks'},flush=True)
if __name__=='__main__':
    results()
    album()

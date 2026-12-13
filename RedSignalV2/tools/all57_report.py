"""Export a local QA gallery, route and renderer measurements and a video of editor comparisons."""
from pathlib import Path
import json,sys,hashlib
from PIL import Image,ImageDraw,ImageOps
import numpy as np
import av
from studio_v2 import read,write,D
from all57_gallery import build,Q,font
from all57_budget import audit
from all57_pass import shortlist
from all57_studio import missing
from publish import eq
import all57_gallery as gallery

CUT='borderSE westway57 southBus57 alley M16 V13 greenTree A_aid B_register B_shelves C_triage C_duty D_landing Tower_lift gateSide borderQuay'.split()
def film(ids):
    path=Q/'doi-chieu.mp4'
    with av.open(str(path),'w') as mux:
        st=mux.add_stream('libx264',rate=10)
        st.width,st.height,st.pix_fmt=1600,720,'yuv420p'
        st.options={'threads':'2','preset':'veryfast','crf':'17'}
        for key in ids:
            with Image.open(Q/(key+'.jpg')) as img:pixels=np.asarray(img.convert('RGB'))
            for _ in range(30):
                for pkt in st.encode(av.VideoFrame.from_ndarray(pixels,format='rgb24')):mux.mux(pkt)
        for pkt in st.encode():mux.mux(pkt)
    with av.open(str(path)) as movie:
        assert sum(1 for _ in movie.decode(video=0))==len(ids)*30

def mosaic(stem,keys,name,title,cols,w):
    h=round(w*.68)
    rows=(len(keys)+cols-1)//cols
    bg=Image.new('RGB',(cols*(w+14)+14,rows*(h+45)+90),'#111b20')
    draw=ImageDraw.Draw(bg)
    draw.text((16,15),title,fill='#f1f5e8',font=font(28,True))
    draw.text((16,50),'REDSIGNAL    /    MÀN 1      •      Camera Craftland Studio',fill='#83e5c3',font=font(18,True))
    for j,(key,label) in enumerate(keys):
        x=14+(j%cols)*(w+14);y=85+(j//cols)*(h+45)
        draw.text((x,y),label,font=font(18,True),fill='#eeeae1')
        with Image.open(D/stem/(key+'.png')) as photo:
            img=ImageOps.contain(photo.convert('RGB'),(w,h),Image.Resampling.LANCZOS)
            bg.paste(img,(x,y+28))
    bg.save(Q/(name+'.jpg'),quality=94,subsampling=0)

def main():
    final=read('all57_verified_closed')
    assert final['snapshot']=='all57_closed' and not final['failed']
    b=audit('all57_closed',packs=True)
    assert b['changes']['instance_triangles']['change']==final['geometry']['net_triangles']
    assert read('all57_closed_build')['success'] and read('all57_release_build')['success']
    by={q['id']:q for q in read('all57_closed')}
    batches=sum(by[i]['modelOptimization']==1 for i in shortlist(read('all57_before')))
    assert batches==365
    gallery.CAPTIONS['rooftop']=('Tòa B','Cửa buồng thang phía mái','Biển hướng tầng và lan can ở lối lên mái.')
    gallery.CAPTIONS['A_dispatch']=('Trạm cứu hộ','Bàn điều phối','Biểu tượng loa và chữ đội chơi thuộc lớp hiển thị của Studio.')
    gallery.CAPTIONS['borderSE']=('Rìa bản đồ','Góc đông nam','So khoảng hở sau cầu cạn. Lưới trắng là lớp hiển thị của Studio.')
    gallery.CAPTIONS['greenTree']=('Cây và vỉa hè','Gốc cây cạnh ngã tư','Chỉnh theo phần rễ xòe ngang nhìn thấy, kiểm tra lại điểm tiếp xúc với đất.')
    rows,ids=build(boards=CUT)
    assert len(rows)==168 and ids==CUT
    pairs={q['id']:q for q in rows}
    assert all(n in pairs for n,_,_ in missing())
    assert len({q[0] for q in read('all57_road_poses')})==85
    views=[]
    for row in rows:
        item=dict(id=row['id'],title=row['title'],position=row['pose'][0],rotation=row['pose'][1])
        for side in ('left','right'):
            p=row[side]
            item[side]=p.parent.name
            item[side+'_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
            with Image.open(p) as im:im.verify()
        views.append(item)
    runs=read('all57_logs_final')
    summary=dict(build=read('all57_closed_build')['success'],client_playtested=False,cost=None,fps=None,
            error_log_counts={k:len(v) for k,v in runs.items()},summary=final['summary'],failed=final['failed'],
            review=final['review'],party=final['party'],baseline_formation_failures={
            k:[n for n,q in trial['trials'].items() if not q['clear']] for k,trial in read('all57_party_baseline')['routes'].items()},
            joint=final['joint'],gate=final['gate'],road=final['roads']['summary'],beacon=final['navigation']['beacon'],
            raycast=final['collision']['raycast'],vehicles=final['fleet'],trails=read('all57_trails'),
            budget=b,classic_batch=batches,views=views,closed_missing=[q[0] for q in missing()])
    (Q/'kiem-tra.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    mosaic('all57_above',[('tile%02d'%i,'Ô %02d'%(i+1)) for i in range(16)],'toan-quan','16 góc nhìn từ trên cao     /     Bắc ở phía trên',4,401)
    mosaic('all57_details',[('base%d'%i,'Chân đèn %02d'%(i+1)) for i in range(7)]+[('palm66','Điểm 66'),('post107','Điểm 107'),('post113','Điểm 113')],'chan-den','Chân đèn và các vị trí sát lối sang đường',2,581)
    mosaic('all57_details',[('padView','Hướng từ sân đáp ra tháp'),('padPlan','Nhìn xuống mái'),('steps','Lối ra khỏi buồng thang'),('exchange','Lối giao nhận M16'),('terminalWest','Kè phía tây'),('terminalEast','Kè phía đông')],'kiem-lai','Các vị trí kiểm tra bổ sung',2,685)
    mosaic('all57_treecheck',[(q[0],'Gốc cây %02d'%(i+1)) for i,q in enumerate(read('all57_treecheck_poses'))],'goc-cay','Kiểm tra 14 gốc cây sau điều chỉnh',3,433)
    film(ids)
    print('frames',len(ids)*30,'errors',summary['error_log_counts'],flush=True)
if __name__=='__main__':main()

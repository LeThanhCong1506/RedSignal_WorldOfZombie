"""Uncropped MCP camera comparisons from the two Meridian passes."""
from media import face,Image,ImageDraw,ivory,mint,gold,bg,grey
from studio_v2 import D,ROOT,read
from meridian_qa import poses
from publish import eq
import json,zipfile
import sys
PASS=sys.argv[1] if len(sys.argv)>1 else 'check'
Q=ROOT/'QA/RedSignal_M1/Meridian'
Q.mkdir(exist_ok=True,parents=True)
titles={
 'mast':'Đèn cứu hộ · mặt trước','user':'Mặt sau tòa B · góc Studio ban đầu','inside':'Cầu thang trong · hướng lên chiếu nghỉ',
 'escape':'Cầu thang ngoài · hướng lên mái','north':'Mặt bắc · cửa sổ và khung thang','peek':'Chiếu nghỉ · hướng tháp C',
 'rearMast':'Đèn cứu hộ · mặt sau','landing':'Cầu thang trong · vế thứ hai','roof':'Cửa mái · nhìn xuống',
 'roofexit':'Lối từ mái ra thang ngoài','lower':'Cầu thang trong · từ chiếu nghỉ thứ hai','cross':'Dấu thập · nhìn từ sân đáp',
 'service':'Góc đông bắc · đường ống và bệ cửa','head':'Cụm thông gió buồng thang','seam':'Mối nối hai mặt tường','rear':'Kết cấu đỡ chiếu nghỉ',
 'outside':'Mép ngoài · chân cột thép','garage':'Từ sân gara nhìn về B','merge':'Từ điểm hội nhìn lên B'}
def sheet(k,n,mid=False):
 fname= k+'.png'
 left=D/'meridian_pre'/fname
 right=D/PASS/fname
 if not right.exists():right=D/'trim_post'/fname
 if not right.exists():right=D/'meridian_post'/fname
 sources=[left,right]
 tags=['TRƯỚC','SAU']
 if mid:
  sources.insert(1,D/'meridian_post'/fname)
  tags=['TRƯỚC','SAU LƯỢT 1','SAU LƯỢT 2']
 ims=[Image.open(f).convert('RGB') for f in sources]
 assert len(set(img.size for img in ims))==1
 w,h=ims[0].size
 page=Image.new('RGB',(w*len(ims)+30*(len(ims)+1),h+202),bg)
 d=ImageDraw.Draw(page)
 d.rectangle((30,23,39,57),fill='#ee674f')
 d.text((58,18),'REDSIGNAL     /     '+titles[k],fill=ivory,font=face(31))
 d.text((page.width-32,27),'MERIDIAN     /   %02d'%n,fill=grey,font=face(19),anchor='ra')
 for j,img in enumerate(ims):
  x=30+j*(w+30)
  d.text((x,78),tags[j],fill=mint if j==len(ims)-1 else gold,font=face(21))
  page.paste(img,(x,116))
 d.line((30,h+136,page.width-30,h+136),fill='#33505c',width=1)
 d.text((30,h+152),'Craftland Studio   /   Camera MCP cùng vị trí và hướng nhìn. Vòng xanh và lưới là ký hiệu trong editor.',font=face(18,False),fill=grey)
 page.save(Q/(k+('-3' if mid else '')+'.jpg'),quality=94,subsampling=0)
 return [p.parent.name+'/'+p.name for p in sources]
if __name__=='__main__':
 for name in ('meridian_pre','meridian_post','trim_post',PASS):
  assert eq(read(name+'_camera'),read(name+'_restored'),.0005)
 assert len(titles)==len(poses())+1
 manifest={k:sheet(k,i) for i,k in enumerate(titles,1)}
 sheet('inside',3,True)
 (Q/'goc-chup.json').write_text(json.dumps(dict(pairs=manifest,poses=poses(),studio=read('meridian_pre_camera')),ensure_ascii=False,indent=2),encoding='utf8')
 from media import contact
 contact('Biển lên mái và cửa vào  /  mở lại bản lưu','bien.jpg',[('Chiếu nghỉ',PASS+'/inside'),('Sảnh Meridian',PASS+'/lobbyB')],2)
 names=[PASS+'_build','meridian_metrics','meridian_saved_verified','meridian_atlas','RS39Meridian','RS40Stair','RS39Meridian_edits','RS39Meridian_lib','RS40Stair_lib']+[PASS+'_log_'+x for x in ('client','build','server','editor','resource')]
 for nm in names:
  if 'log' in nm:assert read(nm)==[]
  (Q/(nm+'.json')).write_text(json.dumps(read(nm),ensure_ascii=False,indent=2),encoding='utf8')
 with zipfile.ZipFile(Q/'mcp.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for nm in ('meridian_base','meridian_saved',PASS+'_saved','meridian_pre_restored','meridian_post_restored','trim_post_restored',PASS+'_restored'):
   z.write(D/(nm+'.json'),nm+'.json')
  z.write(D/'RS35District_signs.json','RS35District_signs.json')
 print(len(manifest),'pairs; restored cameras; logs checked')

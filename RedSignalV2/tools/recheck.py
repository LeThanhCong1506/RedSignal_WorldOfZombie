"""Offline regression suite from two read-only MCP exports, without Studio access."""
from pathlib import Path
import subprocess,sys,tempfile,zipfile
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
QA=REPO/'QA/RedSignal_M1'
if not (QA/'MoiNoiDuongVaVia').exists():
 QA=REPO.parent/'RedSignal_WorldOfZombie/QA/RedSignal_M1'
folder=QA/'V2'
if not (folder/'mcp-qa.zip').is_file():folder=ROOT/'QA/RedSignal_M1/V2'
def run():
 target=ROOT/'.studio-v2';out=target/'rerun';out.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(folder/'mcp-qa.zip') as dump, tempfile.TemporaryDirectory(dir=target) as work:
  w=Path(work)
  for filename in ['baseline.json','handoff.json']:
   (w/filename).write_bytes(dump.read(filename))
  env=dict(__import__('os').environ,RS_TEST_SNAPSHOT=str(w))
  py=[sys.executable,'-B','-X','utf8']
  for script in ['buildings_qa','routes','verify_roads','navigation']:
   args=['--scene',w/'handoff.json','--out',out]
   if script!='buildings_qa':args+=['--qa',QA]
   subprocess.run(py+[ROOT/'tools'/(script+'.py')]+args,check=True,env=env)
  subprocess.run(py+['-m','unittest','discover','-s',ROOT/'tests','-v'],check=True,env=env)
  reports = ('kiem-tra-cong-trinh.csv','kiem-tra-cong-trinh.json','navigation.json',
             'roads-live-crossings.csv','roads-live-segments.csv','roads-live-unprofiled.csv',
             'roads-live.json','route-waypoints.csv','routes.json')
  def contents(p):
   return p.read_text(encoding='utf-8-sig')
  differences = [name for name in reports if contents(folder/name)!=contents(out/name)]
  if differences:
   raise RuntimeError('Sai khác với hồ sơ đã bàn giao: '+', '.join(differences))
  print('Đã tái lập đủ 9 báo cáo đo từ bản kê MCP.')
if __name__=='__main__':run()

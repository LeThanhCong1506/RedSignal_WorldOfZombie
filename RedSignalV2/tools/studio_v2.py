"""Background-only Craftland MCP client for RedSignal M1. No UI automation."""
import sys, json, base64, time, urllib.request, tomllib, math, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parent if (ROOT.parent/'.git').exists() else ROOT.parent.parent/'RedSignal_WorldOfZombie'
D=ROOT/'.studio-v2'
D.mkdir(exist_ok=True)
def write(k,v): (D/(k+'.json')).write_text(json.dumps(v,ensure_ascii=False),encoding='utf-8')
def read(k):return json.loads((D/(k+'.json')).read_text(encoding='utf-8'))
def vec(x,y,z):return dict(x=float(x),y=float(y),z=float(z))
class Studio:
 def __init__(self):
  self.url=tomllib.loads((PROJECT/'.codex/config.toml').read_text(encoding='utf-8-sig'))['mcp_servers']['craftland_studio']['url']
  self.headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
  self.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
  self.seq=0
  init=self.rpc('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='RedSignalM1',version='2')))
  self.headers['MCP-Protocol-Version']=init['protocolVersion']
  self.rpc('notifications/initialized',{})
  self.index=self.resource('index')
  if 'Craftland' not in self.index: raise RuntimeError('Unexpected server')
 def rpc(self,method,params):
  self.seq+=1
  notification=method.startswith('notifications/')
  request=dict(jsonrpc='2.0',method=method,params=params)
  if not notification: request['id']=self.seq
  req=urllib.request.Request(self.url,data=json.dumps(request).encode(),headers=self.headers,method='POST')
  with self.opener.open(req,timeout=12 if method=='initialize' else 120) as res:
   if res.headers.get('Mcp-Session-Id'): self.headers['Mcp-Session-Id']=res.headers['Mcp-Session-Id']
   if notification:return
   if 'text/event-stream' in res.headers.get('Content-Type',''):
    for l in res:
     if not l.startswith(b'data:'):continue
     v=json.loads(l[5:].strip())
     if v.get('id')==self.seq:break
    else: raise RuntimeError('No response')
   else:v=json.load(res)
  if 'error' in v:raise RuntimeError(v['error'])
  return v['result']
 def resource(self,k):
  doc=self.rpc('resources/read',{'uri':'instructions://'+k})['contents'][0]['text']
  (D/(k+'.md')).write_text(doc,encoding='utf8')
  return doc
 def prepare(self):
  self.resource('entities-assets')
  self.resource('physics')
  self.tools={e['name']:e for e in self.rpc('tools/list',{})['tools']}
  write('schema',self.tools)
  cur=self.call('asset-get',assetId='current-scene',withEntities='false')
  write('active',cur)
  self.id=cur['id']
  if self.id!='hffztsqqso7-lw7lmhnn-2mwx0ree7c5':raise RuntimeError(('Wrong scene, refusing changes',cur))
 def raw(self,k,**args):
  assert k in self.tools,k
  v=self.rpc('tools/call',dict(name=k,arguments=args))
  if v.get('isError'):raise RuntimeError((k,str(v.get('content'))[:700]))
  return v
 def call(self,k,**args):
  v=self.raw(k,**args)
  if v.get('structuredContent'):return v['structuredContent']
  s=v['content'][0]['text']
  try:return json.loads(s)
  except ValueError:return s
 def scan(self,n):
  data=[]
  for p in range(1,101):
   page=self.call('asset-get',assetId=self.id,withEntities='full',entities_page=p,entities_page_size=200)
   data.extend(page['entities'])
   if p>=page['_entities_pagination']['total_pages']:break
  else:raise RuntimeError('scene too large')
  assert len(data)==len({e['id'] for e in data}) and len(data)>1000
  write(n,data)
  print(n,len(data),'entities',flush=True)
  return data
 def photo(self,n,w=1080,h=680):
  b=self.raw('camera-screenshot',width=w,height=h)
  file=D/(n+'.png')
  file.parent.mkdir(exist_ok=True,parents=True)
  file.write_bytes(base64.b64decode(next(e['data'] for e in b['content'] if e['type']=='image')))
 def shot(self,n,p,r,w=1080,h=680):
  s=self.call('camera-set-state',position=vec(*p),rotation=vec(*r))
  assert 'cameraState' in s,s
  time.sleep(.28)
  self.raw('camera-screenshot',width=320,height=200)
  time.sleep(.13)
  self.photo(n,w,h)
 def update(self,i,**props):
  o=self.call('asset-entity-update',assetId=self.id,entityIds=i,properties=props)
  if 'NOT set' in str(o) or (isinstance(o,dict) and (o.get('failCount') or o.get('success') is False)):raise RuntimeError(str(o)[:450])
 def save(self): print(self.call('asset-save',assetId=self.id),flush=True)
if __name__=='__main__':
 s=Studio()
 cmd,*args=sys.argv[1:]
 if cmd=='index':print(s.index)
 else:
  s.prepare()
  if cmd=='snapshot':
   print(read('active'),len(s.tools),flush=True)
   s.scan(args[0])
  elif cmd=='capture':
   for n,p,r in read(args[0]):
    s.shot(args[1]+'/'+n,p,r)
    print(n,flush=True)
  else:
   from overhaul import run
   run(s,cmd,args)

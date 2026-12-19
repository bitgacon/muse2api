"""Studio integration checks for upstream 1.6.17 features; no Muse account."""
import asyncio,base64,os,sys,tempfile,time,json
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from test_async_images import Client
from muse_v2 import video_ratio,video_seconds
assert [video_seconds(x) for x in (0,2,4,25,30,45)]==[6,4,4,25,30,30]
assert [video_ratio(None,x) for x in ('2560x1080','1920x1080','1440x1080','1080x1080','1080x1440','720x1280')]==['21:9','16:9','4:3','1:1','3:4','9:16']
async def check():
 with tempfile.TemporaryDirectory(dir=ROOT/'work') as home:
  os.environ.update(MUSE2API_HOME=home,MUSE2API_KEY='qa-only',MUSE2API_PROFILE_ROOT=home)
  import app
  assert app.resolve_model('muse-video-2.0')=='muse-video'
  assert app.resolve_model('muse-image-2')=='muse-image'
  for ratio in ('21:9','16:9','4:3','1:1','3:4','9:16'):
   for seconds in (4,20,30):
    r=app.VideoRequest(prompt='A cinematic scene',duration=seconds,aspect_ratio=ratio)
    prompt=app.build_video_prompt(r);assert f'{seconds}-second video' in prompt and ratio in prompt
  assert 'do not continue it' in app.build_video_prompt(app.VideoRequest(prompt='Change outfit',videos=['video'],video_mode='edit'))
  assert 'Continue seamlessly' in app.build_video_prompt(app.VideoRequest(prompt='Keep walking',videos=['video'],video_mode='extend'))
  captures=[]
  def fake_run(*a,**k):
   captures.append(k.get('reference_image'));return {'filename':'new.mp4','size':12,'kind':'video'},'fixture'
  app._run_generation=fake_run
  async with Client(app.app,{'Authorization':'Bearer qa-only'}) as c:
   r=await c.request('POST','/v1/videos',json_data={'prompt':'Change outfit','duration':30,'videos':['data:video/mp4;base64,fixture'],'audios':['data:audio/wav;base64,fixture'],'video_mode':'edit'})
   assert r.status_code==200,r.body
   for _ in range(50):
    if captures:break
    await asyncio.sleep(.01)
   assert captures and captures[0][0].startswith('data:video/')
   bad=await c.request('POST','/v1/videos',json_data={'prompt':'x','duration':31});assert bad.status_code==422
  from store import Store
  s=app.store;a=s.add_account({'hatch_sess':'fixture'},label='fixture')
  s.record_video_success(a['id']);assert s.list_accounts()[-1]['video_24h_count']==1
  s.mark_video_cooldown(a['id'],'quota fixture');assert s.is_video_cooling(s.get_account(a['id']))
  assert s.pick_account(kind='image') is not None and s.pick_account(kind='video') is None
  from engine import MuseEngine
  e=MuseEngine(SimpleNamespace(profile_dir=home))
  for mime,content in [('text/plain',b'hello'),('text/markdown',b'# hello'),('text/csv',b'a,b'),('application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',b'PK\x03\x04fixture')]:
   b64,actual=e._normalize_image('data:'+mime+';base64,'+base64.b64encode(content).decode());assert base64.b64decode(b64)==content and actual==mime
 print('PASS: V2 aliases, 18 duration/ratio cases, edit/extend, media forwarding, cooldown separation and Studio document MIME compatibility')
asyncio.run(check())

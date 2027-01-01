import sys,os,asyncio,json,io
from pathlib import Path
root=Path(__file__).resolve().parent
os.environ.setdefault('ORCA_LIVE_ROOT',str(root/'hermes-src'))
os.environ['ORCA_LIVE_CLI']='offline-no-cli'
sys.path.insert(0,str(root/'orca-live'))
import live as l
assert l.q.MODEL=='qwen-audio-4-live'
assert l.dispatch_cue('直接派发，让三个智能体调查项目结构')=='direct'
assert l.dispatch_cue('确认执行')=='confirm'
assert not l.dispatch_cue('不要直接派发，取消这次任务')
assert l.ordinary('调查项目结构') and not l.ordinary('删除文件')
assert l.spoken_target('把 Hermes 的结果读给我听')=='hermes'
cfg={'agents':['codex','antigravity','hermes'],'default':'codex'}
assert len(l.plan({'all':'调查项目结构'},cfg))==3
assert 'orca_read_hermes' in {t['name'] for t in l.tools_for(cfg)}
class Dummy:
    async def command(self,obj):self.received=obj
d=Dummy()
sys.stdin=io.TextIOWrapper(io.BytesIO('{"op":"read","text":"中文"}\n'.encode()))
asyncio.run(l.Call.controls(d))
assert d.received['text']=='中文'
print('Offline checks passed. No microphone, cloud call or agent dispatch.')
import numpy as np
a=l.Audio()
rng=np.random.default_rng(18)
ref=rng.integers(-5000,5000,80,dtype=np.int16)
a.append(np.tile(np.repeat(ref,6),4).tobytes())
out=bytearray(960)
a.out(out,480,None,None)
assert a.playing and any(out)
assert a.mic(np.repeat(ref,4).tobytes())==bytes(640)
for _ in range(3):
    a.mic(rng.integers(-10000,10000,320,dtype=np.int16).tobytes())
assert a.until>l.time.monotonic()
a.clear()
assert not a.playing and not a.queue
print('Synthetic audio buffer, echo, ducking and interrupt checks passed.')

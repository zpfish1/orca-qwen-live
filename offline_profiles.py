"""Exercise local-only profile lookup with generated values in an empty temporary home."""
import os,sys,json,tempfile,secrets
from pathlib import Path
with tempfile.TemporaryDirectory(prefix='orca-local-scope-') as td:
    base=Path(td)
    os.environ['HERMES_HOME']=str(base)
    os.environ.pop('QWEN_LIVE_API_KEY',None)
    sys.path.insert(0,str(Path(__file__).resolve().parent/'orca-live'))
    import live
    from hermes_constants import get_default_hermes_root
    from hermes_cli.profiles import get_profile_dir
    assert get_default_hermes_root().resolve()==base.resolve()
    name='testing-voice'
    named=base/'profiles'/name
    assert get_profile_dir(name).resolve()==named.resolve()
    named.mkdir(parents=True)
    (named/'config.yaml').write_text('{}',encoding='utf8')
    def fake():return 'synthetic:sk-'+secrets.token_hex(10)+'.test'
    k1=fake();k2=fake()
    temp=base/'test-config.json'
    temp.write_text('{}',encoding='utf8')
    (base/'.env').write_text(live.q.KEY+'='+k1+'\n',encoding='utf8')
    assert live.voice_credentials(temp)==tuple(k1.split(':'))
    temp.write_text(json.dumps({'voiceProfile':name}),encoding='utf8')
    assert not live.voice_credentials(temp)
    (named/'.env').write_text(live.q.KEY+'='+k2+'\n',encoding='utf8')
    assert live.voice_credentials(temp)==tuple(k2.split(':'))
    temp.write_text(json.dumps({'voiceProfile':'does-not-exist'}),encoding='utf8')
    try:live.voice_credentials(temp)
    except Exception as e:assert getattr(e,"status_code",None)==404
    else:raise AssertionError('unknown profile must fail')
    print("Offline profile isolation passed: legacy, no fallback, named, missing.")

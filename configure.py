"""Use the Python environment of a patched Hermes checkout."""
import os, sys, subprocess, json, shutil
from pathlib import Path
base=Path(__file__).resolve().parent
if len(sys.argv)<2:raise SystemExit('configure.py HERMES_ROOT [ORCA_CLI]')
root=Path(sys.argv[1]).resolve()
py=Path(sys.executable).absolute()
if not (root/'speech/voice/qwen_live.py').is_file():raise SystemExit('Install the Hermes Qwen Live patch first')
cli=Path(sys.argv[2] if len(sys.argv)>2 else shutil.which('orca') or '.').absolute()
if not cli.is_file() or (os.name=='nt' and cli.suffix.lower()!='.exe'):raise SystemExit('Provide a native Orca CLI executable')
for op in ('installed','list'):
    data=json.loads(subprocess.check_output([cli,'agent',op,'--environment','local','--json'],timeout=15))
    if not isinstance(data['result']['agents'],list):raise SystemExit('Unexpected CLI output')
subprocess.run([py,'-B',base/'offline.py'],env=dict(os.environ,ORCA_LIVE_ROOT=str(root)),check=True)
(base/'orca-live/runtime.json').write_text(json.dumps(dict(cli=str(cli),py=str(py),home=str(root)),indent=2),encoding='utf-8')
print('Orca CLI ready. Add orca-live as a development folder.')

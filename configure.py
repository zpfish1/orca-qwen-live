"""Configure Orca with the Python environment from a patched Hermes checkout."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

base = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("hermes_root", type=Path)
parser.add_argument("orca_cli", nargs="?", default=shutil.which("orca"))
parser.add_argument("--profile", help="Local Hermes profile owning the Qwen Live credentials")
args = parser.parse_args()
root = args.hermes_root.expanduser().resolve()
# Preserve the virtualenv path even if bin/python points to a system interpreter.
py = Path(sys.executable).absolute()
if not (root / "speech/voice/qwen_live.py").is_file():
    parser.error("Install the Hermes Qwen Live patch first")
cli = Path(args.orca_cli or ".").expanduser().absolute()
if not cli.is_file() or (os.name == "nt" and cli.suffix.lower() != ".exe"):
    parser.error("Provide a native Orca CLI executable")

runtime = dict(cli=str(cli), py=str(py), home=str(root))
if args.profile is not None:
    sys.path.insert(0, str(root))
    from hermes_cli.profiles import normalize_profile_name, profile_exists, validate_profile_name

    if not args.profile.strip():
        parser.error("Specify an existing Hermes profile")
    try:
        profile = normalize_profile_name(args.profile.strip())
        validate_profile_name(profile)
    except ValueError:
        parser.error("Invalid Hermes profile name")
    if not profile_exists(profile):
        parser.error("Unknown Hermes profile")
    runtime["voiceProfile"] = profile

for op in ("installed", "list"):
    try:
        result = subprocess.run(
            [cli, "agent", op, "--environment", "local", "--json"],
            capture_output=True, timeout=15, check=True,
        )
        agents = json.loads(result.stdout)["result"]["agents"]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        parser.error(f"Cannot read 'orca agent {op}'. Open Orca with a project and check the native CLI.")
    if not isinstance(agents, list):
        parser.error("Unexpected Orca CLI output")

for test in ("offline.py", "offline_profiles.py"):
    subprocess.run(
        [py, "-B", base / test],
        env=dict(os.environ, ORCA_LIVE_ROOT=str(root)), check=True,
    )

target = base / "orca-live/runtime.json"
target.write_text(json.dumps(runtime, indent=2) + "\n", encoding="utf-8")
print("Orca CLI ready. Add orca-live as a development folder.")

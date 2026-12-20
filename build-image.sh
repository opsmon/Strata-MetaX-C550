#!/usr/bin/env bash
# Prepare a new Docker build context with a fixed list of inputs.
set -euo pipefail
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
test -x build6/strata
test -f src/terminal/serve/server.py
python3 - <<'PY'
import os, shutil, subprocess, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    dst = Path(tmp)
    for name in ('LICENSE', 'GGML-LICENSE', 'STRATA-LICENSE', 'NOTICE.md', 'Dockerfile', '.dockerignore'):
        shutil.copy(name, dst)
    root = dst / 'root'
    shutil.copytree('root/serve100', root / 'serve100')
    shutil.copy('env.sh', root)
    (root / 'build6').mkdir()
    shutil.copy('build6/strata', root / 'build6')
    shutil.copytree('src/terminal', root / 'src/terminal', symlinks=True,
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    image = os.environ.get('IMAGE', 'local/strata-c550:0.1.84-q4s-2slot')
    subprocess.run(['docker', 'build', '--network', 'none', '-t', image, tmp], check=True)
    subprocess.run(['docker', 'image', 'inspect', '--format', '{{.Id}}', image], check=True)
PY

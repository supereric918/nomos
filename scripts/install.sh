#!/usr/bin/env sh
set -eu

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 is required to run the installer." >&2
  exit 1
fi

SCRIPT_DIR=""
case "${0:-}" in
  ""|-*|sh|*/sh|dash|*/dash|bash|*/bash|ash|*/ash|ksh|*/ksh|zsh|*/zsh)
    ;;
  *)
    if [ -f "$0" ]; then
      SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
    fi
    ;;
esac

if [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/install.py" ]; then
  exec python3 "$SCRIPT_DIR/install.py" "$@"
fi

# Fallback for piped execution: curl -fsSL <raw-url>/scripts/install.sh | sh -s -- ...
exec python3 - "$@" <<'PYEOF'
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

TARBALL_URL = "https://github.com/supereric918/nomos/archive/refs/heads/main.tar.gz"
caller_cwd = os.getcwd()
args = sys.argv[1:]

with tempfile.TemporaryDirectory(prefix="fpa-install-") as tmp:
    tmp_path = Path(tmp)
    archive = tmp_path / "repo.tar.gz"
    with urllib.request.urlopen(TARBALL_URL, timeout=30) as resp, archive.open("wb") as out:
        shutil.copyfileobj(resp, out)
    with tarfile.open(archive, "r:gz") as tf:
        root = tmp_path.resolve()
        for member in tf.getmembers():
            dest = (tmp_path / member.name).resolve()
            if not str(dest).startswith(str(root) + os.sep) and dest != root:
                raise RuntimeError(f"Unsafe archive entry: {member.name}")
            if member.issym() or member.islnk() or member.isdev():
                raise RuntimeError(f"Unsupported archive entry type: {member.name}")
        if hasattr(tarfile, "data_filter"):
            tf.extractall(tmp_path, filter="data")
        else:
            tf.extractall(tmp_path)
    install_scripts = list(tmp_path.glob("*/scripts/install.py"))
    if not install_scripts:
        raise RuntimeError("Could not locate scripts/install.py in downloaded archive.")
    cmd = [sys.executable, str(install_scripts[0])] + args
    raise SystemExit(subprocess.call(cmd, cwd=caller_cwd))
PYEOF

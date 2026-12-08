#!/bin/sh
# Checks for this repo (factorium gate): every script parses, and the tmux touch config still generates.
set -eu
cd "$(dirname "$0")"
for f in hish/install.sh hish/files/etc/profile.d/*.sh hish/files/usr/local/bin/hish-dial; do sh -n "$f"; done
zsh -n setup-pad; zsh -n mac/pad-proxy
uv run --no-project python -I hish/gen-tmux-touch.py | grep -q '^bind -n MouseDown1Status '
uv run --no-project python -I -m py_compile hish/agy-patch-lrcpc.py
if grep -r -l -E 'access_token|refresh_token|uuid: [0-9a-f]|public-key: ' --exclude=gate.sh . >/dev/null; then
  echo "gate: something secret-looking is in the repo" >&2; exit 1
fi
echo "gate ok"

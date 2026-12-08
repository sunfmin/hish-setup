#!/bin/sh
# Installs or refreshes this setup inside HiSH (Alpine, root). Safe to rerun.
# ../setup-pad (on the Mac) unpacks the bundle to /tmp/hish-setup and types:
#   sh /tmp/hish-setup/hish/install.sh
# The bundle's secrets/ holds what never goes in git: the Mac's ssh key, mihomo config,
# the agy login token, and the pinned mihomo + geo files (HiSH has no proxy until mihomo runs).
set -eu
here=$(cd "$(dirname "$0")" && pwd)
bundle=$(cd "$here/.." && pwd)   # /tmp/hish-setup; holds secrets/, removed on exit
secrets=$bundle/secrets
status=/mnt/shared/hish-setup.status
echo running > "$status"
trap 'rc=$?; rm -rf "$bundle" /mnt/shared/hish-setup.tar; sync; echo "exit $rc" > "$status"; sync' EXIT
step() { printf '\n== %s\n' "$*"; }

step "packages (apk)"
apk add -q openssh socat curl bash tmux python3 dbus gnome-keyring libsecret

step "files: profile.d, sshd, hish-dial"
cp -R "$here/files/." /
chmod 755 /usr/local/bin/hish-dial
chmod 644 /etc/profile.d/*.sh /etc/ssh/sshd_config.d/hish.conf

step "ssh: host keys and the Mac's key"
ssh-keygen -A >/dev/null
mkdir -p /root/.ssh && chmod 700 /root/.ssh
touch /root/.ssh/authorized_keys && chmod 600 /root/.ssh/authorized_keys
while read -r key; do
  [ -n "$key" ] && ! grep -qxF "$key" /root/.ssh/authorized_keys && echo "$key" >> /root/.ssh/authorized_keys
done < "$secrets/authorized_keys"

step "tmux: base config plus generated touch buttons"
{ cat "$here/tmux.base.conf"; python3 -I "$here/gen-tmux-touch.py"; } > /root/.tmux.conf

step "mihomo (proxy on 127.0.0.1:7890)"
mkdir -p /etc/mihomo && chmod 700 /etc/mihomo
gunzip -c "$secrets/mihomo.gz" > /tmp/mihomo.new
changed=
cmp -s /tmp/mihomo.new /usr/local/bin/mihomo || { install -m 755 /tmp/mihomo.new /usr/local/bin/mihomo; changed=1; }
rm -f /tmp/mihomo.new
cmp -s "$secrets/mihomo-config.yaml" /etc/mihomo/config.yaml || { install -m 600 "$secrets/mihomo-config.yaml" /etc/mihomo/config.yaml; changed=1; }
install -m 644 "$secrets/Country.mmdb" "$secrets/geosite.dat" /etc/mihomo/
# Restart only when binary or config changed: open connections (a running agy's) go through it.
. /etc/profile.d/00-svc.sh
if [ -n "$changed" ] && svc_alive /run/mihomo.pid; then read -r p < /run/mihomo.pid; kill "$p"; sleep 1; fi
. /etc/profile.d/mihomo.sh
for _ in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null -m 3 http://127.0.0.1:9090/version && break; sleep 1; done
curl -s -m 10 -o /dev/null -w "google via proxy: %{http_code}\n" https://www.google.com

step "agy (official linux arm64 musl build, ldapr patched)"
manifest=$(curl -fsS -m 20 https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_arm64_musl.json)
field() { printf '%s' "$manifest" | python3 -I -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
version=$(field version)
have=$(/root/.local/bin/agy --version 2>/dev/null || true)
if [ "$have" = "$version" ]; then
  echo "agy $have already installed"
else
  work=$(mktemp -d)
  curl -fsS -m 600 -o "$work/agy.tar.gz" "$(field url)"
  echo "$(field sha512)  $work/agy.tar.gz" | sha512sum -c -s
  tar -xzf "$work/agy.tar.gz" -C "$work"
  mkdir -p /root/.local/bin
  python3 -I "$here/agy-patch-lrcpc.py" "$work/antigravity" /root/.local/bin/agy.new
  chmod 755 /root/.local/bin/agy.new && mv /root/.local/bin/agy.new /root/.local/bin/agy
  rm -rf "$work"
  echo "agy $(/root/.local/bin/agy --version)"
fi

step "agy login: token file (ssh sessions) and keyring (the Pad's own console)"
mkdir -p /root/.gemini/antigravity-cli
(umask 077; cp "$secrets/agy-token.json" /root/.gemini/antigravity-cli/antigravity-oauth-token)
mkdir -p /root/.local/share/keyrings && chmod 700 /root/.local/share/keyrings
for f in default login.keyring; do
  [ -e "/root/.local/share/keyrings/$f" ] || install -m 600 "$here/keyrings/$f" /root/.local/share/keyrings/
done
. /etc/profile.d/keyring.sh
secret-tool store --label="Password for 'antigravity' on 'gemini'" service gemini username antigravity \
  < "$secrets/agy-token.json"

step "start sshd and hish-dial"
. /etc/profile.d/hish-ssh.sh
echo "done: reopen HiSH to land in tmux"

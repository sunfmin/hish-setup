# hish-setup

My setup for [HiSH](https://gitee.com/hackeris/hish) (an Alpine Linux terminal running as User-Mode Linux) on a Huawei MatePad, installed from the Mac in one command.

```sh
./setup-pad      # Pad on USB with debugging allowed, HiSH installed
ssh pad          # afterwards, from the Mac
```

## What you get in HiSH

- **ssh from the Mac** (`ssh pad`). HiSH sits behind NAT, so `hish-dial` dials the Mac's port 2201 and `mac/pad-proxy` (the `ProxyCommand`) tells it the Mac's IP over hdc. One session at a time.
- **mihomo** on `127.0.0.1:7890` with this Mac's Clash Verge nodes; login shells export `http(s)_proxy`.
- **agy** (Antigravity CLI), logged in as this Mac's agy user. The official musl build dies with SIGILL here (no LRCPC in HiSH's CPU), so `hish/agy-patch-lrcpc.py` rewrites its `ldapr` to `ldar`; auto-update is off, since an update would bring the crash back. Rerun `./setup-pad` to move to a newer agy.
- **tmux on open**, with touch buttons on the status bar (HiSH's key row can't be customized): tmux actions, Ctrl keys and symbols, agy keys (mode, interrupt, details) and commands, common shell commands. Edit `hish/gen-tmux-touch.py` to change them. `` ` `` is a second prefix.

## Secrets

Nothing secret is in git. `setup-pad` takes them fresh from this Mac each run (ssh public keys from the agent and `~/.ssh/*.pub`, Clash Verge's proxies, agy's token from the Keychain), carries them in a bundle that `install.sh` deletes when it ends, and installs them mode 600.

## HiSH app settings (by hand, in HiSH)

gear → 模拟器管理 → 修改: CPU 10 (the Pad has 12), memory as high as it goes. 设置: 强制后台 on, so the Linux keeps running when the screen is off.

## Things learned the hard way

- HiSH opens the console's stdin read-only; tmux draws through it, so `console-rw.sh` reopens it read-write.
- `aa force-stop` on HiSH can lose writes that were not synced: `install.sh` syncs before it ends.
- Every process start costs tens of ms in UML, so the login scripts check pid files with shell builtins (`00-svc.sh`).

# hish-setup

Sets up HiSH (Alpine Linux as User-Mode Linux) on a Huawei MatePad from the Mac: `./setup-pad`. See README.md.

- Nothing secret goes in git: `setup-pad` builds secrets from this Mac at install time. `./gate.sh` refuses secret-looking text.
- `hish/install.sh` must stay safe to rerun on a HiSH that is in use: it runs over ssh there, must not restart HiSH, and restarts mihomo only when its binary or config changed.
- Testing on the Pad: a hard stop of HiSH (`aa force-stop`) loses unsynced writes; `sync` first. Don't type into HiSH's terminal when something may be open in it (the user's tmux or agy).
- `./gate.sh` must pass before a commit.

## Agent skills

### Issue tracker

factorium's local tracker. See `docs/agents/issue-tracker.md`.

### Domain docs

single-context. See `docs/agents/domain.md`.

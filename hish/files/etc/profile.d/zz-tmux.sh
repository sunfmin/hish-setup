# Opening HiSH lands in tmux session "main" (created if missing). Only the Pad's own console, not SSH or
# shells already inside tmux. Not exec'd: detaching (or tmux failing) drops back to a plain shell.
# Runs after console-rw.sh, which tmux needs to draw anything.
if [ "$(readlink /proc/$$/fd/0)" = /dev/hvc0 ] && [ -z "$TMUX" ] && command -v tmux >/dev/null; then
  tmux new -A -s main
fi

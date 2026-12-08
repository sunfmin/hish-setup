# HiSH opens the console shell with stdin read-only (fd 1/2 are separate write-only fds).
# tmux draws through the client stdin it receives, so with a read-only stdin it shows nothing; reopen it read-write.
[ "$(readlink /proc/$$/fd/0)" = /dev/hvc0 ] && exec 0<>/dev/hvc0

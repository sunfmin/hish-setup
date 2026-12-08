# Start-once helpers for the login scripts below, using pid files and shell builtins only:
# each extra process costs ~20-100 ms here (UML, one CPU), and every login shell sources these.
svc_alive() { local p; [ -r "$1" ] && read -r p < "$1" && [ -n "$p" ] && [ -d "/proc/$p" ]; }
# svc_start PIDFILE LOG CMD...: run CMD detached in its own session, recording its pid, unless already alive.
svc_start() {
  local pidfile=$1 log=$2; shift 2
  svc_alive "$pidfile" && return 0
  (setsid sh -c 'echo $$ > "$0"; exec "$@"' "$pidfile" "$@" </dev/null >"$log" 2>&1 &)
}

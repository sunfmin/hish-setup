# Secret Service for agy (go-keyring): one session bus shared by all login shells.
# gnome-keyring is started on demand by D-Bus activation (starting it here too raced into two daemons).
command -v svc_start >/dev/null || . /etc/profile.d/00-svc.sh
export DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus-session
svc_alive /run/dbus-session.pid || { rm -f /run/dbus-session; svc_start /run/dbus-session.pid /dev/null dbus-daemon --session --address="$DBUS_SESSION_BUS_ADDRESS" --nofork --nopidfile; }

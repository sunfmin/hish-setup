# Start sshd and the dialer once per boot (login shells source this).
command -v svc_start >/dev/null || . /etc/profile.d/00-svc.sh
svc_alive /run/sshd.pid || /usr/sbin/sshd
svc_start /run/hish-dial.pid /dev/null /usr/local/bin/hish-dial

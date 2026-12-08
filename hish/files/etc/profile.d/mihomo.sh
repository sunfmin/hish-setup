# mihomo (the Mac Clash Verge config, /etc/mihomo) on 127.0.0.1:7890; start once per boot
command -v svc_start >/dev/null || . /etc/profile.d/00-svc.sh
svc_start /run/mihomo.pid /run/mihomo.log /usr/local/bin/mihomo -d /etc/mihomo
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890 all_proxy=http://127.0.0.1:7890
export HTTP_PROXY=$http_proxy HTTPS_PROXY=$https_proxy ALL_PROXY=$all_proxy
export no_proxy=localhost,127.0.0.1,::1 NO_PROXY=localhost,127.0.0.1,::1

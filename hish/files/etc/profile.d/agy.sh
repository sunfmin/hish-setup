export PATH="/root/.local/bin:$PATH"
# The official build crashes here (SIGILL on ldapr); /root/.local/bin/agy is a patched copy. An update would undo that.
export AGY_CLI_DISABLE_AUTO_UPDATE=1

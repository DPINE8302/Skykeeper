#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if curl --silent --fail --max-time 2 http://127.0.0.1:8769/hub.js | grep -q 'skykeeperHub'; then
  open 'http://127.0.0.1:8769/#alise'
else
  python3 tools/hub.py --open
fi

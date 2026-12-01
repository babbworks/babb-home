#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
requested_port="${BABHOME_PREVIEW_PORT:-8743}"
preview_port="$(python3 - "$requested_port" <<'PY'
import socket
import sys

start = int(sys.argv[1])
for port in range(start, start + 32):
    sock = socket.socket()
    try:
        sock.bind(("127.0.0.1", port))
    except OSError:
        continue
    else:
        sock.close()
        print(port)
        break
else:
    raise SystemExit(f"No free preview port found from {start} through {start + 31}.")
PY
)"
cd "$repo_root"

printf 'Building and serving the local preview at http://127.0.0.1:%s/\n' "$preview_port"
if [[ "$preview_port" != "$requested_port" ]]; then
  printf 'Port %s is occupied; using the next free port.\n' "$requested_port"
fi
printf 'Jekyll will rebuild on file changes and LiveReload will refresh the browser. Press Ctrl-C to stop.\n'
exec bundle exec jekyll serve \
  --config _config.yml,_config.preview.yml \
  --host 127.0.0.1 \
  --port "$preview_port" \
  --livereload

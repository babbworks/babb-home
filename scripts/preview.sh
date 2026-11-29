#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
preview_port="${BABHOME_PREVIEW_PORT:-8743}"
cd "$repo_root"

printf 'Building and serving the local preview at http://127.0.0.1:%s/\n' "$preview_port"
printf 'Jekyll will rebuild on file changes and LiveReload will refresh the browser. Press Ctrl-C to stop.\n'
exec bundle exec jekyll serve \
  --config _config.yml,_config.preview.yml \
  --host 127.0.0.1 \
  --port "$preview_port" \
  --livereload

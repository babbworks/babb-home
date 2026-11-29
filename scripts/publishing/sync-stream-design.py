#!/usr/bin/env python3
"""Sync STREAM content from babbworks/stream. Same as `scripts/babb-home sync stream`.

The canonical files live in the Stream repository; the copies here are
generated and must not be edited by hand. Paths are listed in
_data/sources.json.

Usage:
    scripts/publishing/sync-stream-design.py [stream-checkout] [--check | --preview]
"""
import sys

import sources

if __name__ == "__main__":
    raise SystemExit(sources.main(["stream", *sys.argv[1:]]))

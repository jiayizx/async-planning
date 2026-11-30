#!/usr/bin/env bash
# Wrapper for scripts/prepare_anonymous_export.py
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec python3 "${ROOT}/scripts/prepare_anonymous_export.py" "$@"

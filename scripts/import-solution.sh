#!/usr/bin/env bash
# Imports one solution package on its own with the Power Platform CLI (pac).
#
# Every package in solutions/ is standalone: it carries its own canvas app, cloud flows and connection references,
# so it can be imported alone, in any order. If the matching deployment-settings file has every ConnectionId filled
# in, the import is unattended; otherwise you map the connections in the maker portal.
#
# Usage: scripts/import-solution.sh <SolutionName> [--environment <url>] [--settings <file>]
set -euo pipefail

solution="${1:-}"
[ -n "$solution" ] || { echo "Usage: $0 <SolutionName> [--environment <url>] [--settings <file>]" >&2; exit 2; }
shift
environment=""
settings=""
while [ $# -gt 0 ]; do
  case "$1" in
    --environment) environment="${2:?--environment needs a value}"; shift 2 ;;
    --settings)    settings="${2:?--settings needs a value}"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
package="$(ls "$root"/solutions/"${solution}"_*.zip 2>/dev/null | sort | tail -n 1 || true)"
[ -n "$package" ] || { echo "No package named '$solution' found in solutions/." >&2; exit 1; }

[ -n "$settings" ] || settings="$root/solutions/settings/$solution.deploymentsettings.json"
args=(solution import --path "$package" --publish-changes)
[ -z "$environment" ] || args+=(--environment "$environment")

if [ -f "$settings" ]; then
  if grep -Eq '"ConnectionId": ""' "$settings"; then
    echo "warning: ConnectionId is empty in $settings; importing without it, map the connections when prompted." >&2
  else
    args+=(--settings-file "$settings")
  fi
fi

echo "Importing $(basename "$package")"
exec pac "${args[@]}"

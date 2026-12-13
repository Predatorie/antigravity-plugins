#!/usr/bin/env bash
set -euo pipefail

# Register this repository in ~/.gemini/config/plugins.json using an absolute path.
# Safe to re-run: preserves existing entries and avoids duplicates.

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_DIR="${HOME}/.gemini/config"
PLUGINS_JSON="${CONFIG_DIR}/plugins.json"

mkdir -p "${CONFIG_DIR}"

if command -v python3 >/dev/null 2>&1; then
  python3 - "${PLUGINS_JSON}" "${REPO_DIR}" <<'PY'
import json, os, sys, tempfile

cfg_path, repo_dir = sys.argv[1], sys.argv[2]
data = {}
if os.path.exists(cfg_path) and os.path.getsize(cfg_path) > 0:
    with open(cfg_path, "r", encoding="utf-8") as f:
        data = json.load(f)

entries = data.get("entries")
if not isinstance(entries, list):
    entries = []

norm_target = os.path.realpath(repo_dir)
already = False
for item in entries:
    if isinstance(item, dict) and isinstance(item.get("path"), str):
        if os.path.realpath(os.path.expanduser(item["path"])) == norm_target:
            item["path"] = repo_dir
            already = True
            break

if not already:
    entries.append({"path": repo_dir})

data["entries"] = entries

cfg_dir = os.path.dirname(os.path.abspath(cfg_path))
fd, tmp_path = tempfile.mkstemp(prefix=".plugins.json.", dir=cfg_dir)
try:
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(tmp_path, cfg_path)
except BaseException:
    if os.path.exists(tmp_path):
        os.unlink(tmp_path)
    raise
PY
elif command -v jq >/dev/null 2>&1; then
  tmp="$(mktemp "${PLUGINS_JSON}.tmp.XXXXXX")"
  trap 'rm -f "${tmp}"' EXIT INT TERM
  if [ -s "${PLUGINS_JSON}" ]; then
    jq --arg p "${REPO_DIR}" '
      .entries = ((.entries // []) | if any(.path == $p) then . else . + [{path: $p}] end)
    ' "${PLUGINS_JSON}" > "${tmp}" && mv "${tmp}" "${PLUGINS_JSON}"
  else
    jq -n --arg p "${REPO_DIR}" '{entries: [{path: $p}]}' > "${tmp}" && mv "${tmp}" "${PLUGINS_JSON}"
  fi
  trap - EXIT INT TERM
else
  if [ -s "${PLUGINS_JSON}" ]; then
    echo "Error: ${PLUGINS_JSON} already exists and neither python3 nor jq is installed to merge it safely." >&2
    echo "Add {\"path\": \"${REPO_DIR}\"} to its \"entries\" array manually." >&2
    exit 1
  fi
  escaped_repo="$(printf '%s' "${REPO_DIR}" | sed 's/\\/\\\\/g; s/"/\\"/g')"
  tmp="$(mktemp "${PLUGINS_JSON}.tmp.XXXXXX")"
  trap 'rm -f "${tmp}"' EXIT INT TERM
  cat <<EOF > "${tmp}"
{
  "entries": [
    {
      "path": "${escaped_repo}"
    }
  ]
}
EOF
  mv "${tmp}" "${PLUGINS_JSON}"
  trap - EXIT INT TERM
fi

echo "Registered ${REPO_DIR} in ${PLUGINS_JSON}."
echo "Antigravity will pick up all plugins automatically on the next turn."

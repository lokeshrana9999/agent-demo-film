#!/usr/bin/env bash
# Runs one real take: every user turn in a script file through `claude -p`, as one session
# resumed turn by turn, and saves the raw stream-json of each turn.
#
#   bash run_take.sh <script.txt> <out-dir> [--plugin-dir DIR] [--model ID] [--allow "Skill Read"]
#
#   script.txt  user turns separated by lines that are exactly ---
#   out-dir     a new folder (the script refuses to overwrite an existing one)
#   --plugin-dir  load this plugin for the take; leave it out for a baseline take
#   --model       default claude-opus-5-5
#   --allow       tools to allow without prompting (default "Skill Read"); print mode denies
#                 anything not allowed, silently, so a denied Skill call means the skill never ran
#
# Each turn runs in an empty working directory (no CLAUDE.md, no project settings), with user
# settings skipped (--setting-sources project) and no MCP servers. stdin is closed on every
# call: claude -p reads stdin and would otherwise swallow the rest of the script.

set -euo pipefail

SCRIPT="${1:?usage: run_take.sh <script.txt> <out-dir> [--plugin-dir DIR] [--model ID] [--allow TOOLS]}"
OUT="${2:?usage: run_take.sh <script.txt> <out-dir> [--plugin-dir DIR] [--model ID] [--allow TOOLS]}"
shift 2
PLUGIN="" MODEL="claude-opus-5-5" ALLOW="Skill Read"
while [ $# -gt 0 ]; do
  case "$1" in
    --plugin-dir) PLUGIN="$2"; shift 2 ;;
    --model) MODEL="$2"; shift 2 ;;
    --allow) ALLOW="$2"; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 64 ;;
  esac
done

[ -e "$OUT" ] && { echo "refusing to overwrite $OUT" >&2; exit 1; }
SCRIPT="$(cd "$(dirname "$SCRIPT")" && pwd)/$(basename "$SCRIPT")"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
RUN="$(mktemp -d)"
SID="$(python -c 'import uuid; print(uuid.uuid4())')"

plugin_args=()
if [ -n "$PLUGIN" ]; then
  PLUGIN="$(cd "$PLUGIN" && pwd)"
  plugin_args=(--plugin-dir "$PLUGIN")
fi
read -r -a allow_args <<< "$ALLOW"
tools_csv="$(IFS=,; echo "${allow_args[*]}")"

{
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "model: $MODEL"
  echo "claude: $(claude --version)"
  echo "plugin: ${PLUGIN:-none (baseline)}"
  [ -n "$PLUGIN" ] && git -C "$PLUGIN" log -1 --format='plugin commit: %h %s' 2>/dev/null || true
  echo "session: $SID"
  echo "flags: -p ${PLUGIN:+--plugin-dir <plugin> }--tools $tools_csv --allowedTools $ALLOW --setting-sources project --strict-mcp-config --output-format stream-json --verbose"
} > "$OUT/meta.txt"

python - "$SCRIPT" > "$OUT/turns.txt" <<'PY'
import sys
turns = [t.strip() for t in open(sys.argv[1], encoding="utf-8").read().split("\n---\n")]
print("\0".join(t for t in turns if t), end="")
PY

cd "$RUN"
k=0
while IFS= read -r -d '' turn || [ -n "$turn" ]; do
  k=$((k + 1))
  if [ "$k" = 1 ]; then session=(--session-id "$SID"); else session=(--resume "$SID"); fi
  claude -p "$turn" "${session[@]}" \
    --model "$MODEL" \
    "${plugin_args[@]}" \
    --tools "$tools_csv" \
    --allowedTools "${allow_args[@]}" \
    --setting-sources project \
    --strict-mcp-config \
    --output-format stream-json --verbose \
    < /dev/null > "$OUT/turn-$k.jsonl"
  echo "turn $k done" >&2
done < "$OUT/turns.txt"

echo "take saved to $OUT ($k turns). Grade it with grade.py." >&2

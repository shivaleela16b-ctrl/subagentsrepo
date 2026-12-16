#!/usr/bin/env python3
import json
import re
import sys

data = json.load(sys.stdin)
cmd = data.get("tool_input", {}).get("command", "") or ""

# Matches `rm` as a standalone command word (optionally path-prefixed, e.g. /bin/rm),
# at the start of the command or after a separator/wrapper such as ; & | ( ` $( sudo xargs env etc.
pattern = re.compile(r"(?:^|[;&|(`\n{]|\$\(|\b(?:sudo|xargs|exec|command|env|nohup|time|then|do|else)\s)\s*(?:\S*/)?rm(?=\s|$|;|&|\|)")

if pattern.search(cmd):
    print(json.dumps({"decision": "block", "reason": "The `rm` shell command is blocked by policy. Ask the user for explicit confirmation or use a safer alternative."}))
    print("Blocked: `rm` is not allowed.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)

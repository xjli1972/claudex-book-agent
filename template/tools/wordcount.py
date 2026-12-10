"""Count prose words in chapters, excluding code blocks, tables, and display math."""
import re
import sys

total = 0
for path in sys.argv[1:]:
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("|") and not ln.startswith(":::")]
    words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.,%-]*", "\n".join(lines)))
    total += words
    print(f"words {words:6d}  {path}")
if len(sys.argv) > 2:
    print(f"words {total:6d}  total")

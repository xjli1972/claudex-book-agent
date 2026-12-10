"""Print a one-line summary of an archify finalize receipt (stdout JSON saved to a file)."""
import json
import sys

raw = open(sys.argv[1], encoding="utf-8").read()
try:
    d = json.loads(raw[raw.index("{"):])
except ValueError:
    print("FINALIZE OUTPUT NOT JSON:", raw[:800])
    sys.exit(1)
print(d.get("status"), d.get("gates"))
for diag in d.get("diagnostics", [])[:4]:
    print("  -", diag.get("code"), "|", diag.get("message", "")[:400])
rec = d.get("visualReviewRecommendation")
if rec:
    print("  review:", json.dumps(rec)[:600])
if d.get("status") != "pass":
    sys.exit(1)

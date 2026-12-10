"""Run every python code block in the given chapters and compare with the text block that follows it.

Usage: python3 -I tools/run_python_blocks.py book/ch12-metrics.md [more]
A python block followed directly (after one blank line) by a ```text block must print exactly that text.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BLOCK = re.compile(r"```python\n(.*?)```\n(?:\n```text\n(.*?)```)?", re.S)
failures = 0
for path in sys.argv[1:]:
    text = Path(path).read_text(encoding="utf-8")
    for n, m in enumerate(BLOCK.finditer(text), 1):
        code, expected = m.group(1), m.group(2)
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "block.py"
            script.write_text(code, encoding="utf-8")
            run = subprocess.run([sys.executable, "-I", str(script)], capture_output=True, text=True, timeout=120)
        if run.returncode != 0:
            failures += 1
            print(f"FAIL {path} block {n}: exit {run.returncode}\n{run.stderr[-800:]}")
        elif expected is not None and run.stdout.strip() != expected.strip():
            failures += 1
            print(f"MISMATCH {path} block {n}:\n--- expected\n{expected}--- got\n{run.stdout}")
        else:
            print(f"ok {path} block {n}" + ("" if expected is not None else " (no expected output)"))
sys.exit(1 if failures else 0)

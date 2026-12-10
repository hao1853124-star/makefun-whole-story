#!/usr/bin/env python3
"""One Line, One Whole Story entry: emit the tiny story.

Reads entry.txt beside this script, validates it against the bounty gate
(one line, 1-240 chars, one sentence, clean UTF-8), and writes it to
/output/entry.txt.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.txt"
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"
LIMIT = 240


def load() -> str:
    raw = SRC.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("entry.txt must not start with a UTF-8 BOM")
    if raw.endswith((b"\n", b"\r")):
        raise SystemExit("entry.txt must not end with a newline")
    if b"\t" in raw:
        raise SystemExit("entry.txt must not contain tabs")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise SystemExit("entry.txt is not valid UTF-8")


def validate(line: str) -> list[str]:
    bad = []
    if "\n" in line or "\r" in line:
        bad.append("must be a single line")
    if not line.strip():
        bad.append("must not be only whitespace")
    if line != line.strip():
        bad.append("must not have leading or trailing whitespace")
    if "  " in line:
        bad.append("must not contain double spaces")
    if not line.endswith((".", "!", "?", '"')):
        bad.append("must end with terminal punctuation")
    if any(ch in ".!?" for ch in line[:-1]):
        bad.append("must be a single sentence")
    if not 1 <= len(line) <= LIMIT:
        bad.append(f"must be 1-{LIMIT} chars, got {len(line)}")
    return bad


def main() -> int:
    line = load()
    problems = validate(line)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(line, encoding="utf-8")
    print(f"OK: {len(line)} chars -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

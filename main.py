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
BYTE_LIMIT = 480
WORD_FLOOR = 5


def load() -> str:
    raw = SRC.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("entry.txt must not start with a UTF-8 BOM")
    if raw.endswith((b"\n", b"\r")):
        raise SystemExit("entry.txt must not end with a newline")
    if b"\t" in raw:
        raise SystemExit("entry.txt must not contain tabs")
    if len(raw) > BYTE_LIMIT:
        raise SystemExit(f"entry.txt is {len(raw)} bytes, over the {BYTE_LIMIT} cap")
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
    words = line.split()
    if len(words) < WORD_FLOOR:
        bad.append(f"entry needs at least {WORD_FLOOR} words, got {len(words)}")
    if any(a == b == c for a, b, c in zip(words, words[1:], words[2:])):
        bad.append("must not repeat the same word three times in a row")
    return bad


def main() -> int:
    line = load()
    problems = validate(line)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(line, encoding="utf-8")
    if OUT.read_bytes() != SRC.read_bytes():
        raise SystemExit("round-trip check failed: output bytes differ")
    print(f"OK: {len(line)} chars, {len(line.split())} words -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

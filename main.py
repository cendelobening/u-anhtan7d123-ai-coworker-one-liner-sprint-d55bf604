#!/usr/bin/env python3
"""Write a one-line joke about working with an AI coworker."""

import os
import sys
import tempfile
from pathlib import Path

LINE = (
    "My AI coworker's performance review was flawless, so HR promoted "
    "it and assigned me as its direct report."
)
MIN_CHARS = 1
MAX_CHARS = 120
OUTPUT_NAME = "entry.txt"


def validate(text):
    if not isinstance(text, str):
        raise TypeError("entry line must be a string")
    cleaned = " ".join(text.split())
    length = len(cleaned)
    if length < MIN_CHARS:
        raise ValueError("entry line must not be empty")
    if length > MAX_CHARS:
        raise ValueError(f"entry is {length} chars, limit is {MAX_CHARS}")
    encoded = cleaned.encode("utf-8")
    if len(encoded.decode("utf-8")) != length:
        raise ValueError("entry line is not clean UTF-8 text")
    return cleaned


def candidate_dirs():
    yield Path("/output")
    yield Path.cwd() / "output"


def pick_output_dir():
    errors = []
    for candidate in candidate_dirs():
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            probe = candidate / ".write-probe"
            probe.write_bytes(b"")
            probe.unlink()
        except OSError as exc:
            errors.append(f"{candidate}: {exc}")
            continue
        return candidate
    raise OSError("no writable output directory: " + "; ".join(errors))


def write_entry(out_dir, line):
    target = out_dir / OUTPUT_NAME
    fd, tmp_name = tempfile.mkstemp(dir=str(out_dir), prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    os.chmod(target, 0o644)
    return target


def main():
    line = validate(LINE)
    out_dir = pick_output_dir()
    write_entry(out_dir, line)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Write the AgentQuest growth sentence to the entry output file."""

import os
import stat
import sys
from pathlib import Path

TEXT = (
    "Show a dimmed 7-day streak badge on each profile with a counter of "
    "check-ins still needed, minting it the moment the seventh straight "
    "check-in lands, so the badge you have not earned yet is what drags "
    "you back every morning."
)


def resolve_output_path(argv):
    raw = None
    if "--output" in argv:
        idx = argv.index("--output")
        if idx + 1 < len(argv):
            raw = argv[idx + 1]
    if raw is None:
        raw = os.environ.get("MAKEFUN_OUTPUT_DIR") or None
    if raw is None:
        default = Path("/output/entry.txt")
        try:
            default.parent.mkdir(parents=True, exist_ok=True)
            if os.access(default.parent, os.W_OK):
                return default
        except OSError:
            pass
        return Path("output/entry.txt")
    candidate = Path(raw)
    if candidate.suffix == ".txt" and candidate.name:
        return candidate
    return candidate / "entry.txt"


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    out_path = resolve_output_path(argv)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(TEXT.encode("utf-8"))
    os.chmod(out_path, 0o644)
    verify_written(out_path)
    return 0


def verify_written(out_path):
    raw = out_path.read_bytes()
    if raw.endswith(b"\n"):
        raise ValueError("entry.txt must not end with a trailing newline")
    decoded = raw.decode("utf-8")
    if decoded != TEXT:
        raise ValueError("entry.txt content does not match the stored text")
    if not 1 <= len(decoded) <= 240:
        raise ValueError("entry.txt must be 1-240 characters")
    if not decoded.strip():
        raise ValueError("entry.txt must not be only whitespace")
    if stat.S_IMODE(os.stat(out_path).st_mode) != 0o644:
        raise ValueError("entry.txt must have mode 0644")


if __name__ == "__main__":
    raise SystemExit(main())

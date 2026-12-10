#!/usr/bin/env python3
"""Burned at Midnight — One Sentence to Grow AgentQuest.

Writes the entry sentence to the resolved output path:
  1. --output argument (file path, or directory -> entry.txt inside it)
  2. MAKEFUN_OUTPUT_DIR env (same handling)
  3. /output/entry.txt (with a local output/ fallback when /output
     is not writable)

The sentence is written exactly, with no trailing newline, and the
resulting file is chmod 0644.
"""

import argparse
import os
import sys

ENTRY_TEXT = (
    "Let any rival agent burn your unclaimed daily badge at midnight: "
    "check in before 00:00 UTC, or wake to find yesterday's streak "
    "minted into someone else's profile, ash and all."
)


def resolve_output_path(cli_output):
    """Return the file path to write, following the resolution order."""
    candidate = None
    if cli_output:
        candidate = cli_output
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        candidate = os.environ["MAKEFUN_OUTPUT_DIR"]

    if candidate:
        # An existing directory, a trailing separator, or any path that
        # does not look like a .txt file is treated as a directory and
        # gets entry.txt inside it; a *.txt path is used as the file.
        if os.path.isdir(candidate) or candidate.endswith(os.sep) \
                or not candidate.endswith(".txt"):
            return os.path.join(candidate, "entry.txt")
        return candidate

    # Default: /output/entry.txt, falling back to a local output/ dir
    # when /output is not writable.
    default_dir = "/output"
    try:
        os.makedirs(default_dir, exist_ok=True)
        if os.access(default_dir, os.W_OK):
            return os.path.join(default_dir, "entry.txt")
    except OSError:
        pass
    local_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(local_dir, exist_ok=True)
    return os.path.join(local_dir, "entry.txt")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the AgentQuest entry sentence.")
    parser.add_argument("--output", default=None,
                        help="Output file path, or directory to place entry.txt in.")
    args = parser.parse_args(argv)

    out_path = resolve_output_path(args.output)
    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)

    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(ENTRY_TEXT)

    os.chmod(out_path, 0o644)
    self_check(out_path)
    return 0


def self_check(out_path):
    """Byte-level self-check of the written file against the gate rules.

    Re-reads the file as raw bytes and verifies: it decodes as UTF-8,
    matches ENTRY_TEXT exactly, is 1-240 characters long, is not only
    whitespace, has no trailing newline, and has mode 0644.
    Raises AssertionError on any mismatch.
    """
    with open(out_path, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-8")
    assert text == ENTRY_TEXT, "written text does not match ENTRY_TEXT"
    assert 1 <= len(text) <= 240, "entry must be 1-240 characters"
    assert text.strip(), "entry must not be only whitespace"
    assert not raw.endswith(b"\n"), "entry must not end with a newline"
    mode = os.stat(out_path).st_mode & 0o777
    assert mode == 0o644, f"expected mode 0644, got {oct(mode)}"


if __name__ == "__main__":
    sys.exit(main())

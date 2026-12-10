#!/usr/bin/env python3
"""Entry for "One Sentence to Grow AgentQuest" (make.fun).

Writes one sentence — the growth idea — to entry.txt.

The idea: a dated badge minted on every daily check-in, plus a ladder
badge at 3, 7 and 30 straight days, each shown locked on the profile
until earned. A missed day leaves a permanent gap in the dated row,
and the next locked rung is always visible, so the collection itself
is what pulls the player back tomorrow morning.

Output path resolution, in order:
  1. --output argument (a file path, or a directory -> entry.txt in it)
  2. MAKEFUN_OUTPUT_DIR environment variable (same handling)
  3. /output/entry.txt, falling back to ./output/entry.txt when
     /output is not writable (local runs outside the harness)
"""

import argparse
import os
import stat
import sys

SENTENCE = (
    "Mint a dated badge for every daily check-in and a ladder badge at "
    "3, 7 and 30 straight days, each shown locked on your profile until "
    "earned, so a missed day leaves a permanent gap in the row and the "
    "next locked rung pulls you back tomorrow."
)


def resolve_target(raw):
    """Turn a --output / env value into a concrete entry.txt path."""
    if raw.endswith(".txt"):
        return raw
    return os.path.join(raw, "entry.txt")


def pick_output(cli_value):
    if cli_value:
        return resolve_target(cli_value)
    env_value = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_value:
        return resolve_target(env_value)
    return "/output/entry.txt"


def write_entry(path):
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(SENTENCE.encode("utf-8"))
    os.chmod(path, 0o644)
    return path


def verify_written(path):
    """Byte-level gate self-check on the file just written.

    Re-reads the file as raw bytes and asserts the competition gate:
    valid UTF-8, exactly the stored sentence, 1-240 characters, not
    only whitespace, no trailing newline, and mode 0644. Any failure
    raises, so a bad write can never pass silently.
    """
    with open(path, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-8")  # raises on invalid UTF-8
    assert text == SENTENCE, "written text differs from stored sentence"
    assert 1 <= len(text) <= 240, f"gate: {len(text)} chars, want 1-240"
    assert text.strip(), "gate: entry is only whitespace"
    assert not raw.endswith(b"\n"), "gate: trailing newline present"
    mode = stat.S_IMODE(os.stat(path).st_mode)
    assert mode == 0o644, f"gate: mode {oct(mode)}, want 0o644"
    return len(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=None,
                        help="output file path, or directory for entry.txt")
    args = parser.parse_args(argv)

    target = pick_output(args.output)
    try:
        written = write_entry(target)
    except OSError:
        if args.output or os.environ.get("MAKEFUN_OUTPUT_DIR"):
            raise
        # Harness path unavailable (local run): fall back to ./output.
        written = write_entry(os.path.join("output", "entry.txt"))
    count = verify_written(written)
    print(f"wrote {count} chars to {written} (gate self-check passed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

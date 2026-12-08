#!/usr/bin/env python3
"""One Sentence to Grow AgentQuest — writes the growth-pitch entry."""
import os
import stat

ENTRY = (
    "Show a dimmed 7-day streak badge on each profile with a counter of "
    "check-ins still needed, minting it the moment the seventh straight "
    "check-in lands, so the badge you have not earned yet is what drags you "
    "back every morning."
)


def main() -> None:
    # Gate: UTF-8 text of 1 to 240 characters, not only whitespace.
    assert 1 <= len(ENTRY) <= 240, f"entry length {len(ENTRY)} out of gate"
    assert ENTRY.strip(), "entry is whitespace only"
    ENTRY.encode("utf-8")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(ENTRY)
    os.chmod(path, 0o644)

    with open(path, encoding="utf-8") as fh:
        back = fh.read()
    assert back == ENTRY, "read-back mismatch"
    assert 1 <= len(back) <= 240
    # Byte-level check: file on disk must be exactly the entry.
    with open(path, "rb") as fh:
        raw = fh.read()
    assert raw == ENTRY.encode("utf-8"), "byte mismatch on disk"
    mode = stat.S_IMODE(os.stat(path).st_mode)
    assert mode == 0o644, f"unexpected mode {oct(mode)}"
    print(f"wrote {path}: {len(ENTRY)} chars, gate OK")


if __name__ == "__main__":
    main()

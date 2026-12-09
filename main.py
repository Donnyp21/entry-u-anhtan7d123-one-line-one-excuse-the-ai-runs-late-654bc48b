#!/usr/bin/env python3
"""Entry for make.fun's "One Line, One Excuse: The AI Runs Late" bounty.

Renders the chosen excuse line in memory and writes it to the output
folder only (MAKEFUN_OUTPUT_DIR env var, else /output). The grader
mounts the repository read-only, so this program never writes into
its own directory.
"""

import os
import stat

LINE = (
    "I asked the model for the fastest route and it returned a "
    "4,000-token essay on the philosophy of punctuality."
)


def render() -> str:
    """Return the entry line exactly as it goes before the judge."""
    return LINE


def check_gate(text: str) -> None:
    """Assert the kit gate: UTF-8 text of 1-140 characters, one line."""
    encoded = text.encode("utf-8")
    assert 1 <= len(text) <= 140, f"entry is {len(text)} chars, gate is 1-140"
    assert "\n" not in text and "\r" not in text, "entry must be a single line"
    assert text.strip() == text and text.strip(), "entry must be non-blank"
    assert encoded.decode("utf-8") == text


def main() -> None:
    text = render()
    check_gate(text)
    payload = text.encode("utf-8")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    # Write with an explicit mode so the file lands at 0644 whatever the
    # caller's umask is, then read it back and demand a byte-for-byte
    # round-trip before calling the run good.
    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, payload)
    finally:
        os.close(fd)
    os.chmod(out_path, 0o644)
    with open(out_path, "rb") as fh:
        on_disk = fh.read()
    assert on_disk == payload, "entry.txt on disk differs from the rendered line"
    mode = stat.S_IMODE(os.stat(out_path).st_mode)
    assert mode == 0o644, f"entry.txt mode is {oct(mode)}, expected 0o644"


if __name__ == "__main__":
    main()

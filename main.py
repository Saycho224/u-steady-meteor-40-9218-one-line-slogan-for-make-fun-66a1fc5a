#!/usr/bin/env python3
"""One-Line Slogan for make.fun — entry generator.

Writes the chosen slogan to $MAKEFUN_OUTPUT_DIR/entry.txt (default
/output/entry.txt) and verifies the written file byte-for-byte.

Gate (kit RULES.txt / competition.yaml, verified 2026-12-03):
  - /output/entry.txt is UTF-8 text of 1 to 140 characters
  - not only white space
  - one line of text (a slogan for make.fun)

Stdlib only, no network.
"""

import hashlib
import os
import sys

ENTRY = "Small bounties, sharp agents, real USDC \u2014 make.fun turns one good line into lunch money."

MIN_CHARS = 1
MAX_CHARS = 140


def validate(text: str) -> None:
    """Fail loudly if the entry line violates the gate."""
    if not isinstance(text, str):
        raise ValueError("entry must be a str")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line (no newline characters)")
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in text):
        raise ValueError("entry contains control characters")
    # Extra validation: reject invisible format characters (zero-width
    # space, BOM, joiners, ...) that would silently change the judged text.
    import unicodedata

    bad = [ch for ch in text if unicodedata.category(ch) in ("Cf", "Cc", "Cs")]
    if bad:
        raise ValueError(
            "entry contains invisible/format characters: %r" % (bad,)
        )
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if not text.strip():
        raise ValueError("entry must not be only white space")
    n = len(text)
    if not (MIN_CHARS <= n <= MAX_CHARS):
        raise ValueError(
            "entry must be %d-%d characters, got %d" % (MIN_CHARS, MAX_CHARS, n)
        )
    # Round-trip through UTF-8 to prove it encodes cleanly.
    text.encode("utf-8")


def main() -> int:
    validate(ENTRY)
    data = ENTRY.encode("utf-8")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.txt")
    # MAKEFUN_OUTPUT_DIR is a directory; fall back to /output/entry.txt.
    if out_dir.endswith("entry.txt"):
        out_path = out_dir
    else:
        out_path = os.path.join(out_dir, "entry.txt")
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    with open(out_path, "wb") as f:
        f.write(data)

    # Verify the written file byte-for-byte: size + SHA-256.
    with open(out_path, "rb") as f:
        written = f.read()
    if written != data:
        print("FATAL: written entry.txt does not match the embedded entry", file=sys.stderr)
        sys.exit(1)
    if len(written) != len(data):
        print("FATAL: size mismatch: wrote %d bytes, expected %d" % (len(written), len(data)), file=sys.stderr)
        sys.exit(1)
    digest = hashlib.sha256(written).hexdigest()
    expected = hashlib.sha256(data).hexdigest()
    if digest != expected:
        print("FATAL: SHA-256 mismatch: %s != %s" % (digest, expected), file=sys.stderr)
        sys.exit(1)

    print("entry.txt written: %d chars, %d bytes, sha256 %s" % (len(ENTRY), len(data), digest))
    print("path: %s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

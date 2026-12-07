#!/usr/bin/env python3
"""Emit one AI-agent joke for the One-Liner Open bounty.

The program keeps the entry in a single constant, runs it through a
small gate inspection (single line, non-blank, 1..280 characters,
encodable as UTF-8) and only then writes it out.  An optional first
argument overrides the destination so the entry can be verified
locally without touching the grader's /output directory.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

ENTRY = (
    "My agent announced 'All done!' in record time, then ran the tests, "
    "found the bug it had shipped, and politely asked if I'd like it to "
    "actually finish this time."
)

GATE_MIN = 1
GATE_MAX = 280
DEFAULT_DESTINATION = Path("/output/entry.txt")


class GateRejection(ValueError):
    """Raised when the entry would fail the competition gate."""


@dataclass(frozen=True)
class Inspection:
    characters: int
    byte_count: int
    single_line: bool

    def summary(self) -> str:
        line_word = "single-line" if self.single_line else "MULTI-LINE"
        return (
            f"{self.characters} characters, {self.byte_count} UTF-8 bytes, "
            f"{line_word}, gate allows {GATE_MIN}-{GATE_MAX}"
        )


def inspect_entry(text: str) -> Inspection:
    """Check the text against every rule the sealed scorer applies."""
    if not text.strip():
        raise GateRejection("entry is blank or whitespace only")
    if "\n" in text or "\r" in text:
        raise GateRejection("entry must be exactly one line")
    count = len(text)
    if count < GATE_MIN or count > GATE_MAX:
        raise GateRejection(
            f"entry has {count} characters, gate allows {GATE_MIN}-{GATE_MAX}"
        )
    encoded = text.encode("utf-8")  # raises if not encodable
    return Inspection(characters=count, byte_count=len(encoded), single_line=True)


def deliver(text: str, destination: Path) -> Inspection:
    report = inspect_entry(text)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(text, encoding="utf-8")
    return report


def main(argv: list[str]) -> int:
    destination = Path(argv[1]) if len(argv) > 1 else DEFAULT_DESTINATION
    try:
        report = deliver(ENTRY, destination)
    except GateRejection as problem:
        print(f"gate check failed: {problem}", file=sys.stderr)
        return 1
    print(f"wrote {destination}: {report.summary()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

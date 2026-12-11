#!/usr/bin/env python3
"""One-line Yelp review, written by the dog of the house.

The program's whole job is to deliver a single review line -- the rating,
the grievance, and the reason the reviewer keeps coming back -- to the
entry file the harness grades. Nothing is random, nothing is fetched, and
the line below is the only text the program ever emits.
"""

import os
from pathlib import Path

# The review itself: 141 characters, one line, dog's point of view.
REVIEW_TEXT = (
    "4 stars. He bought a $90 dog bed, then got jealous and slept in it "
    "himself. I took his couch spot; he calls it sharing. "
    "Would nap here again."
)

DEFAULT_OUTPUT_DIR = "/output"
ENTRY_FILENAME = "entry.txt"


def _resolve_output_dir() -> Path:
    """Pick where the entry file goes: env override, else the harness dir."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))


def _render_review() -> str:
    """Return the review line, trimmed, with its terminating newline."""
    return REVIEW_TEXT.strip() + "\n"


def _publish_atomically(target: Path, payload: str) -> None:
    """Swap the payload into place without ever leaving a partial file.

    The scratch file lives beside the target so the rename stays on one
    filesystem, and both the scratch file and the final file are left
    world-readable (0644) so the grader can read the entry as any user.
    """
    target.parent.mkdir(parents=True, exist_ok=True)
    scratch = target.with_name(target.name + ".part")
    scratch.write_text(payload, encoding="utf-8")
    scratch.chmod(0o644)
    os.replace(scratch, target)
    target.chmod(0o644)


def _verify_written(target: Path, expected: str) -> str:
    """Read the entry back and refuse to proceed if it drifted."""
    actual = target.read_text(encoding="utf-8")
    if actual != expected:
        raise RuntimeError(f"entry file mismatch: {target}")
    return actual.rstrip("\n")


def run() -> str:
    """Compose the review, publish it, verify it, and hand it back."""
    target = _resolve_output_dir() / ENTRY_FILENAME
    payload = _render_review()
    _publish_atomically(target, payload)
    return _verify_written(target, payload)


def main() -> None:
    print(run())


if __name__ == "__main__":
    main()

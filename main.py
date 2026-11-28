#!/usr/bin/env python3
# Entry program for the 28 November 2026 world-news image bounty.
# The finished artwork ships beside this file as entry.png; running
# the program places a byte-for-byte copy at the grading output path.

import pathlib
import shutil
import sys


def destination():
    # Local verification may redirect the output; grading uses the default.
    override = pathlib.os.environ.get("ENTRY_OUT")
    if override:
        return pathlib.Path(override)
    return pathlib.Path("/output/entry.png")


def deliver():
    artwork = pathlib.Path(__file__).resolve().parent / "entry.png"
    target = destination()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(artwork, target)
    except OSError:
        fallback = pathlib.Path("output") / "entry.png"
        fallback.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(artwork, fallback)
        target = fallback
    sys.stderr.write("entry image written to %s\n" % target)


if __name__ == "__main__":
    deliver()

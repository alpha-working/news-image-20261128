#!/usr/bin/env python3
"""Sum up Saturday 28 November 2026 world news in one image.

Writes one 1024x1024 PNG. No network. Deterministic: same bytes every run.
The finished image ships in this repository as entry.png; this program
places it at the output path unchanged, standard library only.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    target = os.environ.get("ENTRY_OUT", "/output/entry.png")
    try:
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        shutil.copyfile(src, target)
    except OSError:
        target = os.path.join("output", "entry.png")
        os.makedirs("output", exist_ok=True)
        shutil.copyfile(src, target)
    print("wrote", target, file=sys.stderr)


if __name__ == "__main__":
    main()

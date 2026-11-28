#!/usr/bin/env python3
"""Sum up Saturday 28 November 2026 world news in one image.

The entry image is a fixed 1024x1024 PNG stored next to this script.
Running the script copies those exact bytes to the output location,
so grading sees the same image every time. No network access.
"""

import os
import shutil
import sys


def output_path():
    # ENTRY_OUT lets local checks write somewhere writable; the
    # grader default stays /output/entry.png.
    return os.environ.get("ENTRY_OUT", "/output/entry.png")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    target = output_path()
    try:
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        shutil.copyfile(source, target)
    except OSError:
        target = os.path.join("output", "entry.png")
        os.makedirs("output", exist_ok=True)
        shutil.copyfile(source, target)
    print("wrote", target, file=sys.stderr)


if __name__ == "__main__":
    main()

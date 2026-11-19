"""build_page — assemble the CLI repo's static recorded-run page into site/.

Copies site-src/*.html into site/ and adds .nojekyll. The page shows the
committed recorded run — nothing is generated in the browser.

    python scripts/build_page.py
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "site-src"
SITE = ROOT / "site"


def main() -> int:
    if not SRC.exists():
        print(f"missing {SRC}", file=sys.stderr)
        return 1
    if SITE.exists():
        shutil.rmtree(SITE)
    shutil.copytree(SRC, SITE)
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    index = SITE / "index.html"
    if not index.exists():
        recorded = SITE / "recorded_run.html"
        if recorded.exists():
            recorded.rename(index)
    print(f"page at {SITE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

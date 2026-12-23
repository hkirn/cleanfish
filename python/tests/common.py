"""Makes app, library and vendored packages importable from the source tree."""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "third_party/python-dreame-client/src"),
                str(ROOT / "python/vendor")]

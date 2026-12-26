"""License texts of Cleanfish and the libraries in the package.

They are collected at build time, see tools/collect_licenses.py.
"""

from __future__ import annotations

import json
from pathlib import Path

from cleanfish import __version__

_ROOT = Path(__file__).resolve().parents[2]
# not /usr/share/licenses: Sailjail hides everything but the folder of the app
_OWN = _ROOT / "LICENSE"
_VENDOR = _ROOT / "python" / "vendor" / "LICENSES"


def _text(files: list[Path]) -> str:
    """Join license files.

    Args:
        files: Files in the order they are shown; with several ones each part
            starts with its file name.
    """
    texts = [(f.name, f.read_text(encoding="utf-8", errors="replace").strip()) for f in files]
    return "\n\n".join(t if len(texts) == 1 else f"── {name} ──\n\n{t}" for name, t in texts)


def all_licenses(folder: Path = _VENDOR) -> list[dict[str, str]]:
    """Return name, version, license, url and text of the app and every library.

    Args:
        folder: Folder with one subfolder per library.
    """
    own = {"name": "Cleanfish", "version": __version__, "license": "MIT", "url": "",
           "text": _text([_OWN] if _OWN.is_file() else [])}
    result = []
    for file in folder.glob("*/info.json"):
        info = json.loads(file.read_text(encoding="utf-8"))
        text = _text([file.parent / name for name in info.pop("files")])
        result.append({**info, "text": text})
    return [own, *sorted(result, key=lambda i: i["name"].lower())]

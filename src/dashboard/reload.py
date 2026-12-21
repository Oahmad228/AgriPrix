"""Drop the dashboard modules kept in memory when their files change (new deployment).

Streamlit Community Cloud updates the files without restarting Python: the pages are read
again at each visit, but imported modules (client.py, charts.py...) stay in their old version.
A new page calling a function added to client.py then fails until someone reboots the app.
"""

from __future__ import annotations

import sys
from pathlib import Path

PACKAGE = "src.dashboard."
_seen: dict[str, float] = {}


def _stamps(folder: Path) -> dict[str, float]:
    return {str(path): path.stat().st_mtime for path in folder.glob("*.py")}


def drop_stale_modules(folder: Path = Path(__file__).parent) -> bool:
    """Forget the imported dashboard modules if a file changed since the last call.

    The next imports read the files again. This module stays loaded: it holds the memory of
    the last call. Returns True when modules were dropped.
    """
    current = _stamps(folder)
    changed = bool(_seen) and current != _seen
    _seen.clear()
    _seen.update(current)
    if changed:
        for name in [n for n in sys.modules if n.startswith(PACKAGE) and n != __name__]:
            del sys.modules[name]
            # "from src.dashboard import charts" reads this attribute before importing.
            vars(sys.modules[PACKAGE[:-1]]).pop(name.removeprefix(PACKAGE), None)
    return changed

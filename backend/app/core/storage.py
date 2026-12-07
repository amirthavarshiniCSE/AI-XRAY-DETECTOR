"""Private file storage: <storage>/<user_id>/<report_id>/<fixed file name>.

Every path component is server-generated; user-supplied file names are never used.
Nothing here is served statically.
"""
import re
import secrets
import shutil
from datetime import datetime, timezone
from pathlib import Path

FILES = {"original": "original.png", "heatmap": "heatmap.png", "overlay": "overlay.png", "report": "report.pdf"}
_SAFE = re.compile(r"^[A-Za-z0-9-]+$")


def new_report_id() -> str:
    return f"RPT-{datetime.now(timezone.utc):%Y%m%d}-{secrets.token_hex(8)}"


class Storage:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _dir(self, *parts: str) -> Path:
        if not all(_SAFE.match(p) for p in parts):
            raise ValueError("Unsafe path component")
        path = self.root.joinpath(*parts).resolve()
        if self.root not in path.parents:
            raise ValueError("Path escapes storage root")
        return path

    def create_report_dir(self, user_id: str, report_id: str) -> Path:
        path = self._dir(user_id, report_id)
        path.mkdir(parents=True, exist_ok=False)
        return path

    def file(self, user_id: str, report_id: str, kind: str) -> Path:
        return self._dir(user_id, report_id) / FILES[kind]

    def delete_report(self, user_id: str, report_id: str) -> None:
        self._remove(self._dir(user_id, report_id))

    def delete_user(self, user_id: str) -> None:
        self._remove(self._dir(user_id))

    @staticmethod
    def _remove(path: Path) -> None:
        if path.exists():
            shutil.rmtree(path)  # errors propagate: never report data deleted when it is not

    def category_file(self, user_id: str, report_id: str, kind: str, index: int) -> Path:
        """Heatmaps generated on demand for one category (index in the model's label order)."""
        if kind not in ("heatmap", "overlay"):
            raise ValueError("Unknown image kind")
        return self._dir(user_id, report_id) / f"{kind}-{int(index)}.png"

"""Serve the built website from the API server, for single-service hosting.

Used only when WEB_DIR is set. During development Vite serves the website instead.
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse


def mount_website(app: FastAPI, web_dir: Path) -> None:
    """Add a catch-all route. Call this after the API routes are registered."""
    root = web_dir.resolve()
    index = root / "index.html"
    if not index.is_file():
        raise RuntimeError("WEB_DIR is set but contains no index.html. Build the frontend first.")

    @app.get("/{path:path}", include_in_schema=False)
    def website(path: str):
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404)  # never answer an API call with a web page
        target = (root / path).resolve()
        if target.is_relative_to(root) and target.is_file():
            return FileResponse(target)
        return FileResponse(index)  # page addresses such as /history are handled by React

"""Access log without patient data."""
import logging
import time

from fastapi import FastAPI, Request

log = logging.getLogger("chestvision")


def add_request_log(app: FastAPI) -> None:
    @app.middleware("http")
    async def request_log(request: Request, call_next):
        started = time.perf_counter()
        response = await call_next(request)
        route = request.scope.get("route")
        # Log the route template, not the URL: URLs contain patient and report IDs.
        log.info("%s %s %s %.0fms", request.method, getattr(route, "path", "(unmatched)"),
                 response.status_code, (time.perf_counter() - started) * 1000)
        return response

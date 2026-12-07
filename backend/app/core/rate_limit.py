"""In-memory failed-attempt throttle."""
import threading
import time


class LoginLimiter:
    """In-memory failed-login throttle (per process)."""

    def __init__(self, max_failures: int = 5, window_seconds: int = 300):
        self.max_failures, self.window = max_failures, window_seconds
        self._failures: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def _recent(self, key: str) -> list[float]:
        cutoff = time.monotonic() - self.window
        return [t for t in self._failures.get(key, []) if t > cutoff]

    def blocked(self, key: str) -> bool:
        with self._lock:
            return len(self._recent(key)) >= self.max_failures

    def record_failure(self, key: str) -> None:
        with self._lock:
            self._failures[key] = self._recent(key) + [time.monotonic()]

    def reset(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)

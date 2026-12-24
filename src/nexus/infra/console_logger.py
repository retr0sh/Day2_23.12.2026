import threading

from nexus.core.contracts import LogLevel


class ConsoleLogger:
    def __init__(self) -> None:
        self._lock = threading.Lock()

    def log(self, level: LogLevel, module: str, message: str) -> None:
        with self._lock:
            print(f"[{level.value}] [{module}] {message}")

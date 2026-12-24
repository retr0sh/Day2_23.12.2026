from __future__ import annotations

from datetime import datetime
from pathlib import Path
import threading

from nexus.core.contracts import LogLevel


class FileLogger:
    def __init__(self, file_path: str | Path) -> None:
        self._path = Path(file_path)
        if self._path.parent and not self._path.parent.exists():
            self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def log(self, level: LogLevel, module: str, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] [{level.value.strip()}] [{module}] {message}\n"
        with self._lock:
            with self._path.open("a", encoding="utf-8") as stream:
                stream.write(line)
                stream.flush()

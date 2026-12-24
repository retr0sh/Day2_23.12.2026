from __future__ import annotations

import threading

from nexus.core.contracts import ILogger, LogLevel


class CompositeLogger:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._loggers: list[ILogger] = []

    def add_logger(self, logger: ILogger) -> None:
        if not isinstance(logger, ILogger):
            raise TypeError(f"Объект {type(logger).__name__} не реализует контракт ILogger")
        with self._lock:
            self._loggers.append(logger)

    def log(self, level: LogLevel, module: str, message: str) -> None:
        with self._lock:
            loggers = list(self._loggers)
        for logger in loggers:
            logger.log(level, module, message)

from __future__ import annotations

import threading

from nexus.core.models import DeviceCommand
from nexus.core.result import Result


class MockCommandDispatcher:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._sent: list[DeviceCommand] = []

    def dispatch(self, command: DeviceCommand) -> Result[None]:
        if not command.command_name.strip():
            return Result.fail("Имя команды не может быть пустым")
        with self._lock:
            self._sent.append(command)
        return Result.ok(None)

    def sent_commands(self) -> list[DeviceCommand]:
        with self._lock:
            return list(self._sent)

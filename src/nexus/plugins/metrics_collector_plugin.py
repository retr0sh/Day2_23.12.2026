from __future__ import annotations

import threading

from nexus.core.contracts import IEventBus, ILogger, LogLevel
from nexus.core.models import DomainEvent


class MetricsCollectorPlugin:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._logger: ILogger | None = None
        self._registered_devices = 0
        self._telemetry_packets = 0
        self._min_temp: float | None = None
        self._max_temp: float | None = None

    @property
    def name(self) -> str:
        return "MetricsCollectorPlugin"

    def initialize(self, bus: IEventBus, logger: ILogger) -> None:
        self._logger = logger
        self._logger.log(LogLevel.INFO, self.name, "Инициализация сборщика статистики")
        bus.subscribe("device.registered", self._on_device_registered)
        bus.subscribe("telemetry.updated", self._on_telemetry_updated)

    def _on_device_registered(self, event: DomainEvent) -> None:
        with self._lock:
            self._registered_devices += 1

    def _on_telemetry_updated(self, event: DomainEvent) -> None:
        if ":" not in event.payload:
            return
        _, raw_temp = event.payload.split(":", maxsplit=1)
        try:
            temp = float(raw_temp)
        except ValueError:
            return
        with self._lock:
            self._telemetry_packets += 1
            if self._min_temp is None or temp < self._min_temp:
                self._min_temp = temp
            if self._max_temp is None or temp > self._max_temp:
                self._max_temp = temp

    def shutdown(self) -> None:
        with self._lock:
            if self._telemetry_packets == 0 or self._min_temp is None or self._max_temp is None:
                temp_range = "нет данных"
            else:
                temp_range = f"min={self._min_temp:.1f} C, max={self._max_temp:.1f} C"
            summary = (
                f"Сводка: зарегистрировано устройств={self._registered_devices}, "
                f"пакетов телеметрии={self._telemetry_packets}, "
                f"температура: {temp_range}"
            )
        if self._logger is not None:
            self._logger.log(LogLevel.INFO, self.name, summary)

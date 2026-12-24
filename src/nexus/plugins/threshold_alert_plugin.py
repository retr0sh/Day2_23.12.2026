from nexus.core.contracts import IEventBus, ILogger, LogLevel
from nexus.core.models import DomainEvent


class ThresholdAlertPlugin:
    def __init__(self, critical_temp: float) -> None:
        self._critical_temp = critical_temp
        self._logger: ILogger | None = None

    @property
    def name(self) -> str:
        return "ThresholdAlertPlugin"

    def initialize(self, bus: IEventBus, logger: ILogger) -> None:
        self._logger = logger
        self._logger.log(
            LogLevel.INFO,
            self.name,
            f"Инициализация модуля контроля температуры (порог: {self._critical_temp} C)",
        )
        bus.subscribe("telemetry.updated", self._on_telemetry_updated)

    def _on_telemetry_updated(self, event: DomainEvent) -> None:
        if ":" not in event.payload:
            return
        dev_id, raw_temp = event.payload.split(":", maxsplit=1)
        temp = float(raw_temp)
        if temp >= self._critical_temp and self._logger is not None:
            self._logger.log(
                LogLevel.WARN,
                self.name,
                f"ТРЕВОГА! Перегрев устройства {dev_id} ({temp:.1f} C)",
            )

    def shutdown(self) -> None:
        if self._logger is not None:
            self._logger.log(LogLevel.INFO, self.name, "Остановка плагина")

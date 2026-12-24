from collections.abc import Callable
from enum import Enum
from typing import Protocol, runtime_checkable

from nexus.core.models import Device, DeviceCommand, DomainEvent
from nexus.core.result import Result


class LogLevel(str, Enum):
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERR "

EventHandler = Callable[[DomainEvent], None]


@runtime_checkable
class ILogger(Protocol):
    def log(self, level: LogLevel, module: str, message: str) -> None:
        ...


@runtime_checkable
class IDeviceRepository(Protocol):
    def save(self, device: Device) -> Result[None]:
        ...

    def find_by_id(self, device_id: str) -> Result[Device]:
        ...

    def get_all(self) -> list[Device]:
        ...


@runtime_checkable
class IEventBus(Protocol):
    def subscribe(self, topic: str, handler: EventHandler) -> None:
        ...

    def publish(self, event: DomainEvent) -> None:
        ...


@runtime_checkable
class ICommandDispatcher(Protocol):
    def dispatch(self, command: DeviceCommand) -> Result[None]:
        ...


@runtime_checkable
class IPlugin(Protocol):
    @property
    def name(self) -> str:
        ...

    def initialize(self, bus: IEventBus, logger: ILogger) -> None:
        ...

    def shutdown(self) -> None:
        ...

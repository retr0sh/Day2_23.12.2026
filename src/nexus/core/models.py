from dataclasses import dataclass
from enum import Enum


class DeviceStatus(str, Enum):
    ONLINE = "online"
    WARNING = "warning"
    OFFLINE = "offline"


@dataclass
class Device:
    id: str
    name: str
    status: DeviceStatus = DeviceStatus.OFFLINE
    last_temperature: float = 0.0


@dataclass(frozen=True)
class TelemetryPacket:
    device_id: str
    temperature: float
    voltage: float
    timestamp_ms: int


@dataclass(frozen=True)
class DomainEvent:
    topic: str
    payload: str


@dataclass(frozen=True)
class DeviceCommand:
    device_id: str
    command_name: str
    issued_by: str

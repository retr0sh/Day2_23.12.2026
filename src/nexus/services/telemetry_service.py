from nexus.core.contracts import IDeviceRepository, IEventBus, ILogger, LogLevel
from nexus.core.models import Device, DeviceStatus, DomainEvent, TelemetryPacket
from nexus.core.result import Result


class TelemetryService:
    def __init__(
        self,
        repo: IDeviceRepository,
        bus: IEventBus,
        logger: ILogger,
    ) -> None:
        self._repo = repo
        self._bus = bus
        self._logger = logger

    def register_device(self, device_id: str, name: str) -> Result[None]:
        device = Device(
            id=device_id,
            name=name,
            status=DeviceStatus.ONLINE,
            last_temperature=20.0,
        )
        res = self._repo.save(device)
        if res.is_ok:
            self._logger.log(
                LogLevel.INFO,
                "TelemetryService",
                f"Зарегистрировано устройство: {device_id}",
            )
            self._bus.publish(DomainEvent(topic="device.registered", payload=device_id))
        return res

    def process_packet(self, packet: TelemetryPacket) -> Result[None]:
        if not (0.0 <= packet.voltage <= 48.0):
            self._logger.log(
                LogLevel.ERROR,
                "TelemetryService",
                f"Некорректное напряжение от {packet.device_id}: {packet.voltage}V",
            )
            return Result.fail("Напряжение вне допустимого диапазона")

        dev_res = self._repo.find_by_id(packet.device_id)
        if not dev_res.is_ok:
            return Result.fail(dev_res.error)

        device = dev_res.value
        device.last_temperature = packet.temperature
        device.status = (
            DeviceStatus.WARNING if packet.temperature > 75.0 else DeviceStatus.ONLINE
        )
        self._repo.save(device)

        payload = f"{packet.device_id}:{packet.temperature}"
        self._bus.publish(DomainEvent(topic="telemetry.updated", payload=payload))
        return Result.ok(None)

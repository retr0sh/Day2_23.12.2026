from __future__ import annotations

from nexus.core.contracts import ICommandDispatcher, IDeviceRepository, IEventBus, ILogger, LogLevel
from nexus.core.models import DeviceCommand, DeviceStatus, DomainEvent
from nexus.core.result import Result


class ControlService:
    def __init__(
        self,
        repo: IDeviceRepository,
        dispatcher: ICommandDispatcher,
        bus: IEventBus,
        logger: ILogger,
    ) -> None:
        self._repo = repo
        self._dispatcher = dispatcher
        self._bus = bus
        self._logger = logger

    def dispatch_command(self, command: DeviceCommand) -> Result[None]:
        if not command.command_name.strip():
            self._logger.log(LogLevel.ERROR, "ControlService", "Пустое имя команды")
            return Result.fail("Имя команды не может быть пустым")

        dev_res = self._repo.find_by_id(command.device_id)
        if not dev_res.is_ok:
            self._logger.log(
                LogLevel.ERROR,
                "ControlService",
                f"Команда {command.command_name} отклонена: {dev_res.error}",
            )
            return Result.fail(dev_res.error)

        device = dev_res.value
        if device.status == DeviceStatus.OFFLINE:
            message = f"Устройство '{device.id}' в статусе OFFLINE — команда отклонена"
            self._logger.log(LogLevel.WARN, "ControlService", message)
            return Result.fail(message)

        dispatch_res = self._dispatcher.dispatch(command)
        if not dispatch_res.is_ok:
            self._logger.log(
                LogLevel.ERROR,
                "ControlService",
                f"Ошибка отправки команды {command.command_name}: {dispatch_res.error}",
            )
            return dispatch_res

        self._logger.log(
            LogLevel.INFO,
            "ControlService",
            f"Команда {command.command_name} отправлена на {device.id} (инициатор: {command.issued_by})",
        )
        payload = f"{device.id}:{command.command_name}:{command.issued_by}"
        self._bus.publish(DomainEvent(topic="command.dispatched", payload=payload))
        return Result.ok(None)

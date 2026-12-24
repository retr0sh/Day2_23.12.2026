from pathlib import Path

from nexus.app.container import ServiceContainer
from nexus.core.contracts import (
    ICommandDispatcher,
    IDeviceRepository,
    IEventBus,
    ILogger,
)
from nexus.core.models import Device, DeviceCommand, DeviceStatus, TelemetryPacket
from nexus.infra.composite_logger import CompositeLogger
from nexus.infra.console_logger import ConsoleLogger
from nexus.infra.file_logger import FileLogger
from nexus.infra.memory_device_repo import InMemoryDeviceRepo
from nexus.infra.mock_command_dispatcher import MockCommandDispatcher
from nexus.infra.sync_event_bus import SyncEventBus
from nexus.plugins.metrics_collector_plugin import MetricsCollectorPlugin
from nexus.plugins.threshold_alert_plugin import ThresholdAlertPlugin
from nexus.services.control_service import ControlService
from nexus.services.telemetry_service import TelemetryService


def main() -> None:
    log_path = Path("nexus.log")

    container = ServiceContainer()

    composite_logger = CompositeLogger()
    composite_logger.add_logger(ConsoleLogger())
    composite_logger.add_logger(FileLogger(log_path))
    logger = container.register_singleton(ILogger, composite_logger)  # type: ignore[type-abstract]

    bus = container.register_singleton(IEventBus, SyncEventBus())  # type: ignore[type-abstract]
    repo = container.register_singleton(IDeviceRepository, InMemoryDeviceRepo())  # type: ignore[type-abstract]
    dispatcher = container.register_singleton(ICommandDispatcher, MockCommandDispatcher())  # type: ignore[type-abstract]

    telemetry = container.register_singleton(
        TelemetryService,
        TelemetryService(repo=repo, bus=bus, logger=logger),
    )
    control = container.register_singleton(
        ControlService,
        ControlService(repo=repo, dispatcher=dispatcher, bus=bus, logger=logger),
    )

    container.add_plugin(ThresholdAlertPlugin(critical_temp=80.0))
    container.add_plugin(MetricsCollectorPlugin())
    container.start_plugins()

    telemetry.register_device("SRV-01", "Главный вычислительный узел")
    telemetry.register_device("SRV-02", "Узел резервного охлаждения")
    telemetry.process_packet(TelemetryPacket("SRV-01", 45.2, 12.1, 1700000100))
    telemetry.process_packet(TelemetryPacket("SRV-01", 84.7, 12.0, 1700000200))

    control.dispatch_command(DeviceCommand("SRV-01", "COOLING_ON", "operator"))
    control.dispatch_command(DeviceCommand("SRV-01", "REBOOT", "operator"))
    control.dispatch_command(DeviceCommand("SRV-99", "REBOOT", "operator"))
    repo.save(Device(id="SRV-03", name="Сервер в обслуживании", status=DeviceStatus.OFFLINE))
    control.dispatch_command(DeviceCommand("SRV-03", "REBOOT", "operator"))

    container.stop_plugins()


if __name__ == "__main__":
    main()

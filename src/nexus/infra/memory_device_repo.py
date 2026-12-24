from copy import deepcopy
import threading

from nexus.core.models import Device
from nexus.core.result import Result


class InMemoryDeviceRepo:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._storage: dict[str, Device] = {}

    def save(self, device: Device) -> Result[None]:
        if not device.id.strip():
            return Result.fail("ID устройства не может быть пустым")
        with self._lock:
            self._storage[device.id] = deepcopy(device)
        return Result.ok(None)

    def find_by_id(self, device_id: str) -> Result[Device]:
        with self._lock:
            device = self._storage.get(device_id)
            if device is None:
                return Result.fail(f"Устройство '{device_id}' не найдено")
            return Result.ok(deepcopy(device))

    def get_all(self) -> list[Device]:
        with self._lock:
            return [deepcopy(dev) for dev in self._storage.values()]

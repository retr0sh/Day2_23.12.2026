from typing import Any, TypeVar

from nexus.core.contracts import IEventBus, ILogger, IPlugin

TInterface = TypeVar("TInterface")


class ServiceContainer:
    def __init__(self) -> None:
        self._services: dict[type[Any], Any] = {}
        self._plugins: list[IPlugin] = []

    def register_singleton(self, interface: type[TInterface], instance: TInterface) -> TInterface:
        if not isinstance(instance, interface):
            raise TypeError(
                f"Объект {type(instance).__name__} не реализует контракт {interface.__name__}"
            )
        self._services[interface] = instance
        return instance

    def resolve(self, interface: type[TInterface]) -> TInterface:
        if interface not in self._services:
            raise KeyError(f"Сервис {interface.__name__} не зарегистрирован в контейнере")
        return self._services[interface]  # type: ignore[no-any-return]

    def add_plugin(self, plugin: IPlugin) -> None:
        if not isinstance(plugin, IPlugin):
            raise TypeError(f"Объект {type(plugin).__name__} не реализует контракт IPlugin")
        self._plugins.append(plugin)

    def start_plugins(self) -> None:
        bus = self.resolve(IEventBus)  # type: ignore[type-abstract]
        logger = self.resolve(ILogger)  # type: ignore[type-abstract]
        for plugin in self._plugins:
            plugin.initialize(bus, logger)

    def stop_plugins(self) -> None:
        for plugin in reversed(self._plugins):
            plugin.shutdown()

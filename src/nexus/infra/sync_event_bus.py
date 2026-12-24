from collections import defaultdict
import threading

from nexus.core.contracts import EventHandler
from nexus.core.models import DomainEvent


class SyncEventBus:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._subscribers: dict[str, list[EventHandler]] = defaultdict(list)

    def subscribe(self, topic: str, handler: EventHandler) -> None:
        with self._lock:
            self._subscribers[topic].append(handler)

    def publish(self, event: DomainEvent) -> None:
        with self._lock:
            handlers_copy = list(self._subscribers.get(event.topic, []))
        for handler in handlers_copy:
            handler(event)

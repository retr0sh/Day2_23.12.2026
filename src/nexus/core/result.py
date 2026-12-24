from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class Result(Generic[T]):
    _value: T | None
    _error: str

    @classmethod
    def ok(cls, value: T) -> "Result[T]":
        return cls(_value=value, _error="")

    @classmethod
    def fail(cls, error: str) -> "Result[T]":
        return cls(_value=None, _error=error)

    @property
    def is_ok(self) -> bool:
        return self._error == ""

    @property
    def value(self) -> T:
        if not self.is_ok:
            raise ValueError(f"Попытка получить значение из ошибочного Result: {self._error}")
        return self._value  # type: ignore[return-value]

    @property
    def error(self) -> str:
        return self._error

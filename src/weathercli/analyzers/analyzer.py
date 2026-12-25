"""Модуль analyzers.analyzer: класс-анализатор показаний метеостанции с историей операций."""

from typing import Any, Callable, List

Data = List[Any]

class WeatherReport:
    """Класс-отчёт о погоде, хранящий данные и применяющий к ним преобразователи."""

    def __init__(self, data: List[Any]) -> None:
        self._data: List[Any] = list(data)      # текущие данные
        self._history: List[str] = []             # имена применённых операций

    def __call__(self, transformer: Callable) -> None:
        """Применяет преобразователь: мутирует текущий объект
        и добавляет имя преобразователя в _history."""
        self._data = list(transformer(self._data))
        name = getattr(transformer, '__name__', str(transformer))
        self._history.append(name)

    def __len__(self) -> int:
        """Количество значений в данных."""
        return len(self._data)

    def __str__(self) -> str:
        """Красивое представление: первые 5 значений."""
        preview = ", ".join(str(x) for x in self._data[:5])
        suffix = "..." if len(self._data) > 5 else ""
        return f"WeatherReport({preview}{suffix})"

    def history(self) -> list[str]:
        """Возвращает список имён применённых преобразователей."""
        return list(self._history)
    @property
    def data(self) -> List[Any]:
        '''Возвращает копию списка данных (для доступа снаружи).'''
        return list(self._data)

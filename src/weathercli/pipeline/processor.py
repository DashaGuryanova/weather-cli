"""Класс-конвейер WeatherPipeline (Задание 4 ЛР 8)."""

from typing import Any, Callable, List

Data = List[Any]


class WeatherPipeline:
    """Класс-конвейер, применяющий список преобразователей к данным последовательно."""

    def __init__(self, transformers: List[Callable]) -> None:
        self._transformers = list(transformers)

    def process(self, data: Data, verbose: bool = False,
                logger: Callable[[str, int], None] | None = None) -> Data:
        """Применяет все преобразователи последовательно (слева направо).

        verbose=True — печатает имя и результат каждого шага.
        logger — необязательный колбэк (имя_шага, объём_после_шага):
        через него CLI пишет журнал, не дублируя логику обработки.
        """
        current = list(data)
        for t in self._transformers:
            current = t(current)
            name = getattr(t, "__name__", str(t))
            if verbose:
                print(f"[PIPE] {name} -> {current}")
            if logger is not None:
                logger(name, len(current))
        if verbose:
            print(f"[FINAL] Итоговый результат: {len(current)} значений")
        return current

    def __len__(self) -> int:
        """Количество преобразователей в конвейере."""
        return len(self._transformers)

    def __iter__(self):
        """Итерация по преобразователям (возвращает сами преобразователи)."""
        return iter(self._transformers)

   

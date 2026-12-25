"""Модуль factories.transformers: фабрики-замыкания для обработки метеоданных (фильтрация, конвертация, нормализация)."""

from typing import Callable
Transformer = Callable[[list[float]], list[float]]
def create_celsius_to_fahrenheit() -> Transformer:
    """Возвращает конвертер Цельсия в Фаренгейт (F = C * 9/5 + 32)."""
    def transform(temperatures: list[float]) -> list[float]:
        return [t * 9 / 5 + 32 for t in temperatures]

    transform.__name__ = "celsius_to_fahrenheit"
    return transform


def create_rainfall_filter(min_mm: float) -> Transformer:
    """Возвращает фильтр: оставляет осадки не менее min_mm мм."""
    def transform(rainfall: list[float]) -> list[float]:
        return [r for r in rainfall if r >= min_mm]

    transform.__name__ = f"rainfall_filter(min_mm={min_mm})"
    return transform


def create_pressure_normalizer(reference: float) -> Transformer:
    """Возвращает нормализатор давления: из каждого значения вычитается reference."""
    def transform(pressures: list[float]) -> list[float]:
        return [p - reference for p in pressures]

    transform.__name__ = f"pressure_normalizer(reference={reference})"
    return transform


def create_pipeline(transformers: list[Transformer]) -> Transformer:
    """Возвращает функцию, применяющую преобразователи последовательно слева направо."""
    def transform(data: list[float]) -> list[float]:
        result: list[float] = list(data)
        for t in transformers:
            result = t(result)
        return result

    transform.__name__ = "pipeline"
    return transform

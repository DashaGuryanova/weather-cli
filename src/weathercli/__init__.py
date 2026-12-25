"""weathercli — пакет для обработки показаний метеостанции.

Основа на ЛР 8, вариант Closure_4 (метеостанция).

Публичный интерфейс:
    - WeatherReport    — класс-анализатор показаний с историей операций;
    - WeatherPipeline  — класс-конвейер для последовательной фильтрации.
"""

__version__ = "1.0.0"

from .analyzers.analyzer import WeatherReport
from .pipeline.processor import WeatherPipeline

__all__ = ["WeatherReport", "WeatherPipeline", "__version__"]

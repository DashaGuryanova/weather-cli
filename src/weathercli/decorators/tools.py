"""Модуль decorators.tools: декораторы log_calls, count_calls и retry для метеорологических функций."""

import functools
from typing import Any, Callable
def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор: логирует имя, аргументы и результат каждого вызова."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"[LOG] Вызов '{func.__name__}' с аргументами {args}, {kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result}")
        return result

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Считает вызовы функции; счётчик доступен через атрибут call_count."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0  # type: int — задаётся вне wrapper, чтобы не сбрасываться
    return wrapper


def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Декоратор с параметром: повторяет вызов до times раз при исключении.

    Тройная вложенность: retry(times) -> decorator(func) -> wrapper(*args).
    Если все попытки провалились — пробрасывается последнее исключение.
    """
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
                    print(f"[RETRY] попытка {attempt}/{times} для "
                          f"'{func.__name__}' не удалась: {exc}")
            raise last_exception

        return wrapper

    return decorator

"""weather-cli — консольная утилита для обработки показаний метеостанции.

Лабораторная работа № 10 на основе ЛР 8 (вариант Closure_4).
Точка входа: python main.py -i data/input.txt --mode process --min-rainfall 2.0
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Callable

SRC = Path(__file__).resolve().parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from weathercli import __version__                     # noqa: E402
from weathercli.analyzers import WeatherReport         # noqa: E402
from weathercli.factories import (                     # noqa: E402
    create_celsius_to_fahrenheit,
    create_pressure_normalizer,
    create_rainfall_filter,
)
from weathercli.pipeline import WeatherPipeline        # noqa: E402

LOG_PATH = Path("data") / "app.log"

EXIT_OK = 0
EXIT_INPUT_ERROR = 1
EXIT_WRITE_ERROR = 2
EXIT_FORMAT_ERROR = 3

EXAMPLES = """примеры запуска:
  python main.py -i data/input.txt -o data/output.txt --mode process --min-rainfall 2.0
  python main.py -i data/input.txt --mode process --to-fahrenheit --reference 1013.0 -v
  python main.py -i data/input.txt --mode analyze --min-rainfall 2.0
  python main.py -i data/input.txt --mode stats
"""


def write_log(level: str, message: str) -> None:
    """Дописывает строку журнала в data/app.log: [дата] [уровень] сообщение."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(f"[{stamp}] [{level}] {message}\n")
    except OSError as exc:
        print(f"Предупреждение: журнал недоступен ({exc})")


def log_step(name: str, size_after: int) -> None:
    """Логирует один шаг конвейера: имя преобразователя и объём после него."""
    write_log("INFO", f"Применён {name}: осталось {size_after} значений")


def collect_transformers(args: argparse.Namespace) -> list[Callable]:
    """Собирает преобразователи из заданных аргументов CLI (фабрики Задания 1 ЛР 8).

    Если пользователь фильтр не задал — он не добавляется в конвейер.
    """
    transformers: list[Callable] = []
    if args.to_fahrenheit:
        transformers.append(create_celsius_to_fahrenheit())
    if args.min_rainfall is not None:
        transformers.append(create_rainfall_filter(args.min_rainfall))
    if args.reference is not None:
        transformers.append(create_pressure_normalizer(args.reference))
    return transformers


def load_data(path: Path) -> tuple[list[float] | None, int]:
    """Читает входной файл: по одному числу в строке.

    Возвращает (данные, код_выхода):
        (список, 0) — прочитано;
        (None, 1)   — нет файла / это папка / нет прав на чтение;
        (None, 3)   — битый формат (строка не является числом);
        ([], 0)     — файл пустой (предупреждение, работаем дальше).
    """
    if not path.exists():
        print(f"Ошибка: файл '{path}' не найден.")
        write_log("ERROR", f"Файл не найден: {path}")
        return None, EXIT_INPUT_ERROR

    if path.is_dir():
        print(f"Ошибка: '{path}' — это папка, а не файл.")
        write_log("ERROR", f"Указан путь к папке вместо файла: {path}")
        return None, EXIT_INPUT_ERROR

    try:
        text = path.read_text(encoding="utf-8")
    except PermissionError:
        print(f"Ошибка: нет прав на чтение файла '{path}'.")
        write_log("ERROR", f"Нет прав на чтение: {path}")
        return None, EXIT_INPUT_ERROR
    except UnicodeDecodeError:
        print(f"Ошибка: файл '{path}' не является текстовым файлом в UTF-8.")
        write_log("ERROR", f"Файл не в UTF-8: {path}")
        return None, EXIT_FORMAT_ERROR

    if not text.strip():
        print("Предупреждение: файл пустой — работаем с пустыми данными.")
        write_log("WARNING", f"Файл пустой: {path}")
        return [], EXIT_OK

    values: list[float] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            values.append(float(stripped))
        except ValueError:
            print(f"Ошибка формата: строка {line_number} ('{stripped}') — не число.")
            write_log("ERROR", f"Неверный формат в {path}, строка {line_number}: '{stripped}'")
            return None, EXIT_FORMAT_ERROR

    write_log("INFO", f"Загружен файл: {path} ({len(text)} символов, {len(values)} значений)")
    return values, EXIT_OK


def save_data(path: Path, data: list[float]) -> int:
    """Записывает результат (по одному числу в строке). Возвращает 0 или 2."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        text = "\n".join(str(x) for x in data)
        if text:
            text += "\n"
        path.write_text(text, encoding="utf-8")
    except PermissionError:
        print(f"Ошибка: нет прав на запись в '{path}'.")
        write_log("ERROR", f"Нет прав на запись: {path}")
        return EXIT_WRITE_ERROR
    except OSError as exc:
        print(f"Ошибка: не удалось записать файл '{path}': {exc}")
        write_log("ERROR", f"Ошибка записи {path}: {exc}")
        return EXIT_WRITE_ERROR

    write_log("INFO", f"Результат сохранён: {path} ({len(data)} значений)")
    return EXIT_OK


def mode_process(data: list[float], args: argparse.Namespace) -> list[float]:
    """Режим process: собирает конвейер из фабрик ЛР 8 и применяет его."""
    transformers = collect_transformers(args)
    if not transformers:
        print("Предупреждение: фильтры не заданы — возвращаю данные без изменений.")
        write_log("WARNING", "Фильтры не заданы — конвейер пуст")
        return data

    write_log("INFO", f"Собран конвейер: {[t.__name__ for t in transformers]}")
    pipeline = WeatherPipeline(transformers)
    return pipeline.process(data, verbose=args.verbose, logger=log_step)


def mode_analyze(data: list[float], args: argparse.Namespace) -> list[float]:
    """Режим analyze: применяет преобразователи через класс-анализатор WeatherReport."""
    report = WeatherReport(data)
    transformers = collect_transformers(args)

    if not transformers:
        print("Предупреждение: фильтры не заданы — данные без изменений.")
        write_log("WARNING", "Фильтры не заданы — анализатор ничего не применял")
    else:
        for transformer in transformers:
            if args.verbose:
                print(f"  до {transformer.__name__}: {report}")
            report(transformer)
            write_log("INFO", f"Анализатор: применён {transformer.__name__}, "
                              f"осталось {len(report)} значений")

    print(f"Размер данных: {len(report)}")
    print("История операций:", " -> ".join(report.history()) or "(пусто)")
    print("Результат:", report)
    return report.data


def mode_stats(data: list[float], args: argparse.Namespace) -> list[float]:
    """Режим stats: сводная статистика по данным (после применённых фильтров)."""
    report = WeatherReport(data)
    for transformer in collect_transformers(args):
        report(transformer)
        write_log("INFO", f"Статистика: применён {transformer.__name__}, "
                          f"осталось {len(report)} значений")

    values = report.data
    write_log("INFO", f"Рассчитана статистика по {len(values)} значениям")

    if not values:
        print("Значений: 0 — статистика недоступна.")
        return values

    print(f"Значений: {len(values)}")
    print(f"Минимум: {min(values):g}")
    print(f"Максимум: {max(values):g}")
    print(f"Среднее: {sum(values) / len(values):.2f}")
    print(f"Уникальных значений: {len(set(values))}")
    if args.verbose:
        print(f"История операций: {report.history()}")
    return values


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="weather-cli",
        description=f"Обработка показаний метеостанции, v{__version__} "
                    "(ЛР 10 на основе ЛР 8, вариант Closure_4).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=EXAMPLES,
    )
    parser.add_argument("-i", "--input", required=True,
                        help="путь к входному файлу (.txt: по одному числу в строке)")
    parser.add_argument("-o", "--output", default="data/output.txt",
                        help="путь к выходному файлу (по умолчанию: %(default)s)")
    parser.add_argument("-m", "--mode", default="process",
                        choices=["process", "analyze", "stats"],
                        help="режим работы (по умолчанию: %(default)s)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="подробный вывод каждого шага конвейера")
    parser.add_argument("--to-fahrenheit", action="store_true",
                        help="конвертировать температуры из Цельсия в Фаренгейты")
    parser.add_argument("--min-rainfall", type=float, default=None, metavar="MM",
                        help="оставить только осадки не менее MM мм")
    parser.add_argument("--reference", type=float, default=None, metavar="PA",
                        help="нормализовать давление: вычесть эталон PA")
    return parser.parse_args(argv)


MODE_HANDLERS = {
    "process": mode_process,
    "analyze": mode_analyze,
    "stats": mode_stats,
}


def main(argv: list[str] | None = None) -> int:
    """Связывает разбор аргументов, чтение, обработку и запись. Возвращает код выхода."""
    args = parse_args(argv)

    write_log("INFO", f"Запуск weather-cli {__version__}")
    write_log("INFO", f"Аргументы: input={args.input}, output={args.output}, "
                      f"mode={args.mode}, verbose={args.verbose}, "
                      f"to_fahrenheit={args.to_fahrenheit}, "
                      f"min_rainfall={args.min_rainfall}, reference={args.reference}")

    data, code = load_data(Path(args.input))
    if data is None:
        write_log("ERROR", f"Завершение с ошибкой, код {code}")
        return code

    write_log("INFO", f"Запущен режим: {args.mode}")
    result = MODE_HANDLERS[args.mode](data, args)
    write_log("INFO", f"Обработка завершена: {len(result)} значений")

    exit_code = save_data(Path(args.output), result)
    write_log("INFO", f"Завершение, код выхода {exit_code}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())

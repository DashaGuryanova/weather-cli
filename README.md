**Репозиторий** https://github.com/DashaGuryanova/weather-cli.git
# Weather CLI
CLI-утилита для чтения, обработки и анализа погодных данных.
Основана на ЛР 8, вариант **Closure_4** (Метеостанция) 

**Предметная область:** показания метеостанции — данные о температуре, осадках и давлении.

**Тип данных на входе:** list[float] — все преобразователи принимают список чисел

**Формат файла:** `.txt`.

**Обоснование выбора формата:** данные представляют собой плоский список
чисел без дополнительных полей, поэтому текстовый файл с одним значением
на строку проще и нагляднее, чем JSON-структура.

## Структура проекта

.
├── LICENSE
├── README.md
├── data
│   ├── app.log
│   ├── input.txt
│   └── output.txt
├── examples
├── main.py
├── requirements.txt
├── src
│   └── weathercli
│       ├── __init__.py
│       ├── __pycache__
│       │   └── __init__.cpython-314.pyc
│       ├── analyzers
│       │   ├── __init__.py
│       │   ├── __pycache__
│       │   │   ├── __init__.cpython-314.pyc
│       │   │   └── analyzer.cpython-314.pyc
│       │   └── analyzer.py
│       ├── decorators
│       │   ├── __init__.py
│       │   ├── __pycache__
│       │   │   ├── __init__.cpython-314.pyc
│       │   │   └── tools.cpython-314.pyc
│       │   └── tools.py
│       ├── factories
│       │   ├── __init__.py
│       │   ├── __pycache__
│       │   │   ├── __init__.cpython-314.pyc
│       │   │   └── transformers.cpython-314.pyc
│       │   └── transformers.py
│       └── pipeline
│           ├── __init__.py
│           ├── __pycache__
│           │   ├── __init__.cpython-314.pyc
│           │   └── processor.cpython-314.pyc
│           └── processor.py
└── tests
    ├── __init__.py
    ├── __pycache__
    │   ├── __init__.cpython-314.pyc
    │   ├── test_analyzers.cpython-314.pyc
    │   ├── test_decorators.cpython-314.pyc
    │   ├── test_factories.cpython-314.pyc
    │   └── test_pipeline.cpython-314.pyc
    ├── test_analyzers.py
    ├── test_decorators.py
    ├── test_factories.py
    └── test_pipeline.py


**Параметры фильтрации/преобразования (аргументы CLI):**

- `--rain` — порог осадков в мм: остаются только замеры не ниже него
  (замыкание `create_rainfall_filter(min_mm)`);
- `--pressure` — эталонное давление: из каждого значения вычитается
  `reference` (`create_pressure_normalizer(reference)`);
- `--fahrenheit` — флаг: конвертировать температуры из Цельсия в Фаренгейт
  (`create_celsius_to_fahrenheit()`).


## Примеры запуска

```bash
# 1. Обработка: оставить осадки не менее 2.0 мм и записать в файл
python main.py -i data/input.txt -o data/output.txt --mode process --min-rainfall 2.0

# 2. Обработка: конвертация в Фаренгейты + нормализация давления, подробный вывод
python main.py -i data/input.txt --mode process --to-fahrenheit --reference 1013.0 -v

# 3. Анализ: история применённых преобразователей и итоговые данные
python main.py -i data/input.txt --mode analyze --min-rainfall 2.0

# 4. Статистика: минимум, максимум, среднее, число уникальных значений
python main.py -i data/input.txt --mode stats

# 5. Справка по всем аргументам
python main.py -h

Аргументы командной строки (CLI)
Аргумент	Краткая форма	Описание
--input	-i	Путь к входному файлу (.txt, одно число на строку)
--output	-o	Путь к выходному файлу	data/output.txt
--mode	-m	Режим работы: process, analyze, stats	process
--verbose	-v	Подробный вывод каждого шага конвейера
--to-fahrenheit	—	Конвертировать температуры из Цельсия в Фаренгейты	
--min-rainfall MM	—	Оставить только осадки не менее MM мм (фильтр)
--reference PA	—	Нормализовать давление: вычесть эталон PA
--help	-h	Справка по аргументам и примерам запуска

## Коды выхода
Код	Значение
0	Успешное завершение
1	Ошибка ввода: файл не найден, это папка или нет прав на чтение
2	Ошибка записи результата (нет прав или недоступен путь)
3	Ошибка формата: строка файла не является числом либо файл не в UTF-8

## Пример содержимого входного файла

25.5
-3.2
10.0
0.75
12.8

## Установка / требования

- Python 3.10+ (используется синтаксис `list[float] | None`).
- Внешние зависимости не требуются — только стандартная библиотека
  (`argparse`, `functools`, `pathlib`, `datetime`).

## Установка

1. Клонируй репозиторий:

   ```bash
   git clone https://github.com/DashaGuryanova/weather-cli.git
   cd weather-cli

## Запуск
    ```bash
    python main.py -i data/input.txt --mode stats

## Тесты

Для запуска тестов:

    python -m pytest tests/ -v

## Автор

Гурьянова Дарья, ИТ-6

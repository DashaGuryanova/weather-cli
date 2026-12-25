import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from weathercli.decorators import log_calls, count_calls, retry


class TestDecorators(unittest.TestCase):
    def test_log_calls_preserves_result(self):
        @log_calls
        def double(x):
            return x * 2

        self.assertEqual(double(3), 6)

    def test_log_calls_wrapper_has_original_name(self):
        """functools.wraps сохраняет имя и docstring исходной функции."""
        @log_calls
        def sample():
            return 1

        self.assertEqual(sample.__name__, "sample")

    def test_count_calls_counts(self):
        @count_calls
        def add(a, b):
            return a + b

        add(1, 2)
        add(3, 4)
        self.assertEqual(add.call_count, 2)

    def test_retry_returns_result_immediately(self):
        @retry(times=3)
        def ok():
            return "done"

        self.assertEqual(ok(), "done")

    def test_retry_reraises_last_exception(self):
        """Если все попытки провалились — пробрасывается последнее исключение."""
        @retry(times=2)
        def always_fails():
            raise ValueError("ошибка")

        with self.assertRaises(ValueError):
            always_fails()

    def test_retry_succeeds_after_failures(self):
        """Функция падает первые два раза, на третьей попытке возвращает результат."""
        calls = []

        @retry(times=3)
        def flaky():
            calls.append(1)
            if len(calls) < 3:
                raise RuntimeError("ещё нет")
            return "got it"

        self.assertEqual(flaky(), "got it")
        self.assertEqual(len(calls), 3)


if __name__ == "__main__":
    unittest.main()

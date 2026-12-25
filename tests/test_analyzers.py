import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from weathercli.analyzers import WeatherReport
from weathercli.factories import create_celsius_to_fahrenheit, create_rainfall_filter


class TestAnalyzers(unittest.TestCase):
    def test_report_created(self):
        report = WeatherReport([10.0, 20.0, 30.0])
        self.assertIsInstance(report, WeatherReport)

    def test_empty_report_no_crash(self):
        report = WeatherReport([])
        self.assertEqual(len(report), 0)
        self.assertEqual(report.data, [])
        self.assertEqual(report.history(), [])

    def test_len_counts_values(self):
        report = WeatherReport([10.0, 20.0, 30.0])
        self.assertEqual(len(report), 3)

    def test_data_returns_copy(self):
        """data возвращает копию: изменение снаружи не портит отчёт."""
        data = [10.0, 20.0]
        report = WeatherReport(data)

        snapshot = report.data
        snapshot.append(99.0)
        self.assertEqual(report.data, [10.0, 20.0])

        data.append(5.0)
        self.assertEqual(report.data, [10.0, 20.0])

    def test_call_applies_transformer(self):
        """Вызов report(transformer) мутирует данные и пишет имя в историю."""
        report = WeatherReport([10.0])
        report(create_celsius_to_fahrenheit())
        self.assertEqual(report.data, [50.0])
        self.assertEqual(len(report.history()), 1)

    def test_call_chain(self):
        """Два преобразователя применяются по очереди."""
        report = WeatherReport([0.5, 5.5])
        report(create_rainfall_filter(2.0))
        report(create_celsius_to_fahrenheit())
        self.assertEqual(report.data, [41.9])
        self.assertEqual(len(report.history()), 2)

    def test_str_preview(self):
        report = WeatherReport([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0])
        text = str(report)
        self.assertTrue(text.startswith("WeatherReport("))
        self.assertTrue(text.endswith("...)"))
        self.assertIn("1.0", text)

    def test_str_short_no_suffix(self):
        report = WeatherReport([1.0, 2.0])
        self.assertFalse(str(report).endswith("...)"))


if __name__ == "__main__":
    unittest.main()

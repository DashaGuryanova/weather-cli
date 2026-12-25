import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from weathercli.pipeline import WeatherPipeline
from weathercli.factories import create_celsius_to_fahrenheit, create_rainfall_filter


class TestPipelineSmoke(unittest.TestCase):
    def test_len_counts_transformers(self):
        """len возвращает количество преобразователей в конвейере."""
        self.assertEqual(len(WeatherPipeline([])), 0)
        self.assertEqual(len(WeatherPipeline([create_celsius_to_fahrenheit()])), 1)

    def test_iter_gives_transformers(self):
        """Итерация по конвейеру возвращает его преобразователи."""
        transforms = [create_celsius_to_fahrenheit(), create_rainfall_filter(2.0)]
        pipeline = WeatherPipeline(transforms)
        self.assertEqual(list(iter(pipeline)), transforms)
        self.assertEqual(list(pipeline), transforms)

    def test_empty_pipeline(self):
        """Пустой конвейер возвращает данные без изменений."""
        p = WeatherPipeline([])
        self.assertEqual(p.process([1.0, 2.0, 3.0]), [1.0, 2.0, 3.0])

    def test_pipeline_with_one_transform(self):
        """Один преобразователь применяется по порядку."""
        p = WeatherPipeline([create_celsius_to_fahrenheit()])
        self.assertEqual(p.process([10.0]), [50.0])

    def test_pipeline_preserves_input(self):
        """process не мутирует исходный список данных."""
        data = [1.0, 2.0]
        p = WeatherPipeline([create_celsius_to_fahrenheit()])
        p.process(data)
        self.assertEqual(data, [1.0, 2.0])

    def test_pipeline_returns_list(self):
        """Результат process — список."""
        p = WeatherPipeline([])
        self.assertIsInstance(p.process([1.0]), list)


if __name__ == "__main__":
    unittest.main()


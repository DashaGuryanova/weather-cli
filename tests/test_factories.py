import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_rainfall_filter,
    create_pressure_normalizer,
    create_pipeline,
)


class TestFactories(unittest.TestCase):
    def test_all_factories_callable(self):
        """Каждая фабрика возвращает вызываемый преобразователь."""
        transforms = [
            create_celsius_to_fahrenheit(),
            create_rainfall_filter(2.0),
            create_pressure_normalizer(760.0),
            create_pipeline([]),
        ]
        for transform in transforms:
            self.assertTrue(callable(transform))

    def test_celsius_to_fahrenheit(self):
        f = create_celsius_to_fahrenheit()
        self.assertEqual(f([0.0, 25.0, 100.0]), [32.0, 77.0, 212.0])

    def test_rainfall_filter(self):
        f = create_rainfall_filter(2.0)
        self.assertEqual(f([0.5, 2.0, 5.5]), [2.0, 5.5])

    def test_pressure_normalizer_returns_list(self):
        normalize = create_pressure_normalizer(760.0)
        result = normalize([760.0, 740.0])
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 2)

    def test_pipeline(self):
        p = create_pipeline([create_celsius_to_fahrenheit()])
        self.assertEqual(p([10.0]), [50.0])

    def test_empty_input(self):
        self.assertEqual(create_rainfall_filter(5.0)([]), [])


if __name__ == "__main__":
    unittest.main()

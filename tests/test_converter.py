
import unittest
import tomllib

from src.converter import to_toml


class ConverterTests(unittest.TestCase):

    def test_scalar_values(self) -> None:
        result = to_toml({"PORT": 8080, "TITLE": 'A "quote"'})
        self.assertEqual(
            tomllib.loads(result),
            {"PORT": 8080, "TITLE": 'A "quote"'},
        )

    def test_nested_dictionary(self) -> None:
        data = {"SERVER": {"HOST": "localhost", "PORT": 80}}
        result = to_toml(data)
        self.assertEqual(tomllib.loads(result), data)

    def test_arrays(self) -> None:
        data = {"PORTS": [80, 443], "HOSTS": ["localhost", "example"]}
        self.assertEqual(tomllib.loads(to_toml(data)), data)

    def test_nested_arrays(self) -> None:
        data = {"MATRIX": [[1, 2], [3, 4]]}
        self.assertEqual(tomllib.loads(to_toml(data)), data)

    def test_array_of_dictionaries(self) -> None:
        data = {"NODES": [{"NAME": "web", "PORT": 80}]}
        self.assertEqual(tomllib.loads(to_toml(data)), data)

    def test_empty_values(self) -> None:
        data = {"ITEMS": [], "OPTIONS": {}}
        self.assertEqual(tomllib.loads(to_toml(data)), data)

    def test_mixed_array(self) -> None:
        data = {"ITEMS": [1, "two", {"COUNT": 3}]}
        self.assertEqual(tomllib.loads(to_toml(data)), data)

    def test_empty_document(self) -> None:
        self.assertEqual(tomllib.loads(to_toml({})), {})


if __name__ == "__main__":
    unittest.main()

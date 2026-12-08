
import unittest

from src.parser import (
    ConfigParser,
    ConfigSemanticError,
    ConfigSyntaxError,
)


class ParserTests(unittest.TestCase):

    def setUp(self) -> None:
        self.parser = ConfigParser()

    def test_integer_string_array_and_dictionary(self) -> None:
        source = """
        {
            PORT = 8080,
            TITLE = [[Example]],
            ITEMS = #(1, 2, 3),
            SERVER = { HOST = [[localhost]], PORT = 80 }
        }
        """
        result = self.parser.parse(source)
        self.assertEqual(result["PORT"], 8080)
        self.assertEqual(result["TITLE"], "Example")
        self.assertEqual(result["ITEMS"], [1, 2, 3])
        self.assertEqual(result["SERVER"]["PORT"], 80)

    def test_empty_array_and_dictionary(self) -> None:
        result = self.parser.parse("{ ITEMS = #(), OPTIONS = {} }")
        self.assertEqual(result, {"ITEMS": [], "OPTIONS": {}})

    def test_nested_arrays(self) -> None:
        result = self.parser.parse("{ MATRIX = #( #(1, 2), #(3, 4) ) }")
        self.assertEqual(result["MATRIX"], [[1, 2], [3, 4]])

    def test_constant_reference(self) -> None:
        source = "var PORT = 8080; { SERVER = { PORT = |PORT| } }"
        result = self.parser.parse(source)
        self.assertEqual(result["SERVER"]["PORT"], 8080)

    def test_constant_can_contain_array(self) -> None:
        source = "var HOSTS = #([[a]], [[b]]); { HOSTS = |HOSTS| }"
        result = self.parser.parse(source)
        self.assertEqual(result["HOSTS"], ["a", "b"])

    def test_multiple_constants(self) -> None:
        source = "var PORT = 80; var COPY = |PORT|; { PORT = |COPY| }"
        result = self.parser.parse(source)
        self.assertEqual(result["PORT"], 80)

    def test_dictionaries_inside_arrays(self) -> None:
        source = "{ NODES = #({ PORT = 80 }, { PORT = 443 }) }"
        result = self.parser.parse(source)
        self.assertEqual(result["NODES"][1]["PORT"], 443)

    def test_mixed_array_values(self) -> None:
        source = "{ VALUES = #(1, [[two]], { COUNT = 3 }) }"
        result = self.parser.parse(source)
        self.assertEqual(result["VALUES"][2]["COUNT"], 3)

    def test_valid_identifier_forms(self) -> None:
        result = self.parser.parse("{ _HOST = [[local]], DB2 = 5432 }")
        self.assertIn("_HOST", result)
        self.assertIn("DB2", result)

    def test_unknown_constant(self) -> None:
        with self.assertRaises(ConfigSemanticError):
            self.parser.parse("{ PORT = |MISSING| }")

    def test_forward_constant_reference(self) -> None:
        source = "var FIRST = |SECOND|; var SECOND = 80; { PORT = 80 }"
        with self.assertRaises(ConfigSemanticError):
            self.parser.parse(source)

    def test_repeated_constant(self) -> None:
        source = "var PORT = 80; var PORT = 81; { PORT = 80 }"
        with self.assertRaises(ConfigSemanticError):
            self.parser.parse(source)

    def test_repeated_dictionary_key(self) -> None:
        with self.assertRaises(ConfigSemanticError):
            self.parser.parse("{ PORT = 80, PORT = 81 }")

    def test_zero_is_not_a_valid_number(self) -> None:
        with self.assertRaises(ConfigSyntaxError):
            self.parser.parse("{ PORT = 0 }")

    def test_negative_number_is_invalid(self) -> None:
        with self.assertRaises(ConfigSyntaxError):
            self.parser.parse("{ PORT = -1 }")

    def test_leading_zero_is_invalid(self) -> None:
        with self.assertRaises(ConfigSyntaxError):
            self.parser.parse("{ PORT = 080 }")

    def test_invalid_identifier(self) -> None:
        with self.assertRaises(ConfigSyntaxError):
            self.parser.parse("{ port = 80 }")

    def test_only_one_root_dictionary(self) -> None:
        with self.assertRaises(ConfigSemanticError):
            self.parser.parse("{ PORT = 80 } { PORT = 81 }")

    def test_root_must_be_dictionary(self) -> None:
        with self.assertRaises(ConfigSemanticError):
            self.parser.parse("80")

    def test_root_dictionary_is_required(self) -> None:
        with self.assertRaises(ConfigSemanticError):
            self.parser.parse("var PORT = 80;")


if __name__ == "__main__":
    unittest.main()

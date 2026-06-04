"""
Tests for textforge.parser.DataParser
"""

import pytest
from textforge.parser import DataParser


# =========================================================================
# parse_csv_line
# =========================================================================

class TestParseCsvLine:
    def test_simple_line(self):
        assert DataParser.parse_csv_line("a,b,c") == ["a", "b", "c"]

    def test_quoted_field_with_comma(self):
        result = DataParser.parse_csv_line('"hello, world",foo')
        assert result == ["hello, world", "foo"]

    def test_quoted_field_with_escaped_quote(self):
        result = DataParser.parse_csv_line('"say ""hi""",ok')
        assert result == ['say "hi"', "ok"]

    def test_empty_fields(self):
        assert DataParser.parse_csv_line("a,,c") == ["a", "", "c"]

    def test_single_field(self):
        assert DataParser.parse_csv_line("only") == ["only"]

    def test_custom_delimiter(self):
        assert DataParser.parse_csv_line("a|b|c", delimiter="|") == ["a", "b", "c"]

    def test_strip_quotes_false(self):
        result = DataParser.parse_csv_line('"hello"', strip_quotes=False)
        assert '"' in result[0]

    def test_raises_for_non_string_line(self):
        with pytest.raises(TypeError):
            DataParser.parse_csv_line(123)

    def test_raises_for_bad_delimiter(self):
        with pytest.raises(ValueError):
            DataParser.parse_csv_line("a,b", delimiter=",,")

    def test_empty_line_returns_single_empty_field(self):
        assert DataParser.parse_csv_line("") == [""]

    def test_tab_delimiter(self):
        assert DataParser.parse_csv_line("a\tb\tc", delimiter="\t") == ["a", "b", "c"]


# =========================================================================
# parse_csv_table
# =========================================================================

class TestParseCsvTable:
    CSV_WITH_HEADER = "name,age,city\nAlice,30,NYC\nBob,25,LA"
    CSV_NO_HEADER = "Alice,30,NYC\nBob,25,LA"

    def test_with_header(self):
        result = DataParser.parse_csv_table(self.CSV_WITH_HEADER)
        assert len(result) == 2
        assert result[0] == {"name": "Alice", "age": "30", "city": "NYC"}
        assert result[1] == {"name": "Bob", "age": "25", "city": "LA"}

    def test_without_header_uses_index_keys(self):
        result = DataParser.parse_csv_table(self.CSV_NO_HEADER, has_header=False)
        assert len(result) == 2
        assert result[0]["0"] == "Alice"
        assert result[0]["1"] == "30"

    def test_empty_string_returns_empty_list(self):
        assert DataParser.parse_csv_table("") == []

    def test_whitespace_only_returns_empty_list(self):
        assert DataParser.parse_csv_table("   \n  ") == []

    def test_single_data_row(self):
        result = DataParser.parse_csv_table("x,y\n1,2")
        assert result == [{"x": "1", "y": "2"}]

    def test_header_only_returns_empty_list(self):
        result = DataParser.parse_csv_table("name,age")
        assert result == []

    def test_custom_delimiter(self):
        result = DataParser.parse_csv_table("a;b\n1;2", delimiter=";")
        assert result == [{"a": "1", "b": "2"}]


# =========================================================================
# parse_key_value
# =========================================================================

class TestParseKeyValue:
    def test_basic(self):
        result = DataParser.parse_key_value("name=Alice\nage=30")
        assert result == {"name": "Alice", "age": "30"}

    def test_strips_whitespace_around_keys_and_values(self):
        result = DataParser.parse_key_value("  name = Alice  ")
        assert result["name"] == "Alice"

    def test_empty_value(self):
        result = DataParser.parse_key_value("key=")
        assert result["key"] == ""

    def test_value_contains_separator(self):
        # partition stops at the FIRST '=' 
        result = DataParser.parse_key_value("url=http://example.com?a=1")
        assert result["url"] == "http://example.com?a=1"

    def test_custom_separators(self):
        result = DataParser.parse_key_value("a:1;b:2", pair_sep=";", kv_sep=":")
        assert result == {"a": "1", "b": "2"}

    def test_lines_without_kv_sep_skipped(self):
        result = DataParser.parse_key_value("key=val\nno separator here\nother=x")
        assert "key" in result
        assert "other" in result
        # "no separator here" line skipped
        assert len(result) == 2

    def test_empty_string_returns_empty_dict(self):
        assert DataParser.parse_key_value("") == {}

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            DataParser.parse_key_value(42)


# =========================================================================
# extract_numbers
# =========================================================================

class TestExtractNumbers:
    def test_integers(self):
        assert DataParser.extract_numbers("I have 3 cats and 2 dogs") == [3.0, 2.0]

    def test_floats(self):
        result = DataParser.extract_numbers("Temperature is 36.6 degrees")
        assert result == [36.6]

    def test_negative_numbers(self):
        result = DataParser.extract_numbers("Loss of -5.5 and gain of 3")
        assert -5.5 in result
        assert 3.0 in result

    def test_no_numbers_returns_empty(self):
        assert DataParser.extract_numbers("no digits here") == []

    def test_multiple_mixed(self):
        result = DataParser.extract_numbers("x=1, y=-2.5, z=100")
        assert 1.0 in result
        assert -2.5 in result
        assert 100.0 in result

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            DataParser.extract_numbers(99)

    def test_empty_string(self):
        assert DataParser.extract_numbers("") == []


# =========================================================================
# parse_range
# =========================================================================

class TestParseRange:
    def test_single_dash_range(self):
        assert DataParser.parse_range("1-5") == [1, 2, 3, 4, 5]

    def test_comma_separated(self):
        assert DataParser.parse_range("3,5,7") == [3, 5, 7]

    def test_mixed(self):
        assert DataParser.parse_range("1-3,5,7-9") == [1, 2, 3, 5, 7, 8, 9]

    def test_single_value(self):
        assert DataParser.parse_range("42") == [42]

    def test_same_start_end(self):
        assert DataParser.parse_range("5-5") == [5]

    def test_raises_for_start_greater_than_end(self):
        with pytest.raises(ValueError):
            DataParser.parse_range("9-3")

    def test_raises_for_non_integer(self):
        with pytest.raises(ValueError):
            DataParser.parse_range("a-b")

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            DataParser.parse_range(123)

    def test_whitespace_around_parts(self):
        # Strip spaces around parts
        result = DataParser.parse_range("1 - 3")
        # "1 - 3".split("-") gives ["1 ", " 3"] — int("1 ") works with strip
        # Our implementation does strip in int(bounds[0]) indirectly via int()
        # int() accepts leading/trailing whitespace
        assert result == [1, 2, 3]

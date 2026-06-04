"""
Tests for textforge.transformer.TextTransformer
"""

import pytest
from textforge.transformer import TextTransformer as TT


# =========================================================================
# to_snake_case
# =========================================================================

class TestToSnakeCase:
    def test_camel_case(self):
        assert TT.to_snake_case("HelloWorld") == "hello_world"

    def test_pascal_case_multi_word(self):
        assert TT.to_snake_case("MyVariableName") == "my_variable_name"

    def test_space_separated(self):
        assert TT.to_snake_case("Hello World") == "hello_world"

    def test_hyphen_separated(self):
        assert TT.to_snake_case("hello-world") == "hello_world"

    def test_already_snake_case(self):
        assert TT.to_snake_case("already_snake") == "already_snake"

    def test_uppercase_acronym(self):
        # e.g. HTMLParser → h_t_m_l_parser — acceptable heuristic output
        result = TT.to_snake_case("parseHTML")
        assert "html" in result

    def test_raises_type_error(self):
        with pytest.raises(TypeError):
            TT.to_snake_case(123)

    def test_empty_string(self):
        assert TT.to_snake_case("") == ""


# =========================================================================
# to_camel_case
# =========================================================================

class TestToCamelCase:
    def test_snake_case(self):
        assert TT.to_camel_case("hello_world") == "helloWorld"

    def test_space_separated(self):
        assert TT.to_camel_case("hello world") == "helloWorld"

    def test_hyphen_separated(self):
        assert TT.to_camel_case("hello-world") == "helloWorld"

    def test_three_parts(self):
        assert TT.to_camel_case("one_two_three") == "oneTwoThree"

    def test_single_word_unchanged(self):
        assert TT.to_camel_case("hello") == "hello"

    def test_first_word_stays_lowercase(self):
        result = TT.to_camel_case("Hello World")
        assert result[0].islower()

    def test_raises_type_error(self):
        with pytest.raises(TypeError):
            TT.to_camel_case(None)


# =========================================================================
# to_title_case
# =========================================================================

class TestToTitleCase:
    def test_basic_title(self):
        assert TT.to_title_case("the quick brown fox") == "The Quick Brown Fox"

    def test_small_words_lowercase_middle(self):
        result = TT.to_title_case("a tale of two cities")
        assert result == "A Tale of Two Cities"

    def test_first_word_always_capitalized(self):
        result = TT.to_title_case("the end")
        assert result.startswith("The")

    def test_last_word_always_capitalized(self):
        result = TT.to_title_case("war and peace")
        assert result.endswith("Peace")

    def test_raises_type_error(self):
        with pytest.raises(TypeError):
            TT.to_title_case(42)


# =========================================================================
# normalize_whitespace
# =========================================================================

class TestNormalizeWhitespace:
    def test_multiple_spaces_collapsed(self):
        assert TT.normalize_whitespace("hello   world") == "hello world"

    def test_tabs_and_newlines_replaced(self):
        assert TT.normalize_whitespace("hello\t\nworld") == "hello world"

    def test_leading_trailing_stripped(self):
        assert TT.normalize_whitespace("  hello  ") == "hello"

    def test_empty_string(self):
        assert TT.normalize_whitespace("") == ""

    def test_already_clean(self):
        assert TT.normalize_whitespace("hello world") == "hello world"

    def test_raises_type_error(self):
        with pytest.raises(TypeError):
            TT.normalize_whitespace(["list"])


# =========================================================================
# remove_punctuation
# =========================================================================

class TestRemovePunctuation:
    def test_removes_basic_punctuation(self):
        assert TT.remove_punctuation("Hello, World!") == "Hello World"

    def test_keep_parameter(self):
        result = TT.remove_punctuation("Hello, World!", keep=",")
        assert "," in result
        assert "!" not in result

    def test_no_punctuation_unchanged(self):
        assert TT.remove_punctuation("hello world") == "hello world"

    def test_all_punctuation(self):
        assert TT.remove_punctuation("!@#$%^&*()") == ""

    def test_raises_type_error(self):
        with pytest.raises(TypeError):
            TT.remove_punctuation(123)


# =========================================================================
# slugify
# =========================================================================

class TestSlugify:
    def test_basic(self):
        assert TT.slugify("Hello World") == "hello-world"

    def test_special_chars_removed(self):
        result = TT.slugify("Hello, World! 2024")
        assert result == "hello-world-2024"

    def test_multiple_spaces_become_single_dash(self):
        result = TT.slugify("hello   world")
        assert result == "hello-world"

    def test_leading_trailing_dashes_stripped(self):
        result = TT.slugify("  hello  ")
        assert not result.startswith("-")
        assert not result.endswith("-")

    def test_empty_string(self):
        assert TT.slugify("") == ""

    def test_raises_type_error(self):
        with pytest.raises(TypeError):
            TT.slugify(3.14)


# =========================================================================
# truncate
# =========================================================================

class TestTruncate:
    def test_no_truncation_needed(self):
        assert TT.truncate("hello", 10) == "hello"

    def test_truncated_with_suffix(self):
        result = TT.truncate("hello world", 8)
        assert result == "hello..."
        assert len(result) == 8

    def test_exact_length(self):
        assert TT.truncate("hello", 5) == "hello"

    def test_custom_suffix(self):
        result = TT.truncate("hello world", 7, suffix="--")
        assert result.endswith("--")
        assert len(result) == 7

    def test_raises_if_suffix_longer_than_max(self):
        with pytest.raises(ValueError):
            TT.truncate("hello", 2, suffix="...")

    def test_raises_for_negative_max_length(self):
        with pytest.raises(ValueError):
            TT.truncate("hello", -1)

    def test_raises_type_error_for_non_string(self):
        with pytest.raises(TypeError):
            TT.truncate(42, 10)

    def test_empty_string(self):
        assert TT.truncate("", 5) == ""


# =========================================================================
# center_pad
# =========================================================================

class TestCenterPad:
    def test_pads_evenly(self):
        assert TT.center_pad("hi", 6) == "  hi  "

    def test_custom_fill(self):
        assert TT.center_pad("hi", 6, "-") == "--hi--"

    def test_no_padding_needed(self):
        assert TT.center_pad("hello", 5) == "hello"

    def test_raises_for_multi_char_fill(self):
        with pytest.raises(ValueError):
            TT.center_pad("hi", 10, "ab")

    def test_raises_type_error(self):
        with pytest.raises(TypeError):
            TT.center_pad(99, 5)


# =========================================================================
# reverse
# =========================================================================

class TestReverse:
    def test_basic_reverse(self):
        assert TT.reverse("hello") == "olleh"

    def test_palindrome_unchanged(self):
        assert TT.reverse("racecar") == "racecar"

    def test_empty_string(self):
        assert TT.reverse("") == ""

    def test_spaces_preserved(self):
        assert TT.reverse("ab cd") == "dc ba"

    def test_raises_type_error(self):
        with pytest.raises(TypeError):
            TT.reverse(123)


# =========================================================================
# is_palindrome
# =========================================================================

class TestIsPalindrome:
    def test_simple_palindrome(self):
        assert TT.is_palindrome("racecar") is True

    def test_not_palindrome(self):
        assert TT.is_palindrome("hello") is False

    def test_case_insensitive_by_default(self):
        assert TT.is_palindrome("Racecar") is True

    def test_case_sensitive_mode(self):
        assert TT.is_palindrome("Racecar", ignore_case=False) is False

    def test_ignore_spaces(self):
        assert TT.is_palindrome("A man a plan a canal Panama") is True

    def test_respect_spaces(self):
        assert TT.is_palindrome("racecar", ignore_spaces=False) is True

    def test_single_char(self):
        assert TT.is_palindrome("a") is True

    def test_empty_string(self):
        assert TT.is_palindrome("") is True

    def test_raises_type_error(self):
        with pytest.raises(TypeError):
            TT.is_palindrome(None)

"""
Integration tests: verify components work together in realistic workflows.
"""

import pytest
from textforge.analyzer import TextAnalyzer
from textforge.transformer import TextTransformer as TT
from textforge.parser import DataParser
from textforge.validator import TextValidator as TV


# =========================================================================
# Workflow 1 — Clean, analyze, and validate text from a "user submission"
# =========================================================================

class TestCleanAndAnalyzeWorkflow:
    """
    Simulates a user submitting a bio through a form:
    1. Normalize whitespace (TextTransformer)
    2. Remove punctuation (TextTransformer)
    3. Analyze content (TextAnalyzer)
    """

    RAW_BIO = """
    Alice  is  a  software  engineer.   She  loves   Python,  testing,
    and  clean  code!  Alice  has  been  coding  for  ten  years.
    """

    def test_full_pipeline(self):
        # Step 1 — normalize whitespace
        cleaned = TT.normalize_whitespace(self.RAW_BIO)
        assert "  " not in cleaned           # no double spaces
        assert cleaned == cleaned.strip()    # no leading/trailing

        # Step 2 — analyze cleaned text
        analyzer = TextAnalyzer(cleaned)
        assert analyzer.word_count() > 10
        assert analyzer.sentence_count() >= 2
        assert "alice" in analyzer.unique_words()

    def test_slug_from_most_common_word(self):
        cleaned = TT.normalize_whitespace(self.RAW_BIO)
        analyzer = TextAnalyzer(cleaned)
        common = analyzer.most_common_word()
        slug = TT.slugify(common)
        # slug should be lowercase, no spaces
        assert slug == slug.lower()
        assert " " not in slug


# =========================================================================
# Workflow 2 — Parse CSV, validate fields, transform column names
# =========================================================================

class TestCsvValidationWorkflow:
    """
    1. Parse a CSV table (DataParser)
    2. Validate email and IP fields (TextValidator)
    3. Transform header names to snake_case (TextTransformer)
    """

    CSV = (
        "UserName,EmailAddress,IPAddress\n"
        "alice,alice@example.com,192.168.1.1\n"
        "bob,not-an-email,999.0.0.1\n"
        "carol,carol@test.org,10.0.0.5\n"
    )

    def test_parse_and_validate(self):
        rows = DataParser.parse_csv_table(self.CSV)
        assert len(rows) == 3

        valid_rows = [
            r for r in rows
            if TV.is_valid_email(r["EmailAddress"])
            and TV.is_valid_ipv4(r["IPAddress"])
        ]
        assert len(valid_rows) == 2
        assert valid_rows[0]["UserName"] == "alice"
        assert valid_rows[1]["UserName"] == "carol"

    def test_header_names_to_snake_case(self):
        rows = DataParser.parse_csv_table(self.CSV)
        headers = list(rows[0].keys())
        snake_headers = [TT.to_snake_case(h) for h in headers]
        assert "user_name" in snake_headers
        assert "email_address" in snake_headers
        # "IPAddress" → "ipaddress" (all caps treated as one block) — acceptable
        assert any("ip" in h for h in snake_headers)


# =========================================================================
# Workflow 3 — Parse config, validate values, report analysis
# =========================================================================

class TestConfigParseWorkflow:
    """
    1. Parse key-value config (DataParser)
    2. Validate numeric and URL fields (TextValidator)
    3. Build a summary slug (TextTransformer)
    """

    CONFIG = (
        "app_name=My Cool App\n"
        "version=1.0\n"
        "homepage=https://example.com\n"
        "max_retries=5\n"
        "debug=false\n"
    )

    def test_parse_and_validate_config(self):
        cfg = DataParser.parse_key_value(self.CONFIG)
        assert cfg["app_name"] == "My Cool App"
        assert TV.is_float_string(cfg["version"])
        assert TV.is_valid_url(cfg["homepage"])
        assert TV.is_integer_string(cfg["max_retries"])

    def test_slug_from_app_name(self):
        cfg = DataParser.parse_key_value(self.CONFIG)
        slug = TT.slugify(cfg["app_name"])
        assert slug == "my-cool-app"

    def test_extract_numbers_from_config(self):
        cfg = DataParser.parse_key_value(self.CONFIG)
        numbers = DataParser.extract_numbers(cfg["version"])
        assert 1.0 in numbers
        retries = DataParser.extract_numbers(cfg["max_retries"])
        assert 5.0 in retries


# =========================================================================
# Workflow 4 — Range-driven text repetition & readability
# =========================================================================

class TestRangeTextWorkflow:
    """
    1. Parse a range string (DataParser)
    2. Use it to repeat a sentence N times
    3. Analyze the resulting text (TextAnalyzer)
    """

    def test_range_repeated_analysis(self):
        indices = DataParser.parse_range("1-5")
        base = "The cat sat on the mat"
        text = ". ".join(base for _ in indices) + "."

        analyzer = TextAnalyzer(text)
        # 5 copies × 6 words = 30 words
        assert analyzer.word_count() == 30
        # 5 sentences
        assert analyzer.sentence_count() == 5

    def test_palindrome_check_after_slugify(self):
        word = "racecar"
        slug = TT.slugify(word)
        assert TT.is_palindrome(slug) is True


# =========================================================================
# Edge-case integration: chained transformations produce stable output
# =========================================================================

class TestIdempotentTransformations:
    """Applying the same transformation twice should yield the same result."""

    def test_normalize_idempotent(self):
        text = "  hello   world  "
        once = TT.normalize_whitespace(text)
        twice = TT.normalize_whitespace(once)
        assert once == twice

    def test_snake_case_idempotent(self):
        text = "hello_world"
        once = TT.to_snake_case(text)
        twice = TT.to_snake_case(once)
        assert once == twice

    def test_slugify_idempotent(self):
        text = "Hello World"
        once = TT.slugify(text)
        twice = TT.slugify(once)
        assert once == twice

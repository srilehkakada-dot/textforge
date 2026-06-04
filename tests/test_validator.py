"""
Tests for textforge.validator.TextValidator
"""

import pytest
from textforge.validator import TextValidator as TV


# =========================================================================
# is_valid_email
# =========================================================================

class TestIsValidEmail:
    def test_standard_email(self):
        assert TV.is_valid_email("user@example.com") is True

    def test_subdomain_email(self):
        assert TV.is_valid_email("user@mail.example.co.uk") is True

    def test_plus_addressing(self):
        assert TV.is_valid_email("user+tag@example.com") is True

    def test_missing_at(self):
        assert TV.is_valid_email("userexample.com") is False

    def test_missing_domain(self):
        assert TV.is_valid_email("user@") is False

    def test_missing_tld(self):
        assert TV.is_valid_email("user@example") is False

    def test_double_at(self):
        assert TV.is_valid_email("user@@example.com") is False

    def test_empty_string(self):
        assert TV.is_valid_email("") is False

    def test_spaces_stripped(self):
        assert TV.is_valid_email("  user@example.com  ") is True

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            TV.is_valid_email(None)


# =========================================================================
# is_valid_url
# =========================================================================

class TestIsValidUrl:
    def test_http_url(self):
        assert TV.is_valid_url("http://example.com") is True

    def test_https_url(self):
        assert TV.is_valid_url("https://www.example.com/path?q=1") is True

    def test_ftp_url(self):
        assert TV.is_valid_url("ftp://files.example.com") is True

    def test_missing_scheme(self):
        assert TV.is_valid_url("example.com") is False

    def test_invalid_scheme(self):
        assert TV.is_valid_url("xyz://example.com") is False

    def test_url_with_port(self):
        assert TV.is_valid_url("http://localhost:8080/api") is True

    def test_empty_string(self):
        assert TV.is_valid_url("") is False

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            TV.is_valid_url(42)


# =========================================================================
# is_integer_string
# =========================================================================

class TestIsIntegerString:
    def test_positive_integer(self):
        assert TV.is_integer_string("42") is True

    def test_negative_integer(self):
        assert TV.is_integer_string("-7") is True

    def test_zero(self):
        assert TV.is_integer_string("0") is True

    def test_float_string(self):
        assert TV.is_integer_string("3.14") is False

    def test_letters(self):
        assert TV.is_integer_string("abc") is False

    def test_empty_string(self):
        assert TV.is_integer_string("") is False

    def test_whitespace_stripped(self):
        assert TV.is_integer_string("  42  ") is True

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            TV.is_integer_string(42)


# =========================================================================
# is_float_string
# =========================================================================

class TestIsFloatString:
    def test_integer_accepted(self):
        assert TV.is_float_string("3") is True

    def test_float(self):
        assert TV.is_float_string("3.14") is True

    def test_negative(self):
        assert TV.is_float_string("-2.718") is True

    def test_scientific_notation(self):
        assert TV.is_float_string("1e10") is True

    def test_text_fails(self):
        assert TV.is_float_string("abc") is False

    def test_empty_string_fails(self):
        assert TV.is_float_string("") is False

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            TV.is_float_string(3.14)


# =========================================================================
# is_alphanumeric
# =========================================================================

class TestIsAlphanumeric:
    def test_pure_letters(self):
        assert TV.is_alphanumeric("hello") is True

    def test_letters_and_digits(self):
        assert TV.is_alphanumeric("hello123") is True

    def test_spaces_rejected_by_default(self):
        assert TV.is_alphanumeric("hello world") is False

    def test_spaces_allowed(self):
        assert TV.is_alphanumeric("hello world", allow_spaces=True) is True

    def test_punctuation_rejected(self):
        assert TV.is_alphanumeric("hello!") is False

    def test_empty_string_false(self):
        # str.isalnum() returns False for empty strings
        assert TV.is_alphanumeric("") is False

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            TV.is_alphanumeric(123)


# =========================================================================
# password_strength
# =========================================================================

class TestPasswordStrength:
    def test_strong_password(self):
        assert TV.password_strength("Tr0ub4dor&3!XY") == "strong"

    def test_moderate_password(self):
        # 8+ chars, upper + lower + digit, no special
        assert TV.password_strength("Hello123") == "moderate"

    def test_weak_short(self):
        assert TV.password_strength("abc") == "weak"

    def test_weak_only_lowercase(self):
        assert TV.password_strength("onlylowercase") == "weak"

    def test_strong_requires_12_chars(self):
        # 11 chars even with all criteria → moderate
        short_all_types = "Abc1!Abc1!A"  # len=11
        result = TV.password_strength(short_all_types)
        assert result in ("moderate", "weak")

    def test_empty_is_weak(self):
        assert TV.password_strength("") == "weak"

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            TV.password_strength(12345)

    @pytest.mark.parametrize("pwd,expected", [
        ("Tr0ub4dor&3!XY", "strong"),
        ("Hello123", "moderate"),
        ("pass", "weak"),
        ("ALLCAPS12!", "moderate"),
    ])
    def test_parametrized_cases(self, pwd, expected):
        assert TV.password_strength(pwd) == expected


# =========================================================================
# is_valid_ipv4
# =========================================================================

class TestIsValidIpv4:
    def test_valid_address(self):
        assert TV.is_valid_ipv4("192.168.1.1") is True

    def test_localhost(self):
        assert TV.is_valid_ipv4("127.0.0.1") is True

    def test_broadcast(self):
        assert TV.is_valid_ipv4("255.255.255.255") is True

    def test_all_zeros(self):
        assert TV.is_valid_ipv4("0.0.0.0") is True

    def test_out_of_range_octet(self):
        assert TV.is_valid_ipv4("256.0.0.1") is False

    def test_negative_octet(self):
        assert TV.is_valid_ipv4("-1.0.0.1") is False

    def test_too_few_octets(self):
        assert TV.is_valid_ipv4("192.168.1") is False

    def test_too_many_octets(self):
        assert TV.is_valid_ipv4("192.168.1.1.1") is False

    def test_leading_zeros_rejected(self):
        assert TV.is_valid_ipv4("192.168.01.1") is False

    def test_letters_rejected(self):
        assert TV.is_valid_ipv4("abc.def.ghi.jkl") is False

    def test_empty_string_rejected(self):
        assert TV.is_valid_ipv4("") is False

    def test_raises_for_non_string(self):
        with pytest.raises(TypeError):
            TV.is_valid_ipv4(192)

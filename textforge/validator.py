"""
TextValidator: Pattern-based validation utilities for common string formats.
"""

import re
from typing import Optional


class TextValidator:
    """
    Provides static validation methods that return True/False.
    Never raises on normal input; reserved errors are for type mismatches only.
    """

    # ------------------------------------------------------------------
    # Email
    # ------------------------------------------------------------------

    _EMAIL_RE = re.compile(
        r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    )

    @classmethod
    def is_valid_email(cls, value: str) -> bool:
        """Return True if value looks like a valid email address."""
        if not isinstance(value, str):
            raise TypeError("value must be str")
        return bool(cls._EMAIL_RE.match(value.strip()))

    # ------------------------------------------------------------------
    # URL
    # ------------------------------------------------------------------

    _URL_RE = re.compile(
        r"^(https?|ftp)://"
        r"(([a-zA-Z0-9\-]+\.)+[a-zA-Z]{2,}|localhost)"
        r"(:\d+)?(/[^\s]*)?$"
    )

    @classmethod
    def is_valid_url(cls, value: str) -> bool:
        """Return True if value is a well-formed http/https/ftp URL."""
        if not isinstance(value, str):
            raise TypeError("value must be str")
        return bool(cls._URL_RE.match(value.strip()))

    # ------------------------------------------------------------------
    # Numeric / alphanumeric
    # ------------------------------------------------------------------

    @staticmethod
    def is_integer_string(value: str) -> bool:
        """Return True if value represents a (possibly negative) integer."""
        if not isinstance(value, str):
            raise TypeError("value must be str")
        return bool(re.match(r"^-?\d+$", value.strip()))

    @staticmethod
    def is_float_string(value: str) -> bool:
        """Return True if value represents a floating-point number."""
        if not isinstance(value, str):
            raise TypeError("value must be str")
        try:
            float(value.strip())
            return True
        except ValueError:
            return False

    @staticmethod
    def is_alphanumeric(value: str, allow_spaces: bool = False) -> bool:
        """Return True if value contains only letters and digits."""
        if not isinstance(value, str):
            raise TypeError("value must be str")
        if allow_spaces:
            return all(c.isalnum() or c.isspace() for c in value)
        return value.isalnum()

    # ------------------------------------------------------------------
    # Password strength
    # ------------------------------------------------------------------

    @staticmethod
    def password_strength(password: str) -> str:
        """
        Categorize password strength as 'weak', 'moderate', or 'strong'.

        Rules:
            strong:   >= 12 chars, upper, lower, digit, special char
            moderate: >= 8 chars, upper, lower, digit  OR  meets 3 of 4 strong criteria
            weak:     anything else
        """
        if not isinstance(password, str):
            raise TypeError("password must be str")

        has_upper = bool(re.search(r"[A-Z]", password))
        has_lower = bool(re.search(r"[a-z]", password))
        has_digit = bool(re.search(r"\d", password))
        has_special = bool(re.search(r"[^A-Za-z0-9]", password))
        length = len(password)

        criteria_met = sum([has_upper, has_lower, has_digit, has_special])

        if length >= 12 and criteria_met == 4:
            return "strong"
        if length >= 8 and criteria_met >= 3:
            return "moderate"
        return "weak"

    # ------------------------------------------------------------------
    # IPv4
    # ------------------------------------------------------------------

    @staticmethod
    def is_valid_ipv4(value: str) -> bool:
        """Return True if value is a valid IPv4 address."""
        if not isinstance(value, str):
            raise TypeError("value must be str")
        parts = value.strip().split(".")
        if len(parts) != 4:
            return False
        for part in parts:
            if not part.isdigit():
                return False
            if not (0 <= int(part) <= 255):
                return False
            if len(part) > 1 and part[0] == "0":
                return False  # no leading zeros
        return True

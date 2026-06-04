"""
TextTransformer: Deterministic text transformations and formatting utilities.
"""

import re
import unicodedata
from typing import List, Optional


class TextTransformer:
    """
    Applies reversible and irreversible transformations to strings.
    All methods are pure functions (static/class methods) — no state held.
    """

    # ------------------------------------------------------------------
    # Case transformations
    # ------------------------------------------------------------------

    @staticmethod
    def to_snake_case(text: str) -> str:
        """
        Convert a CamelCase or space-separated string to snake_case.

        Examples:
            'HelloWorld'  -> 'hello_world'
            'Hello World' -> 'hello_world'
        """
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        # Insert underscore before uppercase letters following lowercase
        s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text)
        # Replace spaces/hyphens with underscore
        s = re.sub(r"[\s\-]+", "_", s)
        return s.lower()

    @staticmethod
    def to_camel_case(text: str) -> str:
        """
        Convert snake_case or space-separated string to camelCase.

        Examples:
            'hello_world' -> 'helloWorld'
            'hello world' -> 'helloWorld'
        """
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        parts = re.split(r"[\s_\-]+", text)
        if not parts:
            return text
        return parts[0].lower() + "".join(p.capitalize() for p in parts[1:])

    @staticmethod
    def to_title_case(text: str) -> str:
        """
        Title-case a string, keeping small words (a, an, the, of, …) lowercase
        unless they are the first or last word.
        """
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        SMALL = {"a", "an", "the", "and", "but", "or", "for", "nor",
                 "as", "at", "by", "for", "in", "of", "on", "to", "up"}
        words = text.split()
        result = []
        for i, word in enumerate(words):
            if i == 0 or i == len(words) - 1 or word.lower() not in SMALL:
                result.append(word.capitalize())
            else:
                result.append(word.lower())
        return " ".join(result)

    # ------------------------------------------------------------------
    # Normalization
    # ------------------------------------------------------------------

    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """Replace any sequence of whitespace characters with a single space and strip."""
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        return re.sub(r"\s+", " ", text).strip()

    @staticmethod
    def remove_punctuation(text: str, keep: str = "") -> str:
        """
        Remove punctuation characters from text.

        Args:
            text: Input string.
            keep: String of punctuation characters to keep.
        """
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        result = []
        for ch in text:
            cat = unicodedata.category(ch)
            # Remove punctuation (P*) and symbols (S*) unless kept
            if (cat.startswith("P") or cat.startswith("S")) and ch not in keep:
                continue
            result.append(ch)
        return "".join(result)

    @staticmethod
    def slugify(text: str) -> str:
        """
        Convert text to a URL-safe slug.

        Example: 'Hello, World! 2024' -> 'hello-world-2024'
        """
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        # Normalize unicode to ASCII
        text = unicodedata.normalize("NFKD", text)
        text = text.encode("ascii", "ignore").decode("ascii")
        text = text.lower()
        text = re.sub(r"[^\w\s-]", "", text)
        text = re.sub(r"[\s_]+", "-", text).strip("-")
        return text

    # ------------------------------------------------------------------
    # Truncation / padding
    # ------------------------------------------------------------------

    @staticmethod
    def truncate(text: str, max_length: int, suffix: str = "...") -> str:
        """
        Truncate text to max_length characters, appending suffix if truncated.

        Raises:
            ValueError: If max_length < len(suffix).
        """
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        if max_length < 0:
            raise ValueError("max_length must be non-negative")
        if len(suffix) > max_length:
            raise ValueError("max_length must be >= len(suffix)")
        if len(text) <= max_length:
            return text
        return text[: max_length - len(suffix)] + suffix

    @staticmethod
    def center_pad(text: str, width: int, fill: str = " ") -> str:
        """Center text within a field of given width using fill character."""
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        if len(fill) != 1:
            raise ValueError("fill must be a single character")
        return text.center(width, fill)

    # ------------------------------------------------------------------
    # Reversal / palindrome
    # ------------------------------------------------------------------

    @staticmethod
    def reverse(text: str) -> str:
        """Return the reversed string."""
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        return text[::-1]

    @staticmethod
    def is_palindrome(text: str, ignore_case: bool = True,
                      ignore_spaces: bool = True) -> bool:
        """
        Check whether text is a palindrome.

        Args:
            ignore_case: Case-insensitive comparison.
            ignore_spaces: Strip whitespace before comparison.
        """
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        cleaned = text
        if ignore_spaces:
            cleaned = re.sub(r"\s+", "", cleaned)
        if ignore_case:
            cleaned = cleaned.lower()
        return cleaned == cleaned[::-1]

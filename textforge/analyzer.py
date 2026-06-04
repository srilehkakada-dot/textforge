"""
TextAnalyzer: Provides statistical and linguistic analysis of text.
"""

import re
from collections import Counter
from typing import Dict, List, Optional


class TextAnalyzer:
    """
    Analyzes text for word frequency, readability, and linguistic properties.

    Args:
        text (str): The input text to analyze.

    Raises:
        TypeError: If text is not a string.
        ValueError: If text is empty.
    """

    def __init__(self, text: str) -> None:
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}")
        if not text.strip():
            raise ValueError("Text must not be empty or whitespace-only")
        self._text = text

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def text(self) -> str:
        return self._text

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def word_count(self) -> int:
        """Return the number of words in the text."""
        return len(self._tokenize())

    def sentence_count(self) -> int:
        """Return the number of sentences (split on '.', '!', '?')."""
        sentences = re.split(r"[.!?]+", self._text)
        return len([s for s in sentences if s.strip()])

    def char_count(self, include_spaces: bool = True) -> int:
        """Return the character count, optionally excluding whitespace."""
        if include_spaces:
            return len(self._text)
        return sum(1 for c in self._text if not c.isspace())

    def word_frequency(self, top_n: Optional[int] = None) -> Dict[str, int]:
        """
        Return a dictionary of {word: count} sorted by frequency descending.

        Args:
            top_n: If provided, return only the top N most frequent words.
        """
        words = [w.lower() for w in self._tokenize()]
        freq = dict(Counter(words).most_common(top_n))
        return freq

    def average_word_length(self) -> float:
        """Return the mean character length of all words."""
        words = self._tokenize()
        if not words:
            return 0.0
        return sum(len(w) for w in words) / len(words)

    def unique_words(self) -> List[str]:
        """Return a sorted list of unique lowercase words."""
        return sorted(set(w.lower() for w in self._tokenize()))

    def flesch_reading_ease(self) -> float:
        """
        Compute the Flesch Reading Ease score.
        Higher = easier to read (0–100 scale, roughly).
        Formula: 206.835 - 1.015*(words/sentences) - 84.6*(syllables/words)
        """
        words = self._tokenize()
        num_words = len(words)
        num_sentences = self.sentence_count()
        if num_words == 0 or num_sentences == 0:
            return 0.0
        num_syllables = sum(self._count_syllables(w) for w in words)
        score = (
            206.835
            - 1.015 * (num_words / num_sentences)
            - 84.6 * (num_syllables / num_words)
        )
        return round(score, 2)

    def most_common_word(self) -> Optional[str]:
        """Return the single most common word, or None if text is empty."""
        freq = self.word_frequency(top_n=1)
        return next(iter(freq), None)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _tokenize(self) -> List[str]:
        """Split text into alphabetic word tokens."""
        return re.findall(r"[A-Za-z']+", self._text)

    @staticmethod
    def _count_syllables(word: str) -> int:
        """Heuristic syllable counter (for English words)."""
        word = word.lower().strip("'")
        if not word:
            return 0
        vowels = "aeiouy"
        count = 0
        prev_vowel = False
        for ch in word:
            is_vowel = ch in vowels
            if is_vowel and not prev_vowel:
                count += 1
            prev_vowel = is_vowel
        # Silent 'e' at end
        if word.endswith("e") and count > 1:
            count -= 1
        return max(1, count)

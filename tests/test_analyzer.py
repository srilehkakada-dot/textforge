"""
Tests for textforge.analyzer.TextAnalyzer
"""

import pytest
from textforge.analyzer import TextAnalyzer


# =========================================================================
# Fixtures
# =========================================================================

@pytest.fixture
def simple():
    return TextAnalyzer("The quick brown fox jumps over the lazy dog.")


@pytest.fixture
def multi_sentence():
    return TextAnalyzer(
        "She sells seashells by the seashore. "
        "How much wood would a woodchuck chuck? "
        "Peter Piper picked a peck of pickled peppers!"
    )


# =========================================================================
# Construction & validation
# =========================================================================

class TestConstruction:
    def test_valid_text_accepted(self):
        ta = TextAnalyzer("Hello world")
        assert ta.text == "Hello world"

    def test_raises_type_error_for_non_string(self):
        with pytest.raises(TypeError):
            TextAnalyzer(42)

    def test_raises_type_error_for_none(self):
        with pytest.raises(TypeError):
            TextAnalyzer(None)

    def test_raises_value_error_for_empty_string(self):
        with pytest.raises(ValueError):
            TextAnalyzer("")

    def test_raises_value_error_for_whitespace_only(self):
        with pytest.raises(ValueError):
            TextAnalyzer("   \t\n")

    def test_text_property_is_read_only(self):
        ta = TextAnalyzer("Hello")
        with pytest.raises(AttributeError):
            ta.text = "World"  # type: ignore


# =========================================================================
# word_count
# =========================================================================

class TestWordCount:
    def test_single_word(self):
        assert TextAnalyzer("Hello").word_count() == 1

    def test_multiple_words(self, simple):
        # "The quick brown fox jumps over the lazy dog" = 9 words
        assert simple.word_count() == 9

    def test_ignores_punctuation(self):
        assert TextAnalyzer("one, two, three!").word_count() == 3

    def test_handles_apostrophe_in_contractions(self):
        assert TextAnalyzer("I can't stop won't stop").word_count() == 5

    def test_numbers_not_counted(self):
        # Tokenizer uses [A-Za-z']+, so digits are not words
        assert TextAnalyzer("abc 123 def").word_count() == 2


# =========================================================================
# sentence_count
# =========================================================================

class TestSentenceCount:
    def test_single_sentence_period(self):
        assert TextAnalyzer("Hello world.").sentence_count() == 1

    def test_multiple_sentences(self, multi_sentence):
        assert multi_sentence.sentence_count() == 3

    def test_exclamation_and_question(self):
        assert TextAnalyzer("Wow! Really? Yes.").sentence_count() == 3

    def test_no_punctuation_counts_as_one_sentence(self):
        assert TextAnalyzer("no punctuation here").sentence_count() == 1

    def test_ellipsis_not_double_counted(self):
        ta = TextAnalyzer("Wait... really?")
        # "Wait" and "really" — ellipsis collapses into 1 split, then "really"
        assert ta.sentence_count() == 2


# =========================================================================
# char_count
# =========================================================================

class TestCharCount:
    def test_includes_spaces_by_default(self):
        assert TextAnalyzer("Hello World").char_count() == 11

    def test_excludes_spaces(self):
        assert TextAnalyzer("Hello World").char_count(include_spaces=False) == 10

    def test_empty_after_strip_raises(self):
        with pytest.raises(ValueError):
            TextAnalyzer("   ")


# =========================================================================
# word_frequency
# =========================================================================

class TestWordFrequency:
    def test_basic_frequency(self):
        ta = TextAnalyzer("cat cat dog cat dog bird")
        freq = ta.word_frequency()
        assert freq["cat"] == 3
        assert freq["dog"] == 2
        assert freq["bird"] == 1

    def test_case_insensitive(self):
        ta = TextAnalyzer("The the THE")
        freq = ta.word_frequency()
        assert freq["the"] == 3

    def test_top_n_limits_results(self):
        ta = TextAnalyzer("a a a b b c d e f g")
        freq = ta.word_frequency(top_n=2)
        assert len(freq) == 2
        assert "a" in freq
        assert "b" in freq

    def test_top_n_zero_returns_empty(self):
        ta = TextAnalyzer("hello world")
        assert ta.word_frequency(top_n=0) == {}


# =========================================================================
# average_word_length
# =========================================================================

class TestAverageWordLength:
    def test_uniform_words(self):
        # "cat dog hat" — all length 3
        ta = TextAnalyzer("cat dog hat")
        assert ta.average_word_length() == pytest.approx(3.0)

    def test_mixed_lengths(self):
        # "a" (1) + "hello" (5) = 6 / 2 = 3.0
        ta = TextAnalyzer("a hello")
        assert ta.average_word_length() == pytest.approx(3.0)

    def test_returns_float(self, simple):
        result = simple.average_word_length()
        assert isinstance(result, float)


# =========================================================================
# unique_words
# =========================================================================

class TestUniqueWords:
    def test_returns_sorted_list(self):
        ta = TextAnalyzer("banana apple cherry apple")
        assert ta.unique_words() == ["apple", "banana", "cherry"]

    def test_case_normalized(self):
        ta = TextAnalyzer("Hello HELLO hello")
        assert ta.unique_words() == ["hello"]

    def test_single_word(self):
        ta = TextAnalyzer("lonely")
        assert ta.unique_words() == ["lonely"]


# =========================================================================
# flesch_reading_ease
# =========================================================================

class TestFleschReadingEase:
    def test_returns_float(self, simple):
        score = simple.flesch_reading_ease()
        assert isinstance(score, float)

    def test_simple_text_scores_higher(self):
        easy = TextAnalyzer("I like cats. Cats are fun. Fun fun fun.")
        hard = TextAnalyzer(
            "The implementation of sophisticated algorithms necessitates "
            "comprehensive understanding of computational complexity theory."
        )
        assert easy.flesch_reading_ease() > hard.flesch_reading_ease()

    def test_score_is_reasonable(self, simple):
        score = simple.flesch_reading_ease()
        # Flesch scores typically between -20 and 120 for real text
        assert -20 <= score <= 120


# =========================================================================
# most_common_word
# =========================================================================

class TestMostCommonWord:
    def test_returns_most_frequent(self):
        ta = TextAnalyzer("the the the a a b")
        assert ta.most_common_word() == "the"

    def test_returns_string(self, simple):
        result = simple.most_common_word()
        assert isinstance(result, str)

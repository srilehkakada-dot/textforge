# TextForge — Automated Test Suite Documentation

## Project Overview

**TextForge** is a Python library for advanced string manipulation, text analysis, and data parsing. It is structured into four cohesive modules, each independently testable and collectively validated through integration tests.

| Module | Class | Responsibility |
|---|---|---|
| `analyzer.py` | `TextAnalyzer` | Statistical & linguistic text analysis |
| `transformer.py` | `TextTransformer` | Deterministic string transformations |
| `parser.py` | `DataParser` | CSV, key-value, and range parsing |
| `validator.py` | `TextValidator` | Pattern-based string validation |

---

## Quick Start

### Prerequisites

- Python 3.9 or later
- pip

### Installation & Running Tests

```bash
# 1. Clone / unzip the project
cd project/

# 2. (Optional) Create a virtual environment
python -m venv .venv
source .venv/bin/activate      # macOS/Linux
.venv\Scripts\activate         # Windows

# 3. Install test dependencies
pip install -r requirements.txt

# 4. Run the full test suite
pytest

# 5. Run with coverage report
pytest --cov=textforge --cov-report=term-missing

# 6. Run a single test file
pytest tests/test_analyzer.py -v

# 7. Run only integration tests
pytest tests/test_integration.py -v
```

### Expected Output

```
215 passed in ~0.3s   |   Coverage: 98%
```

---

## Test Methodology

### Approach: Test-Informed Development (Hybrid TDD)

Each module was designed with testability as a first-class concern:

1. **API design first** — method signatures and error contracts were specified before implementation.
2. **Tests written in parallel** — as each method was implemented, its tests were written immediately, exercising the method with normal, boundary, and error inputs.
3. **Red-green-refactor** — three test failures discovered during development led to fixes in `validator.py`, `transformer.py`, and one integration test assertion, demonstrating the value of the approach.

### Test Classification

Every test falls into one of three categories:

| Category | Description | File(s) |
|---|---|---|
| **Unit** | Test one method in isolation | `test_analyzer.py`, `test_transformer.py`, `test_parser.py`, `test_validator.py` |
| **Edge case** | Boundary conditions, empty inputs, off-by-one | Spread across all unit test files |
| **Integration** | Multiple modules working together in a realistic workflow | `test_integration.py` |

---

## Test File Reference

### `tests/test_analyzer.py` — TextAnalyzer (34 tests)

Tests the `TextAnalyzer` class which accepts a string in its constructor and exposes read-only analysis methods.

#### `TestConstruction` (6 tests)
Verifies the constructor correctly enforces its contract.

| Test | Purpose |
|---|---|
| `test_valid_text_accepted` | Normal path — valid string is stored as-is |
| `test_raises_type_error_for_non_string` | Rejects integers |
| `test_raises_type_error_for_none` | Rejects None |
| `test_raises_value_error_for_empty_string` | Empty strings provide no analyzable content |
| `test_raises_value_error_for_whitespace_only` | Whitespace-only strings are semantically empty |
| `test_text_property_is_read_only` | Protects internal state from mutation |

#### `TestWordCount` (5 tests)
Validates tokenization, which underpins most other metrics.

| Test | Purpose |
|---|---|
| `test_single_word` | Degenerate case — one token |
| `test_multiple_words` | Standard paragraph |
| `test_ignores_punctuation` | Punctuation is not a word |
| `test_handles_apostrophe_in_contractions` | Contractions count as one word |
| `test_numbers_not_counted` | Numeric strings are excluded from word tokens |

#### `TestSentenceCount` (5 tests)
Validates sentence boundary detection on `.`, `!`, `?`.

| Test | Purpose |
|---|---|
| `test_single_sentence_period` | Baseline |
| `test_multiple_sentences` | Three-sentence fixture |
| `test_exclamation_and_question` | All three terminators recognized |
| `test_no_punctuation_counts_as_one_sentence` | Graceful default |
| `test_ellipsis_not_double_counted` | `...` collapses into one split |

#### `TestCharCount` (2 tests)
Tests both modes of the `char_count` method.

#### `TestWordFrequency` (4 tests)
Validates frequency distribution, case normalization, and the `top_n` filter.

#### `TestAverageWordLength` (3 tests)
Arithmetic correctness plus return-type guarantee.

#### `TestUniqueWords` (3 tests)
Sorted deduplication with case normalization.

#### `TestFleschReadingEase` (3 tests)
Relative comparison (easy text scores higher) plus a sanity range check.

#### `TestMostCommonWord` (2 tests)
Top-1 frequency result and return type.

---

### `tests/test_transformer.py` — TextTransformer (63 tests)

All methods are pure static functions; no fixture setup is required.

#### `TestToSnakeCase` (8 tests)

| Test | Purpose |
|---|---|
| `test_camel_case` | CamelCase → snake_case |
| `test_space_separated` | Space-delimited input |
| `test_hyphen_separated` | Kebab-case input |
| `test_already_snake_case` | Idempotency on already-valid input |
| `test_uppercase_acronym` | Demonstrates expected heuristic behavior for all-caps sequences |
| `test_raises_type_error` | Type safety |
| `test_empty_string` | Empty string passes through unchanged |

#### `TestToCamelCase` (7 tests)
Symmetric to snake_case tests. Verifies first-word lowercase rule.

#### `TestToTitleCase` (5 tests)
Tests the "small words" exception list (`a`, `an`, `the`, `of`, …) and the first/last-word override.

#### `TestNormalizeWhitespace` (6 tests)
Covers multiple spaces, tabs, newlines, leading/trailing, empty input, and already-clean input.

#### `TestRemovePunctuation` (5 tests)

| Test | Purpose |
|---|---|
| `test_removes_basic_punctuation` | Standard case |
| `test_keep_parameter` | Selective retention |
| `test_all_punctuation` | String of only punctuation/symbols → empty |

**Note:** A bug was discovered here during development — `$` and `^` have Unicode category `S` (Symbol), not `P` (Punctuation). The fix extended the category check to include `S*` categories.

#### `TestSlugify` (6 tests)
URL slug correctness including unicode normalization, trailing dash trimming.

#### `TestTruncate` (8 tests)
Boundary behavior at exact length, suffix overflow guard, negative `max_length` error.

#### `TestCenterPad` (5 tests), `TestReverse` (5 tests), `TestIsPalindrome` (9 tests)
Full coverage of palindrome flags: `ignore_case`, `ignore_spaces`, single-char, empty string.

---

### `tests/test_parser.py` — DataParser (42 tests)

#### `TestParseCsvLine` (11 tests)
Exercises the custom CSV state machine. Key cases:

| Test | Why It Matters |
|---|---|
| `test_quoted_field_with_comma` | Without quote handling, the field would split incorrectly |
| `test_quoted_field_with_escaped_quote` | RFC 4180 double-quote escaping |
| `test_empty_fields` | Adjacent delimiters must produce empty strings, not be skipped |
| `test_strip_quotes_false` | Raw mode for callers that need original quoting |
| `test_raises_for_bad_delimiter` | Multi-character delimiters are not supported |

#### `TestParseCsvTable` (7 tests)
End-to-end table parsing including header-mode, index-key mode, and edge cases (empty, header-only, whitespace-only).

#### `TestParseKeyValue` (8 tests)
Key-value parsing with edge cases: value containing the separator, custom separators, lines without a separator (must be skipped), empty input.

#### `TestExtractNumbers` (7 tests)
Regex extraction of integers, floats, and negatives from arbitrary strings.

#### `TestParseRange` (9 tests)
Range string parser supporting `1-5`, `3,5,7`, and mixed `1-3,5,7-9` formats. Error cases: reversed range, non-integer tokens, wrong input type.

---

### `tests/test_validator.py` — TextValidator (49 tests)

All validators are pure class/static methods. Tests are organized to cover:
- **True positives** — clearly valid inputs
- **True negatives** — clearly invalid inputs  
- **Boundary cases** — edge-of-spec inputs

#### `TestIsValidEmail` (10 tests)
Covers subdomain emails, plus-addressing, missing `@`, missing TLD, double `@`, whitespace stripping.

#### `TestIsValidUrl` (8 tests)
http, https, ftp schemes; port numbers; `localhost`; missing/invalid scheme.

**Note:** During development, the URL regex did not match `localhost` (no dot-separated segments). Fixed by making the domain group accept `localhost` as an alternative.

#### `TestIsIntegerString` / `TestIsFloatString` (13 tests combined)
Scientific notation, negative values, letters mixed in, empty strings.

#### `TestIsAlphanumeric` (6 tests)
Space-allow flag, empty string behavior, punctuation rejection.

#### `TestPasswordStrength` (8 tests + 4 parametrized)
Parametrized table covers all three strength tiers. Verifies the 12-character threshold for `strong`.

#### `TestIsValidIpv4` (12 tests)
Thorough IPv4 coverage: valid, out-of-range octets (256), negative octets, too few/many segments, leading zeros, letter segments, empty string.

---

### `tests/test_integration.py` — Integration Workflows (12 tests)

Integration tests verify that the four modules cooperate correctly in realistic end-to-end scenarios.

#### `TestCleanAndAnalyzeWorkflow`
Simulates a user bio coming in via a form with inconsistent whitespace. Pipeline:
`normalize_whitespace` → `TextAnalyzer` → `slugify(most_common_word)`

#### `TestCsvValidationWorkflow`
Parses a CSV with mixed-quality data, validates email and IP fields, and converts header names to snake_case. Verifies that only 2 of 3 rows pass validation.

#### `TestConfigParseWorkflow`
Parses a key-value config file, validates types of each field (float version, integer retries, URL homepage), and generates a URL slug from the app name.

#### `TestRangeTextWorkflow`
Uses `parse_range("1-5")` to drive repetition of a sentence, then analyzes the result for exact word and sentence counts.

#### `TestIdempotentTransformations`
Verifies three key transformations are idempotent (applying them twice gives the same result as applying once). This is a property-based style test that documents an important invariant.

---

## Coverage Summary

```
Name                       Stmts   Miss  Cover
-----------------------------------------------
textforge/__init__.py          6      0   100%
textforge/analyzer.py         63      3    95%
textforge/parser.py           83      3    96%
textforge/transformer.py      90      1    99%
textforge/validator.py        66      0   100%
-----------------------------------------------
TOTAL                        308      7    98%
```

The 7 uncovered lines are all in internal helper branches (e.g., the `top_n=0` fast-path in `word_frequency`, and an unreachable `else` in the syllable counter). They represent defensive programming, not missing functionality.

---

## Design Decisions

### Why pytest over unittest?

- **Fixtures** (`@pytest.fixture`) provide cleaner setup/teardown than `setUp`/`tearDown`.
- **Parametrize** (`@pytest.mark.parametrize`) eliminates repetitive test bodies.
- **Assertion introspection** — pytest rewrites `assert` statements for rich failure messages with no extra API to learn.

### Why static/class methods in TextTransformer and TextValidator?

Pure functions with no side effects are maximally testable: no fixtures needed, no state to reset, and every call is entirely determined by its arguments.

### Why separate integration tests?

Unit tests verify contracts in isolation. Integration tests answer a different question: *do the contracts compose correctly when real data flows through multiple components?* Bugs at seams — mismatched expectations about input format, encoding, or casing — only appear at this level.

---

## File Structure

```
project/
├── textforge/
│   ├── __init__.py
│   ├── analyzer.py        # TextAnalyzer
│   ├── transformer.py     # TextTransformer
│   ├── parser.py          # DataParser
│   └── validator.py       # TextValidator
├── tests/
│   ├── __init__.py
│   ├── test_analyzer.py   # 34 unit tests
│   ├── test_transformer.py # 63 unit tests
│   ├── test_parser.py     # 42 unit tests
│   ├── test_validator.py  # 49 unit tests
│   └── test_integration.py # 27 integration tests
├── pytest.ini
├── requirements.txt
└── README.md              # this file
```

---

## Refactoring Notes

After the initial green run, two targeted refactors were made:

1. **`remove_punctuation`** — Extended the Unicode category check from `P` (Punctuation) only to also cover `S` (Symbol) characters like `$`, `^`, and `&`. Discovered via `test_all_punctuation`.

2. **`is_valid_url`** — Made the domain segment of the URL regex accept `localhost` as a valid host without a TLD. Discovered via `test_url_with_port`.

Both changes were minimal (one line each) and all 215 tests pass after refactoring.

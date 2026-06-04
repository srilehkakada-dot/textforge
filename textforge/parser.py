"""
DataParser: Lightweight parsers for CSV-like text, key-value pairs, and simple expressions.
"""

import re
from typing import Any, Dict, List, Optional


class DataParser:
    """
    Collection of static parsing utilities for structured text.
    """

    # ------------------------------------------------------------------
    # CSV / delimited text
    # ------------------------------------------------------------------

    @staticmethod
    def parse_csv_line(line: str, delimiter: str = ",",
                       strip_quotes: bool = True) -> List[str]:
        """
        Parse a single CSV line into a list of string fields.

        Handles quoted fields that may contain the delimiter.

        Args:
            line: The raw CSV line.
            delimiter: Field separator (default ',').
            strip_quotes: Remove surrounding double-quotes from fields.

        Raises:
            TypeError: If inputs have wrong type.
            ValueError: If delimiter is not a single character.
        """
        if not isinstance(line, str):
            raise TypeError("line must be str")
        if not isinstance(delimiter, str) or len(delimiter) != 1:
            raise ValueError("delimiter must be a single character")

        fields: List[str] = []
        current: List[str] = []
        in_quotes = False

        i = 0
        while i < len(line):
            ch = line[i]
            if ch == '"':
                if in_quotes and i + 1 < len(line) and line[i + 1] == '"':
                    # Escaped quote inside quoted field
                    current.append('"')
                    i += 2
                    continue
                in_quotes = not in_quotes
                if not strip_quotes:
                    current.append(ch)
            elif ch == delimiter and not in_quotes:
                fields.append("".join(current))
                current = []
            else:
                current.append(ch)
            i += 1

        fields.append("".join(current))
        return fields

    @staticmethod
    def parse_csv_table(text: str, delimiter: str = ",",
                        has_header: bool = True) -> List[Dict[str, str]]:
        """
        Parse multi-line CSV text into a list of dicts (one per row).

        Args:
            text: Multi-line CSV string.
            delimiter: Field separator.
            has_header: If True, first row is used as column names.

        Returns:
            List of dicts mapping column names to values.
            If has_header=False, keys are '0', '1', '2', …
        """
        lines = [ln for ln in text.splitlines() if ln.strip()]
        if not lines:
            return []

        parsed = [DataParser.parse_csv_line(ln, delimiter) for ln in lines]

        if has_header:
            headers = parsed[0]
            return [
                dict(zip(headers, row)) for row in parsed[1:]
            ]
        else:
            width = max(len(row) for row in parsed)
            headers = [str(i) for i in range(width)]
            return [dict(zip(headers, row)) for row in parsed]

    # ------------------------------------------------------------------
    # Key-value pairs
    # ------------------------------------------------------------------

    @staticmethod
    def parse_key_value(text: str, pair_sep: str = "\n",
                        kv_sep: str = "=") -> Dict[str, str]:
        """
        Parse a block of key=value pairs.

        Example input:
            name=Alice
            age=30
            city=New York

        Args:
            text: Block of text containing key-value pairs.
            pair_sep: Separator between pairs (default newline).
            kv_sep: Separator between key and value (default '=').
        """
        if not isinstance(text, str):
            raise TypeError("text must be str")
        result: Dict[str, str] = {}
        for pair in text.split(pair_sep):
            pair = pair.strip()
            if not pair or kv_sep not in pair:
                continue
            key, _, value = pair.partition(kv_sep)
            result[key.strip()] = value.strip()
        return result

    # ------------------------------------------------------------------
    # Simple numeric expressions
    # ------------------------------------------------------------------

    @staticmethod
    def extract_numbers(text: str) -> List[float]:
        """
        Extract all numeric values (int or float, including negatives)
        from a string.

        Example: 'I have 3 cats and 1.5 dogs' -> [3.0, 1.5]
        """
        if not isinstance(text, str):
            raise TypeError("text must be str")
        matches = re.findall(r"-?\d+(?:\.\d+)?", text)
        return [float(m) for m in matches]

    @staticmethod
    def parse_range(range_str: str) -> List[int]:
        """
        Parse a human-readable integer range string into a list of ints.

        Supports:
            '1-5'       -> [1, 2, 3, 4, 5]
            '3,5,7'     -> [3, 5, 7]
            '1-3,5,7-9' -> [1, 2, 3, 5, 7, 8, 9]

        Raises:
            ValueError: If the format cannot be parsed or start > end in a range.
        """
        if not isinstance(range_str, str):
            raise TypeError("range_str must be str")
        result: List[int] = []
        for part in range_str.split(","):
            part = part.strip()
            if "-" in part:
                bounds = part.split("-")
                if len(bounds) != 2:
                    raise ValueError(f"Invalid range segment: '{part}'")
                try:
                    start, end = int(bounds[0]), int(bounds[1])
                except ValueError:
                    raise ValueError(f"Non-integer bounds in segment: '{part}'")
                if start > end:
                    raise ValueError(
                        f"Range start ({start}) > end ({end}) in segment: '{part}'"
                    )
                result.extend(range(start, end + 1))
            else:
                try:
                    result.append(int(part))
                except ValueError:
                    raise ValueError(f"Non-integer value: '{part}'")
        return result

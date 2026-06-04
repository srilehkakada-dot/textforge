"""
TextForge - A Python library for advanced string manipulation, text analysis,
and data parsing. Designed for testability and clarity.
"""

from .analyzer import TextAnalyzer
from .transformer import TextTransformer
from .parser import DataParser
from .validator import TextValidator

__all__ = ["TextAnalyzer", "TextTransformer", "DataParser", "TextValidator"]
__version__ = "1.0.0"

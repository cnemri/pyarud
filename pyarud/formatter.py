"""
Backward-compatibility shim for pyarud.formatter -> pyarud.formatters.console.
"""

from .formatters.console import Lang, Style, format_poem_report, format_verse_report

__all__ = [
    "Lang",
    "Style",
    "format_poem_report",
    "format_verse_report",
]

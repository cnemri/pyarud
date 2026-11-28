"""
Formatters subpackage for reporting, console, compact, and Markdown display.
"""

from .console import Lang, Style, format_poem_report, format_verse_report

__all__ = [
    "Lang",
    "Style",
    "format_poem_report",
    "format_verse_report",
]

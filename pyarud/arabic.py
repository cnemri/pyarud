"""
Backward-compatibility shim for pyarud.arabic -> pyarud.core.arabic.
"""

from .core.arabic import (
    is_arabic_letter,
    is_haraka,
    is_long_vowel,
    is_moon_letter,
    is_shadda,
    is_sukun,
    is_sun_letter,
    is_tanween,
    normalize_ligatures,
    normalize_orthography,
    normalize_spaces,
    strip_punctuation,
    strip_tashkeel,
    strip_tatweel,
    tashkeel_ratio,
    validate_tashkeel,
)

__all__ = [
    "is_arabic_letter",
    "is_haraka",
    "is_long_vowel",
    "is_moon_letter",
    "is_shadda",
    "is_sukun",
    "is_sun_letter",
    "is_tanween",
    "normalize_ligatures",
    "normalize_orthography",
    "normalize_spaces",
    "strip_punctuation",
    "strip_tashkeel",
    "strip_tatweel",
    "tashkeel_ratio",
    "validate_tashkeel",
]

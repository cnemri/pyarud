"""
Unit Tests for Zero-Dependency Arabic Text Normalization, Tashkeel Validation, and Utilities.
"""

from __future__ import annotations

import pytest

from pyarud.core.arabic import (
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
from pyarud.exceptions import TashkeelError


def test_strip_tashkeel() -> None:
    text = "بِسْمِ اللَّـهِ الرَّحْمَـٰنِ الرَّحِيمِ"
    clean = strip_tashkeel(text)
    assert "ِ" not in clean
    assert "ّ" not in clean
    assert "ْ" not in clean
    assert "َ" not in clean
    assert "ٰ" not in clean
    assert "ـ" in clean or "بسم" in clean

    kept = strip_tashkeel("شَدَّ", keep_shadda=True)
    assert kept == "شدّ"


def test_strip_tatweel() -> None:
    text = "شِــــعْــــرٌ"
    clean = strip_tatweel(text)
    assert "ـ" not in clean
    assert clean == "شِعْرٌ"


def test_strip_punctuation() -> None:
    text = "«قَالَ الشَّاعِرُ: هَلْ غَادَرَ الشُّعَرَاءُ؟!»"
    clean = strip_punctuation(text)
    assert "«" not in clean
    assert "»" not in clean
    assert ":" not in clean
    assert "؟" not in clean
    assert "!" not in clean
    assert clean == "قَالَ الشَّاعِرُ هَلْ غَادَرَ الشُّعَرَاءُ"

    # Unicode punctuation & space-preserving replacement
    spaced = normalize_spaces(strip_punctuation("قَالَ:السَّلَامُ…—«نَعَمْ»", replace_with_space=True))
    assert spaced == "قَالَ السَّلَامُ نَعَمْ"


def test_normalize_orthography() -> None:
    text = "أحمد وإبراهيم مع آمنة والفتى"
    norm = normalize_orthography(text, normalize_alef=True, normalize_maksura=True)
    assert "أ" not in norm
    assert "إ" not in norm
    assert "آ" not in norm
    assert "ى" not in norm
    assert norm == "احمد وابراهيم مع امنة والفتا"


def test_normalize_orthography_shadda_and_tanween_ordering() -> None:
    # Shadda after all short vowels and all three tanween marks -> shadda first
    assert normalize_orthography("حَق\u064c\u0651") == "حَق\u0651\u064c"
    assert normalize_orthography("حَق\u064d\u0651") == "حَق\u0651\u064d"
    assert normalize_orthography("حَق\u064b\u0651") == "حَق\u0651\u064b"
    assert normalize_orthography("شَد\u064e\u0651") == "شَد\u0651\u064e"

    # Alif/Maksura + Fathatan & redundant fatha cleanup
    assert normalize_orthography("كِتَاباً") == "كِتَابًا"
    assert normalize_orthography("كِتَابَاً") == "كِتَابًا"
    assert normalize_orthography("فَتَىً") == "فَتًى"


def test_normalize_orthography_quranic_and_dagger_alef() -> None:
    # Dagger alif on Alef Maksura must NOT produce double vowel (علىا)
    assert normalize_orthography("عَلَى\u0670") == "عَلَى"
    # Dagger alif on Waw (Uthmani الصَّلَوٰة -> الصَّلَاة)
    assert normalize_orthography("الصَّلَو\u0670ة") == "الصَّلَاة"
    # Standalone dagger alif -> Alif
    assert normalize_orthography("هَ\u0670ذَا") == "هَاذَا"
    # Uthmani sukun, small waw/yeh, and zero-width marks
    assert normalize_orthography("قَل\u06e1بٌ\u200c") == "قَلْبٌ"
    assert normalize_orthography("بِهِ\u06e6") == "بِهِي"
    assert normalize_orthography("لَهُ\u06e5") == "لَهُو"


def test_normalize_ligatures_and_keyboard_variants() -> None:
    assert normalize_ligatures("\ufefb") == "لا"
    assert normalize_ligatures("\ufef5") == "لآ"
    assert normalize_ligatures("\ufdf2") == "الله"
    # Persian/Urdu keyboard variants
    assert normalize_ligatures("کریم علی ہدی") == "كريم علي هدي"


def test_letter_classifiers() -> None:
    assert is_sun_letter("ت")
    assert is_sun_letter("ش")
    assert is_sun_letter("ن")
    assert not is_sun_letter("ق")
    assert not is_sun_letter("ب")

    # All 14 lunar letters including ج (previously missing)
    for moon in ("أ", "ب", "ج", "ح", "خ", "ع", "غ", "ف", "ق", "ك", "م", "ه", "و", "ي"):
        assert is_moon_letter(moon), f"Expected {moon!r} to be a moon letter"
    assert not is_moon_letter("ش")
    assert not is_moon_letter("ة")

    assert is_haraka("َ")
    assert is_haraka("ُ")
    assert is_haraka("ِ")
    assert not is_haraka("ً")

    assert is_tanween("ً")
    assert is_tanween("ٌ")
    assert is_tanween("ٍ")
    assert not is_tanween("َ")

    assert is_shadda("ّ")
    assert is_sukun("ْ")
    assert is_long_vowel("ا")
    assert is_long_vowel("ى")
    assert is_arabic_letter("ق")
    assert not is_arabic_letter(" ")


def test_validate_tashkeel() -> None:
    vocalized = "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ"
    undiacritized = "قفا نبك من ذكرى حبيب ومنزل"

    assert tashkeel_ratio(vocalized) > 0.85
    assert tashkeel_ratio(undiacritized) == 0.0
    assert validate_tashkeel(vocalized) is True
    assert validate_tashkeel(undiacritized) is False

    with pytest.raises(TashkeelError):
        validate_tashkeel(undiacritized, raise_on_error=True)

    assert validate_tashkeel("") is False
    with pytest.raises(TashkeelError):
        validate_tashkeel("", raise_on_error=True)

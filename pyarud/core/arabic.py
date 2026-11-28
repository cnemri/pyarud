"""
Zero-dependency Arabic Text Processing Utilities for PyArud.

Provides high-performance functions for stripping tashkeel, normalizing
ligatures and orthography, validating diacritization coverage, and classifying
Arabic characters.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Final

from ..exceptions import TashkeelError
from .constants import (
    ALEF,
    ALEF_HAMZA_ABOVE,
    ALEF_HAMZA_BELOW,
    ALEF_MADDA,
    ALEF_MAKSURA,
    ALL_PUNCTUATION,
    ALLAH_LIGATURE,
    DAGGER_ALEF,
    DAMMA,
    DAMMATAN,
    FARSI_KAF,
    FARSI_YEH,
    FATHA,
    FATHATAN,
    HARAKAT_SET,
    HEH,
    HEH_GOAL,
    KAF,
    KASRA,
    KASRATAN,
    LAM,
    LETTERS_SET,
    LONG_VOWELS_SET,
    MOON_LETTERS_SET,
    QURANIC_ANNOTATION_MARKS,
    SHADDA,
    SMALL_WAW,
    SMALL_YEH,
    SUKUN,
    SUN_LETTERS_SET,
    TANWEEN_SET,
    TASHKEEL_SET,
    TATWEEL,
    TEH_MARBUTA,
    UTHMANI_SUKUN,
    WASLA,
    WAW,
    YEH,
    ZERO_WIDTH_CHARS,
)

# Precompiled translation tables and regexes for maximum performance
_TASHKEEL_NO_SHADDA_TABLE: Final = str.maketrans(
    "", "", "".join(c for c in TASHKEEL_SET if c != SHADDA) + QURANIC_ANNOTATION_MARKS
)
_TASHKEEL_ALL_TABLE: Final = str.maketrans(
    "", "", "".join(TASHKEEL_SET) + QURANIC_ANNOTATION_MARKS
)
_TATWEEL_TABLE: Final = str.maketrans("", "", TATWEEL)
_PUNCTUATION_TABLE: Final = str.maketrans("", "", ALL_PUNCTUATION)
_PUNCTUATION_TO_SPACE_TABLE: Final = str.maketrans(
    {c: " " for c in ALL_PUNCTUATION}
)
_QURANIC_AND_ZW_TABLE: Final = str.maketrans(
    {
        **{c: "" for c in QURANIC_ANNOTATION_MARKS},
        **{c: "" for c in ZERO_WIDTH_CHARS},
        UTHMANI_SUKUN: SUKUN,
        SMALL_WAW: WAW,
        SMALL_YEH: YEH,
    }
)
_LIGATURE_TABLE: Final = str.maketrans(
    {
        "\ufefb": LAM + ALEF,
        "\ufefc": LAM + ALEF,
        "\ufef7": LAM + ALEF_HAMZA_ABOVE,
        "\ufef8": LAM + ALEF_HAMZA_ABOVE,
        "\ufef9": LAM + ALEF_HAMZA_BELOW,
        "\ufefa": LAM + ALEF_HAMZA_BELOW,
        "\ufef5": LAM + ALEF_MADDA,
        "\ufef6": LAM + ALEF_MADDA,
        ALLAH_LIGATURE: "الله",
        FARSI_YEH: YEH,
        FARSI_KAF: KAF,
        HEH_GOAL: HEH,
    }
)
_BROAD_ALEF_TABLE: Final = str.maketrans(
    {
        ALEF_HAMZA_ABOVE: ALEF,
        ALEF_HAMZA_BELOW: ALEF,
        ALEF_MADDA: ALEF,
    }
)

_RE_MULTIPLE_SPACES: Final = re.compile(r"\s+")
_RE_SHADDA_HARAKA_ORDER: Final = re.compile(
    f"([{FATHA}{DAMMA}{KASRA}{FATHATAN}{DAMMATAN}{KASRATAN}])([{SHADDA}])"
)
_RE_MAKSURA_DAGGER: Final = re.compile(f"{ALEF_MAKSURA}{DAGGER_ALEF}")
_RE_WAW_DAGGER: Final = re.compile(f"{WAW}{DAGGER_ALEF}")
_RE_ALEF_FATHATAN: Final = re.compile(f"{ALEF}{FATHATAN}")
_RE_MAKSURA_FATHATAN: Final = re.compile(f"{ALEF_MAKSURA}{FATHATAN}")
_RE_REDUNDANT_HARAKA_BEFORE_TANWEEN: Final = re.compile(
    f"{FATHA}{FATHATAN}|{DAMMA}{DAMMATAN}|{KASRA}{KASRATAN}"
)
_RE_ALEF_HARAKA: Final = re.compile(f"{ALEF}[{FATHA}{DAMMA}{KASRA}{SUKUN}]")
_RE_DOUBLE_HARAKA: Final = re.compile(f"([{FATHA}{DAMMA}{KASRA}])[{FATHA}{DAMMA}{KASRA}]+")

_DIACRITIC_MARKS: Final = frozenset({FATHA, DAMMA, KASRA, FATHATAN, DAMMATAN, KASRATAN, SUKUN, SHADDA})


def strip_tashkeel(text: str, keep_shadda: bool = False) -> str:
    """
    Remove Arabic diacritics (harakat, tanween, sukun, dagger alif, Uthmani marks, etc.).

    Args:
        text (str): Input Arabic text.
        keep_shadda (bool): If True, preserves the Shadda (gemination mark).

    Returns:
        str: Text with diacritics stripped.
    """
    if not text:
        return ""
    if keep_shadda:
        return text.translate(_TASHKEEL_NO_SHADDA_TABLE)
    return text.translate(_TASHKEEL_ALL_TABLE)


def strip_tatweel(text: str) -> str:
    """Remove Arabic Kashida/Tatweel (ـ) elongation characters."""
    if not text:
        return ""
    return text.translate(_TATWEEL_TABLE)


def strip_punctuation(text: str, *, replace_with_space: bool = False) -> str:
    """
    Remove Arabic and Western punctuation marks.

    Args:
        text (str): Input text.
        replace_with_space (bool): If True, replaces punctuation with a space so
            adjacent words separated only by punctuation do not merge.
    """
    if not text:
        return ""
    if replace_with_space:
        return text.translate(_PUNCTUATION_TO_SPACE_TABLE)
    return text.translate(_PUNCTUATION_TABLE)


def normalize_spaces(text: str) -> str:
    """Collapse consecutive whitespaces into a single space and strip leading/trailing spaces."""
    if not text:
        return ""
    return _RE_MULTIPLE_SPACES.sub(" ", text).strip()


def normalize_ligatures(text: str) -> str:
    """
    Decomposes Lam-Alif / Allah Unicode presentation ligatures and Persian/Urdu
    keyboard variants (ی, ک, ہ) into standard Arabic letters, then applies NFC.
    """
    if not text:
        return ""
    return unicodedata.normalize("NFC", text.translate(_LIGATURE_TABLE))


def normalize_orthography(
    text: str,
    normalize_alef: bool = False,
    normalize_maksura: bool = False,
    normalize_teh_marbuta: bool = False,
) -> str:
    """
    Standardize Arabic orthographic anomalies for prosodic analysis:
    1. Strip zero-width & Quranic waqf marks; normalize Uthmani sukun (ۡ) and small waw/yeh (ۥ/ۦ).
    2. Replace Wasla (ٱ) with standard Alif (ا).
    3. Normalize Dagger Alif (ٰ) contextually: ىٰ -> ى, وٰ -> ا, remaining ٰ -> ا.
    4. Ensure Shadda precedes all short vowels and tanween marks.
    5. Swap Alif/Maksura + Tanween Fath to Tanween Fath + Alif/Maksura and remove redundant haraka.
    6. Remove invalid harakat/sukun placed directly on bare Alif.
    7. Optionally normalize Hamzated Alefs, Alef Maksura, and Teh Marbuta.
    """
    if not text:
        return ""

    # Clean Quranic/Uthmani marks and zero-width characters
    text = text.translate(_QURANIC_AND_ZW_TABLE)

    # Replace Wasla and handle Dagger Alif contextually
    text = text.replace(WASLA, ALEF)
    if DAGGER_ALEF in text:
        text = _RE_MAKSURA_DAGGER.sub(ALEF_MAKSURA, text)
        text = _RE_WAW_DAGGER.sub(ALEF, text)
        text = text.replace(DAGGER_ALEF, ALEF)

    # Optional broad orthographic normalizations
    if normalize_alef:
        text = text.translate(_BROAD_ALEF_TABLE)

    if normalize_maksura:
        text = text.replace(ALEF_MAKSURA, ALEF)

    if normalize_teh_marbuta:
        text = text.replace(TEH_MARBUTA, HEH)

    # Reorder haraka/tanween + shadda -> shadda + haraka/tanween
    text = _RE_SHADDA_HARAKA_ORDER.sub(r"\2\1", text)

    # Remove harakat/sukun improperly placed directly on bare Alif
    text = _RE_ALEF_HARAKA.sub(ALEF, text)

    # Normalize Alif/Maksura + Tanween Fath -> Tanween Fath + Alif/Maksura
    text = _RE_ALEF_FATHATAN.sub(f"{FATHATAN}{ALEF}", text)
    text = _RE_MAKSURA_FATHATAN.sub(f"{FATHATAN}{ALEF_MAKSURA}", text)

    # Clean redundant short vowel immediately preceding matching tanween (e.g. كِتَابَاً -> كِتَابًا)
    text = _RE_REDUNDANT_HARAKA_BEFORE_TANWEEN.sub(lambda m: m.group(0)[-1], text)

    # Collapse accidental consecutive short vowels
    text = _RE_DOUBLE_HARAKA.sub(r"\1", text)

    return text


def tashkeel_ratio(text: str) -> float:
    """
    Compute the diacritization coverage ratio in ``[0.0, 1.0]`` over diacritic-eligible
    Arabic consonants (excluding silent/long-vowel carriers such as bare Alif, Alif
    Maksura, and madd Waw/Yeh preceded by matching damma/kasra).
    """
    if not text or not text.strip():
        return 0.0

    cleaned = normalize_orthography(normalize_ligatures(strip_tatweel(text)))
    eligible = 0
    marked = 0
    n = len(cleaned)
    i = 0
    prev_haraka = ""
    prev_letter = ""

    while i < n:
        ch = cleaned[i]
        if ch == " ":
            prev_haraka = ""
            prev_letter = ""
            i += 1
            continue
        if ch not in LETTERS_SET:
            i += 1
            continue

        # Collect diacritics attached to this letter
        j = i + 1
        has_mark = False
        cur_haraka = ""
        while j < n and cleaned[j] in _DIACRITIC_MARKS:
            has_mark = True
            if cleaned[j] in HARAKAT_SET:
                cur_haraka = cleaned[j]
            j += 1

        # Skip carriers that do not require explicit diacritics in standard Arabic
        is_carrier = (
            ch in (ALEF, ALEF_MAKSURA, WASLA)
            or (ch == WAW and not has_mark and prev_haraka == DAMMA)
            or (ch == YEH and not has_mark and prev_haraka == KASRA)
            or (ch == LAM and not has_mark and prev_letter == ALEF)
        )
        if not is_carrier:
            eligible += 1
            if has_mark:
                marked += 1

        prev_letter = ch
        prev_haraka = cur_haraka
        i = j

    if eligible == 0:
        return 0.0
    return marked / eligible


def validate_tashkeel(
    text: str,
    *,
    min_ratio: float = 0.4,
    raise_on_error: bool = False,
) -> bool:
    """
    Validate whether Arabic poetic text has sufficient diacritics (tashkeel)
    for deterministic prosodic scansion.

    Args:
        text (str): Input Arabic text.
        min_ratio (float): Minimum required ratio of diacritized consonants (default 0.4).
        raise_on_error (bool): If True, raises ``TashkeelError`` when coverage is below ``min_ratio``.

    Returns:
        bool: True if diacritization meets ``min_ratio``, False otherwise.
    """
    ratio = tashkeel_ratio(text)
    if ratio < min_ratio:
        if raise_on_error:
            raise TashkeelError(
                f"Insufficient tashkeel coverage ({ratio:.0%} < {min_ratio:.0%}). "
                "Please provide diacritized Arabic text for accurate prosodic scansion."
            )
        return False
    return True


def is_sun_letter(char: str) -> bool:
    """Check if the given character is a Solar letter (حرف شمسي)."""
    return char in SUN_LETTERS_SET


def is_moon_letter(char: str) -> bool:
    """Check if the given character is a Lunar letter (حرف قمري)."""
    return char in MOON_LETTERS_SET


def is_haraka(char: str) -> bool:
    """Check if the given character is a short vowel (Fatha, Damma, Kasra)."""
    return char in HARAKAT_SET


def is_tanween(char: str) -> bool:
    """Check if the given character is a Tanween diacritic."""
    return char in TANWEEN_SET


def is_shadda(char: str) -> bool:
    """Check if the given character is a Shadda."""
    return char == SHADDA


def is_sukun(char: str) -> bool:
    """Check if the given character is a Sukun."""
    return char == SUKUN


def is_long_vowel(char: str) -> bool:
    """Check if the given character is a long vowel (Alif, Waw, Yeh, Alif Maksura, Dagger Alif)."""
    return char in LONG_VOWELS_SET


def is_arabic_letter(char: str) -> bool:
    """Check if the character is an Arabic consonant or letter."""
    return char in LETTERS_SET

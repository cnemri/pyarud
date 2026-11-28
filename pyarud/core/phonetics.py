"""
Phonetic and Arudi Orthography Converter for PyArud.

Transforms diacritized Arabic poetic text into its phonetic Arudi representation
(الكتابة العروضية), extracts binary prosodic metric patterns (1 = Mutaharrik,
0 = Sakin) with a strict 1:1 character-to-bit bijection, and provides exact
character/word alignment and hemistich candidate generation.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Final

from .arabic import (
    normalize_ligatures,
    normalize_orthography,
    normalize_spaces,
    strip_punctuation,
    strip_tashkeel,
    strip_tatweel,
)
from .constants import (
    ALEF,
    ALEF_HAMZA_ABOVE,
    ALEF_MADDA,
    ALEF_MAKSURA,
    DAMMA,
    DAMMATAN,
    FATHA,
    FATHATAN,
    HARAKA_TO_LONG_VOWEL,
    HARAKAT_SET,
    HEH,
    KASRA,
    KASRATAN,
    LAM,
    LETTERS_SET,
    MEEM,
    NOON,
    SHADDA,
    SUKUN,
    SUN_LETTERS,
    TANWEEN_SET,
    TANWEEN_TO_HARAKA,
    TEH,
    TEH_MARBUTA,
    WAW,
    YEH,
)

# Public legacy-compatible dictionary of non-phonetic classical spellings.
# Built-in compilation preserves case endings & contextual rules; this dict is
# kept for backwards compatibility and user inspection/extension.
DEFAULT_ARUDI_REPLACEMENTS: Final[dict[str, str]] = {
    "هذا": "هَاذَا",
    "هذي": "هَاذِي",
    "هذه": "هَاذِهِ",
    "هذان": "هَاذَانِ",
    "هذين": "هَاذَيْنِ",
    "هؤلاء": "هَاؤُلَاءِ",
    "هكذا": "هَاكَذَا",
    "ههنا": "هَاهُنَا",
    "ذلك": "ذَالِكَ",
    "ذلكما": "ذَالِكُمَا",
    "ذلكم": "ذَالِكُم",
    "ذلكن": "ذَالِكُنَّ",
    "أولئك": "أُلَائِكَ",
    "أولئكم": "أُلَائِكُم",
    "أولاء": "أُلَاءِ",
    "أولو": "أُلُو",
    "أولي": "أُلِي",
    "أولات": "أُلَات",
    "الله": "الَّاه",
    "اللهم": "الَّاهُمَّ",
    "لله": "لِلَّاه",
    "إله": "إِلَاه",
    "الإله": "الإِلَاه",
    "إلهي": "إِلَاهِي",
    "إلهنا": "إِلَاهُنَا",
    "إلهكم": "إِلَاهُكُم",
    "إلههم": "إِلَاهُهُم",
    "إلههن": "إِلَاهُهُنَّ",
    "رحمن": "رَحْمَان",
    "الرحمن": "الرَّحْمَان",
    "طاوس": "طَاوُوس",
    "داود": "دَاوُود",
    "ناوس": "نَاوُوس",
    "لكن": "لَاكِن",
    "لكنّ": "لَاكِنَّ",
    "لكني": "لَاكِنِّي",
    "لكنني": "لَاكِنَّنِي",
    "لكنك": "لَاكِنَّكَ",
    "لكنكم": "لَاكِنَّكُم",
    "لكنه": "لَاكِنَّهُ",
    "لكنها": "لَاكِنَّهَا",
    "لكنهم": "لَاكِنَّهُم",
    "لكننا": "لَاكِنَّنَا",
    "طه": "طَاهَا",
    "يس": "يَاسِينْ",
    "عمرو": "عَمْر",
    "مائة": "مِئَة",
    "مائتان": "مِئَتَان",
    "مائتين": "مِئَتَيْن",
    "سموات": "سَمَاوَات",
    "السموات": "السَّمَاوَات",
    "إسحق": "إِسْحَاق",
}

VALID_PREFIXES: Final[tuple[str, ...]] = ("و", "ف", "ك", "ب", "ل", "وب", "فب", "وك", "فك", "ول", "فل")
PREFIX_HARAKAT: Final[dict[str, str]] = {
    "و": "وَ",
    "ف": "فَ",
    "ك": "كَ",
    "ب": "بِ",
    "ل": "لِ",
}

# Prefix sets scoped per lexical family to eliminate false-positive collisions (e.g. لَيْسَ != لِيَاسِين)
_ALL_CLITIC_PREFIXES: Final[frozenset[str]] = frozenset(
    {"", "و", "ف", "ب", "ك", "ل", "وب", "فب", "وك", "فك", "ول", "فل"}
)
_CONJ_PREFIXES: Final[frozenset[str]] = frozenset({"", "و", "ف"})
_ALLAH_PREFIXES: Final[frozenset[str]] = frozenset({"", "و", "ف", "ب", "ت", "ك", "أب", "أف", "أو"})
_LILLAH_PREFIXES: Final[frozenset[str]] = frozenset({"", "و", "ف"})
_TAHA_PREFIXES: Final[frozenset[str]] = frozenset({"", "و", "ف", "ب", "ل"})

# Stems for inflection-preserving insertion/deletion rules
_HATHA_STEMS: Final[frozenset[str]] = frozenset(
    {"هذا", "هذي", "هذه", "هذان", "هذين", "هؤلاء", "هكذا", "ههنا"}
)
_THALIKA_STEMS: Final[frozenset[str]] = frozenset({"ذلك", "ذلكما", "ذلكم", "ذلكن"})
_ULAIKA_STEMS: Final[frozenset[str]] = frozenset({"أولئك", "أولئكم"})
_ULU_STEMS: Final[frozenset[str]] = frozenset(
    {"أولو", "أولي", "أولات", "أولاء", "أولائك", "أولائكم"}
)
_ILAH_STEMS: Final[frozenset[str]] = frozenset(
    {
        "إله",
        "الإله",
        "إلهي",
        "إلهنا",
        "إلهك",
        "إلهكم",
        "إلهكما",
        "إلهكن",
        "إلهه",
        "إلهها",
        "إلههما",
        "إلههم",
        "إلههن",
    }
)
_LAKIN_STEMS: Final[frozenset[str]] = frozenset(
    {
        "لكن",
        "لكني",
        "لكنني",
        "لكنك",
        "لكنكما",
        "لكنكم",
        "لكنكن",
        "لكنه",
        "لكنها",
        "لكنهما",
        "لكنهم",
        "لكنهن",
        "لكننا",
    }
)
_DAWUD_STEMS: Final[frozenset[str]] = frozenset({"داود", "طاوس", "الطاوس", "ناوس", "الناوس"})
_MIAH_STEMS: Final[frozenset[str]] = frozenset(
    {"مائة", "المائة", "مائتان", "مائتين", "المائتان", "المائتين", "مائات"}
)
_RELATIVE_AL_STEMS: Final[frozenset[str]] = frozenset({"الذي", "التي", "الذين"})

# Common Arabic verbs/nouns where final ه is a ROOT radical (لام الكلمة), NOT Ha' al-Damir.
# Never saturate these mid-hemistich.
_ROOT_HEH_PLAIN_STEMS: Final[frozenset[str]] = frozenset(
    {
        "يكره",
        "أكره",
        "تكره",
        "نكره",
        "ينتبه",
        "أنتبه",
        "تنتبه",
        "ننتبه",
        "يتوجه",
        "أتوجه",
        "تتوجه",
        "نتوجه",
        "يتشابه",
        "أتشابه",
        "تتشابه",
        "نتشابه",
        "يشتبه",
        "تشتبه",
        "يتفقه",
        "تتفقه",
        "يتنبه",
        "تتنبه",
        "يتنزه",
        "تتنزه",
        "يتأوه",
        "يتأله",
        "يتفوه",
        "يتوله",
        "يشبه",
        "أشبه",
        "تشبه",
        "نشبه",
        "متشابه",
        "مشتبه",
        "منتبه",
        "متوجه",
        "متنزه",
        "متفقه",
        "متأله",
        "متوله",
        "منبه",
        "موجه",
        "مشبه",
        "مرفه",
        "مشوه",
        "منوه",
        "أبله",
        "أفوه",
        "أشوه",
        "شبه",
        "سفه",
        "بله",
        "نزه",
        "فره",
        "شره",
        "فاكه",
        "تافه",
        "وجه",
        "الوجه",
        "الشبه",
        "السفه",
        "البله",
        "التافه",
        "الأبله",
        "المنتبه",
        "المتشابه",
        "المشتبه",
        "المتوجه",
    }
)

# Precompiled module-level regexes (zero per-call compilation)
_NON_LAM_SUN: Final[str] = "تثدذرزسشصضطظن"
_CONSONANT_AFTER_AL: Final[str] = "".join(c for c in LETTERS_SET if c not in (ALEF, ALEF_MAKSURA))
_DIACRITIC_CLASS: Final[str] = f"{FATHA}{DAMMA}{KASRA}{FATHATAN}{DAMMATAN}{KASRATAN}{SHADDA}{SUKUN}"
_HARAKA_CLASS: Final[str] = f"{FATHA}{DAMMA}{KASRA}"
_TANWEEN_CLASS: Final[str] = f"{FATHATAN}{DAMMATAN}{KASRATAN}"

# Step 2.1: Silent Alif of plural Waw (ألف التفريق)
_RE_WAW_SUKUN_ALEF: Final = re.compile(f"{WAW}{SUKUN}{ALEF}(?=\\s|$)")
_RE_PLURAL_WAW_ALEF: Final = re.compile(f"(?<![{FATHA}{KASRA}\\s]){WAW}{ALEF}(?=\\s|$)")

# Step 2.2: Detach single/compound prefixes before الـ ONLY when ل is unvocalized (protects بَالِي/وَالِدِي/فَالِقُ/كَالَ/تَالِي)
_RE_DETACH_AL: Final = re.compile(
    f"(^|\\s)((?:[وف][{FATHA}]?[بك][{FATHA}{KASRA}]?|[وفكت][{FATHA}]?|ب[{KASRA}]?))"
    f"({ALEF}{LAM}(?=[{SUKUN}{SHADDA}{_CONSONANT_AFTER_AL}]))"
)

# Internal word-boundary markers (never appear in Arabic text):
# _INTRA_WORD_SEP marks a prefix detached from الـ within the same source word (no word_idx increment).
# _WASL_WORD_SEP marks a real space deleted by Wasl between two source words (increments word_idx, no arudi space).
_INTRA_WORD_SEP: Final[str] = "\x1e"
_WASL_WORD_SEP: Final[str] = "\x1f"
_SEP_CLASS: Final[str] = f" \\t{_INTRA_WORD_SEP}"

# Step 2.3A: Iltiqa' al-Sakinayn (consonant+sukun and tanween BEFORE any space+Wasl ا)
_RE_MADD_SUKUN_BEFORE_WASL: Final = re.compile(
    f"({KASRA}{YEH}|{DAMMA}{WAW}){SUKUN}(?=[{_SEP_CLASS}]+{ALEF})"
)
_RE_MIN_BEFORE_WASL: Final = re.compile(f"(^|\\s)(م[{KASRA}]?ن){SUKUN}([{_SEP_CLASS}]+{ALEF})")
_RE_PLURAL_MEEM_BEFORE_WASL: Final = re.compile(
    f"([هكت][{DAMMA}]{MEEM}){SUKUN}([{_SEP_CLASS}]+{ALEF})"
)
_RE_PLURAL_DIPHTHONG_WAW_BEFORE_WASL: Final = re.compile(
    f"({FATHA}[^أ\\s]{WAW}){SUKUN}([{_SEP_CLASS}]+{ALEF})"
)
_RE_SUKUN_BEFORE_WASL: Final = re.compile(f"{SUKUN}([{_SEP_CLASS}]+{ALEF})")
_RE_TANWEEN_BEFORE_WASL: Final = re.compile(
    f"([{_TANWEEN_CLASS}])(?:{ALEF}|{ALEF_MAKSURA})?([{_SEP_CLASS}]+{ALEF})"
)

# Step 2.3B: Solar Lam assimilation at start of hemistich, mid-hemistich, and لِلـ
_RE_SOLAR_START: Final = re.compile(f"^{ALEF}{LAM}{SUKUN}?([{SUN_LETTERS}])({SHADDA})?")
_RE_SOLAR_MID: Final = re.compile(f"([{_SEP_CLASS}]){ALEF}{LAM}{SUKUN}?([{SUN_LETTERS}])({SHADDA})?")
_RE_SOLAR_LIL: Final = re.compile(
    f"(^|\\s)((?:[وف][{FATHA}]?)?{LAM}[{KASRA}]?){LAM}{SUKUN}?([{_NON_LAM_SUN}])({SHADDA})?"
)

# Step 2.3C: Long vowel before Wasl (handles optional sukun on madd letter; protects diphthong أَوْ/لَوْ/كَيْ)
_RE_LONG_ALEF_WASL: Final = re.compile(
    f"(\\S*?[{_CONSONANT_AFTER_AL}](?:{SHADDA})?)([{_HARAKA_CLASS}]?)[{ALEF}{ALEF_MAKSURA}]{SUKUN}?([{_SEP_CLASS}]+){ALEF}"
)
_RE_LONG_YEH_WASL: Final = re.compile(
    f"(\\S*?[{_CONSONANT_AFTER_AL}](?:{SHADDA})?)([{KASRA}]?)(?<!{FATHA}){YEH}{SUKUN}?([{_SEP_CLASS}]+){ALEF}"
)
_RE_LONG_WAW_WASL: Final = re.compile(
    f"(\\S*?[{_CONSONANT_AFTER_AL}](?:{SHADDA})?)([{DAMMA}]?)(?<!{FATHA})(?<!^أ)(?<!\\sأ)(?<!^ل)(?<!\\sل){WAW}{SUKUN}?([{_SEP_CLASS}]+){ALEF}"
)
_RE_INTRA_WASL: Final = re.compile(f"{_INTRA_WORD_SEP}+{ALEF}")
_RE_SPACE_WASL: Final = re.compile(f"\\s+{ALEF}")

# Connected non-ال Hamzat Wasl (وَاسْتَمَعَ, فَاصْبَحِينَا, بِاسْمِ, وَاتَّقَى, وَاسلَمي)
_RE_CONNECTED_WASL_SUKUN: Final = re.compile(
    f"(^|\\s)((?:[وف][{FATHA}]?)?[وفبكل][{_HARAKA_CLASS}]?){ALEF}([{_CONSONANT_AFTER_AL}]{SUKUN})"
)
_RE_CONNECTED_WASL_KASRA: Final = re.compile(
    f"(^|\\s)((?:[وف][{FATHA}]?)?[بل]{KASRA}){ALEF}([{_CONSONANT_AFTER_AL}])"
)
_RE_CONNECTED_WASL_FORM8: Final = re.compile(
    f"(^|\\s)((?:[وف][{FATHA}]?)?[وفبكل][{_HARAKA_CLASS}]?){ALEF}([تدطضزث]{SHADDA}[{_HARAKA_CLASS}]?[{_CONSONANT_AFTER_AL}]{{2,}})"
)
_RE_CONNECTED_WASL_UNMARKED: Final = re.compile(
    f"(^|\\s)([وف]{FATHA}){ALEF}([{_CONSONANT_AFTER_AL}][{_CONSONANT_AFTER_AL}][{_HARAKA_CLASS}])"
)

# Helper regex for inserting a char after a specific stem letter+optional haraka
_RE_DOUBLE_HARAKA: Final = re.compile(f"([{_HARAKA_CLASS}])[{_HARAKA_CLASS}]+")
_RE_REMOVE_NON_SHADDA_DIACRITICS: Final = re.compile(f"[{_HARAKA_CLASS}{_TANWEEN_CLASS}{SUKUN}]")


@dataclass(frozen=True, slots=True)
class _PhoneticUnit:
    """Internal parsed letter+diacritic unit within a word."""

    letter: str
    haraka: str
    tanween: str
    has_shadda: bool
    is_sukun: bool
    word_idx: int
    is_word_start: bool
    is_word_end: bool
    word_plain: str


@dataclass(frozen=True, slots=True)
class ArudiAlignment:
    """
    Phonetic Arudi transcription paired with exact 1:1 bit-to-character alignment.

    Invariant: ``len(arudi_text.replace(" ", "")) == len(pattern) == len(arudi_positions) == len(word_indices)``.
    """

    original_text: str
    arudi_text: str
    pattern: str
    arudi_positions: tuple[int, ...]
    word_indices: tuple[int, ...]
    normalized_words: tuple[str, ...]
    is_muqayyad: bool = False

    def slice_arudi(self, bit_start: int, bit_end: int) -> str:
        """
        Return the exact substring of ``arudi_text`` covering binary pattern
        indices ``[bit_start:bit_end]``, preserving internal word spaces.
        """
        n = len(self.arudi_positions)
        if n == 0 or bit_start >= bit_end or bit_start >= n or bit_end <= 0:
            return ""
        lo = max(0, bit_start)
        hi = min(n, bit_end)
        char_start = self.arudi_positions[lo]
        char_end = self.arudi_positions[hi - 1] + 1
        return self.arudi_text[char_start:char_end]

    def slice_words(self, bit_start: int, bit_end: int) -> str:
        """
        Return the space-joined normalized source words spanned by binary
        pattern indices ``[bit_start:bit_end]``.
        """
        n = len(self.word_indices)
        if n == 0 or bit_start >= bit_end or bit_start >= n or bit_end <= 0 or not self.normalized_words:
            return ""
        lo = max(0, bit_start)
        hi = min(n, bit_end)
        w_start = self.word_indices[lo]
        w_end = self.word_indices[hi - 1]
        if w_start > w_end:
            return ""
        return " ".join(self.normalized_words[w_start : w_end + 1])


def _split_prefix_surface(word: str, prefix_len: int) -> tuple[str, str]:
    """
    Split ``word`` into ``(surface_prefix, surface_stem)`` where ``surface_prefix``
    contains the first ``prefix_len`` base Arabic letters together with their attached diacritics.
    """
    if prefix_len == 0:
        return "", word
    count = 0
    i = 0
    n = len(word)
    while i < n:
        ch = word[i]
        if ch in LETTERS_SET:
            count += 1
            i += 1
            while i < n and word[i] not in LETTERS_SET:
                i += 1
            if count == prefix_len:
                return word[:i], word[i:]
        else:
            i += 1
    return word, ""


def _extract_trailing_diacritics(word: str) -> str:
    """Return any trailing diacritic marks (haraka/tanween/sukun) after the final base letter."""
    i = len(word)
    while i > 0 and word[i - 1] not in LETTERS_SET:
        i -= 1
    return word[i:]


def _insert_after_letter_index(stem: str, letter_idx: int, insertion: str, *, ensure_fatha: bool = False) -> str:
    """
    Insert ``insertion`` immediately after the ``letter_idx``-th base Arabic letter
    (and its attached diacritics) in ``stem``.
    """
    count = -1
    i = 0
    n = len(stem)
    while i < n:
        if stem[i] in LETTERS_SET:
            count += 1
            j = i + 1
            while j < n and stem[j] not in LETTERS_SET:
                j += 1
            if count == letter_idx:
                diacs = stem[i + 1 : j]
                if ensure_fatha and not any(c in HARAKAT_SET for c in diacs):
                    diacs = diacs + FATHA
                return stem[: i + 1] + diacs + insertion + stem[j:]
            i = j
        else:
            i += 1
    return stem


def _delete_letter_index(stem: str, letter_idx: int) -> str:
    """Delete the ``letter_idx``-th base Arabic letter and its attached diacritics in ``stem``."""
    count = -1
    i = 0
    n = len(stem)
    while i < n:
        if stem[i] in LETTERS_SET:
            count += 1
            j = i + 1
            while j < n and stem[j] not in LETTERS_SET:
                j += 1
            if count == letter_idx:
                return stem[:i] + stem[j:]
            i = j
        else:
            i += 1
    return stem


def _letter_diacritics_at(stem: str, letter_idx: int) -> str:
    """Return the diacritic substring attached to the ``letter_idx``-th base Arabic letter."""
    count = -1
    i = 0
    n = len(stem)
    while i < n:
        if stem[i] in LETTERS_SET:
            count += 1
            j = i + 1
            while j < n and stem[j] not in LETTERS_SET:
                j += 1
            if count == letter_idx:
                return stem[i + 1 : j]
            i = j
        else:
            i += 1
    return ""


def _expand_amr_stem(stem: str) -> str:
    """
    Expand classical ``عمرو`` (Amr) by dropping silent trailing ``و`` while
    preserving all harakat/tanween on ``ع``, ``م``, and ``ر`` (transferring
    any diacritic erroneously placed on ``و`` back onto ``ر``).
    """
    waw_pos = stem.rfind(WAW)
    if waw_pos == -1:
        return stem
    waw_diacs = stem[waw_pos + 1 :]
    before_waw = stem[:waw_pos]
    if waw_diacs and before_waw and before_waw[-1] in LETTERS_SET:
        return before_waw + waw_diacs
    return before_waw


def _match_prefix_and_stem(
    plain: str,
    stems: frozenset[str],
    allowed_prefixes: frozenset[str],
) -> tuple[str, str] | None:
    """Find ``(prefix_plain, stem_plain)`` if ``plain`` ends with a stem under an allowed prefix."""
    if plain in stems and "" in allowed_prefixes:
        return "", plain
    # Check 1-letter and 2-letter prefixes
    for plen in (1, 2):
        if len(plain) > plen:
            pref = plain[:plen]
            rest = plain[plen:]
            if pref in allowed_prefixes and rest in stems:
                return pref, rest
    return None


class ArudiConverter:
    """
    Phonetic Converter for Arabic Prosody (*Ilm al-Arud*).

    Converts standard diacritized Arabic poetry into phonetic Arudi writing
    (الكتابة العروضية) and extracts binary patterns (1 = Mutaharrik, 0 = Sakin)
    with a strict 1:1 bijection between non-space Arudi letters and pattern bits.
    """

    def __init__(self, custom_replacements: dict[str, str] | None = None) -> None:
        self.replacements: dict[str, str] = dict(DEFAULT_ARUDI_REPLACEMENTS)
        self._custom_replacements: dict[str, str] = {}
        if custom_replacements:
            self.replacements.update(custom_replacements)
            self._custom_replacements.update(custom_replacements)

    def register_custom_spelling(self, word: str, replacement: str) -> None:
        """Register a custom phonetic spelling for a specific unvocalized word."""
        clean_key = strip_tashkeel(strip_tatweel(word))
        self.replacements[clean_key] = replacement
        self._custom_replacements[clean_key] = replacement

    def _normalize_input(self, text: str) -> str:
        """Apply canonical entry normalization in strict phonetic order."""
        text = strip_tatweel(text)
        text = normalize_ligatures(text)
        text = strip_punctuation(text, replace_with_space=True)
        text = normalize_orthography(text)
        return normalize_spaces(text)

    def _expand_irregular_word(self, word: str, *, is_last_word: bool, shorten_ana: bool = True) -> str:
        """
        Expand non-phonetic classical Arabic words while strictly preserving
        inflectional harakat, tanween, shadda, and valid clitic prefixes.
        """
        # Exclude silent orthographic ا / ى carrier after Fathatan when matching stem skeleton
        # (so إِلَهًا / رَحْمَنًا / دَاوُدًا / طَاوُسًا / إِسْحَقًا still match their irregular stems)
        plain_source = (
            word[:-1]
            if word.endswith((FATHATAN + ALEF, FATHATAN + ALEF_MAKSURA))
            else word
        )
        plain = strip_tashkeel(plain_source)
        if not plain:
            return word

        # 0. User-registered custom overrides take highest priority
        if self._custom_replacements:
            cleaned_with_shadda = _RE_REMOVE_NON_SHADDA_DIACRITICS.sub("", word)
            for cand in (cleaned_with_shadda, plain):
                if cand in self._custom_replacements:
                    return self._custom_replacements[cand]
            for cand in (cleaned_with_shadda, plain):
                for key, rep in self._custom_replacements.items():
                    if cand.endswith(key) and len(cand) > len(key):
                        pref = cand[: -len(key)]
                        if pref in VALID_PREFIXES:
                            surf_pref, _ = _split_prefix_surface(word, len(pref))
                            if surf_pref == pref:
                                surf_pref = "".join(PREFIX_HARAKAT.get(p, p) for p in pref)
                            return surf_pref + rep

        # 1. Pronoun أَنَا (classical prosody drops final alif in connected speech; keeps in pause)
        if shorten_ana and not is_last_word:
            m_ana = _match_prefix_and_stem(plain, frozenset({"أنا"}), _CONJ_PREFIXES)
            if m_ana is not None:
                pref, _ = m_ana
                surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
                # Ensure ن is not shadda'd (protect أنّا)
                if SHADDA not in _letter_diacritics_at(surf_stem, 1):
                    return surf_pref + _delete_letter_index(surf_stem, 2)

        # 2. Relative pronouns الذي / التي / الذين — ensure shadda on ل so solar-lam won't eat ل
        m_rel = _match_prefix_and_stem(plain, _RELATIVE_AL_STEMS, _ALL_CLITIC_PREFIXES)
        if m_rel is not None:
            pref, _ = m_rel
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            lam_diacs = _letter_diacritics_at(surf_stem, 1)
            if SHADDA not in lam_diacs:
                surf_stem = _insert_after_letter_index(surf_stem, 1, SHADDA)
            return surf_pref + surf_stem

        # 3. الله / اللهم / لله (MUST run BEFORE solar-lam & initial-alef rewrites!)
        m_allah = _match_prefix_and_stem(plain, frozenset({"الله"}), _ALLAH_PREFIXES)
        if m_allah is not None:
            pref, _ = m_allah
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            if surf_pref and surf_pref == pref:
                surf_pref = "".join(PREFIX_HARAKAT.get(p, p) for p in pref)
            end_diacs = _extract_trailing_diacritics(surf_stem)
            # Single lam + shadda (الَّاه): yields exact 2 lams (لْ + لَ) both at start and in wasl
            return surf_pref + f"{ALEF}{LAM}{SHADDA}{FATHA}{ALEF}{HEH}" + end_diacs

        m_lillah = _match_prefix_and_stem(plain, frozenset({"لله"}), _LILLAH_PREFIXES)
        if m_lillah is not None:
            pref, _ = m_lillah
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            if surf_pref and surf_pref == pref:
                surf_pref = "".join(PREFIX_HARAKAT.get(p, p) for p in pref)
            end_diacs = _extract_trailing_diacritics(surf_stem)
            return surf_pref + f"{LAM}{KASRA}{LAM}{SHADDA}{FATHA}{ALEF}{HEH}" + end_diacs

        m_allahumma = _match_prefix_and_stem(plain, frozenset({"اللهم"}), _CONJ_PREFIXES)
        if m_allahumma is not None:
            pref, _ = m_allahumma
            surf_pref, _ = _split_prefix_surface(word, len(pref))
            if surf_pref and surf_pref == pref:
                surf_pref = "".join(PREFIX_HARAKAT.get(p, p) for p in pref)
            return surf_pref + f"{ALEF}{LAM}{SHADDA}{FATHA}{ALEF}{HEH}{DAMMA}{MEEM}{SHADDA}{FATHA}"

        # 4. الرحمن / رحمن
        m_rah = _match_prefix_and_stem(plain, frozenset({"الرحمن", "رحمن"}), _ALL_CLITIC_PREFIXES)
        if m_rah is not None:
            pref, stem_p = m_rah
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            meem_idx = 4 if stem_p == "الرحمن" else 2
            return surf_pref + _insert_after_letter_index(surf_stem, meem_idx, ALEF, ensure_fatha=True)

        # 5. إله family
        m_ilah = _match_prefix_and_stem(plain, _ILAH_STEMS, _ALL_CLITIC_PREFIXES)
        if m_ilah is not None:
            pref, stem_p = m_ilah
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            lam_idx = 3 if stem_p.startswith("الإ") else 1
            return surf_pref + _insert_after_letter_index(surf_stem, lam_idx, ALEF, ensure_fatha=True)

        # 6. هذا / هذي / هذه / هذان / هذين / هؤلاء / هكذا / ههنا
        m_hatha = _match_prefix_and_stem(plain, _HATHA_STEMS, _ALL_CLITIC_PREFIXES)
        if m_hatha is not None:
            pref, _ = m_hatha
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            return surf_pref + _insert_after_letter_index(surf_stem, 0, ALEF, ensure_fatha=True)

        # 7. ذلك / ذلكما / ذلكم / ذلكن
        m_thalika = _match_prefix_and_stem(plain, _THALIKA_STEMS, _ALL_CLITIC_PREFIXES)
        if m_thalika is not None:
            pref, _ = m_thalika
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            return surf_pref + _insert_after_letter_index(surf_stem, 0, ALEF, ensure_fatha=True)

        # 8. أولئك / أولئكم
        m_ulaika = _match_prefix_and_stem(plain, _ULAIKA_STEMS, _ALL_CLITIC_PREFIXES)
        if m_ulaika is not None:
            pref, _ = m_ulaika
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            # Drop silent و (idx 1), then insert ا after ل (now idx 1)
            trimmed = _delete_letter_index(surf_stem, 1)
            return surf_pref + _insert_after_letter_index(trimmed, 1, ALEF, ensure_fatha=True)

        # 9. أولو / أولي / أولات / أولاء (guard against أَوَّلِي where و has shadda/fatha!)
        m_ulu = _match_prefix_and_stem(plain, _ULU_STEMS, _ALL_CLITIC_PREFIXES)
        if m_ulu is not None:
            pref, _ = m_ulu
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            waw_diacs = _letter_diacritics_at(surf_stem, 1)
            if SHADDA not in waw_diacs and FATHA not in waw_diacs:
                return surf_pref + _delete_letter_index(surf_stem, 1)

        # 10. لكن / لكنّ / لكني / لكنني / لكنه / ... (ONLY و/ف prefixes; guard against لَكُنَّ!)
        m_lakin = _match_prefix_and_stem(plain, _LAKIN_STEMS, _CONJ_PREFIXES)
        if m_lakin is not None:
            pref, _ = m_lakin
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            kaf_diacs = _letter_diacritics_at(surf_stem, 1)
            if DAMMA not in kaf_diacs:
                return surf_pref + _insert_after_letter_index(surf_stem, 0, ALEF, ensure_fatha=True)

        # 11. داود / طاوس / ناوس
        m_dawud = _match_prefix_and_stem(plain, _DAWUD_STEMS, _ALL_CLITIC_PREFIXES)
        if m_dawud is not None:
            pref, stem_p = m_dawud
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            waw_idx = 4 if stem_p.startswith("ال") else 2
            return surf_pref + _insert_after_letter_index(surf_stem, waw_idx, WAW)

        # 12. مائة / مائتان / مائتين / مائات
        m_miah = _match_prefix_and_stem(plain, _MIAH_STEMS, _ALL_CLITIC_PREFIXES)
        if m_miah is not None:
            pref, stem_p = m_miah
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            alef_idx = 3 if stem_p.startswith("ال") else 1
            return surf_pref + _delete_letter_index(surf_stem, alef_idx)

        # 13. عمرو (drop silent trailing و while keeping harakat/tanween on ر)
        m_amr = _match_prefix_and_stem(plain, frozenset({"عمرو"}), _ALL_CLITIC_PREFIXES)
        if m_amr is not None:
            pref, _ = m_amr
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            return surf_pref + _expand_amr_stem(surf_stem)

        # 14. Archaic السموات / سموات / إسحق
        m_sam = _match_prefix_and_stem(plain, frozenset({"سموات", "السموات"}), _ALL_CLITIC_PREFIXES)
        if m_sam is not None:
            pref, stem_p = m_sam
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            meem_idx = 3 if stem_p.startswith("ال") else 1
            return surf_pref + _insert_after_letter_index(surf_stem, meem_idx, ALEF, ensure_fatha=True)

        m_ish = _match_prefix_and_stem(plain, frozenset({"إسحق"}), _ALL_CLITIC_PREFIXES)
        if m_ish is not None:
            pref, _ = m_ish
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            return surf_pref + _insert_after_letter_index(surf_stem, 2, ALEF, ensure_fatha=True)

        # 15. يس (STRICTLY standalone — prevents لَيْسَ / وَلَيْسَ / فَلَيْسَ / كِيسٌ collisions!)
        if plain == "يس":
            return "يَاسِينْ"

        # 16. طه (standalone or limited clitic prefixes, unshadda'd)
        m_taha = _match_prefix_and_stem(plain, frozenset({"طه"}), _TAHA_PREFIXES)
        if m_taha is not None:
            pref, _ = m_taha
            surf_pref, surf_stem = _split_prefix_surface(word, len(pref))
            if SHADDA not in surf_stem:
                if surf_pref and surf_pref == pref:
                    surf_pref = "".join(PREFIX_HARAKAT.get(p, p) for p in pref)
                return surf_pref + "طَاهَا"

        return word

    def _preprocess(self, normalized: str, *, shorten_ana: bool = True) -> tuple[str, tuple[str, ...]]:
        """
        Execute the ordered phonetic preprocessing pipeline on normalized text.

        Returns ``(preprocessed_text, normalized_words)``.
        """
        words = normalized.split(" ")
        norm_words_tuple = tuple(w for w in words if w)
        if not norm_words_tuple:
            return "", ()

        # Stage 1: Inflection-preserving lexical irregulars (BEFORE ال / solar / wasl / madda!)
        last_idx = len(norm_words_tuple) - 1
        expanded_words = [
            self._expand_irregular_word(w, is_last_word=(idx == last_idx), shorten_ana=shorten_ana)
            for idx, w in enumerate(norm_words_tuple)
        ]
        bait = " ".join(expanded_words)

        # Stage 2.1: Silent Alif of plural Waw (ألف التفريق)
        bait = _RE_WAW_SUKUN_ALEF.sub(WAW + SUKUN, bait)
        bait = _RE_PLURAL_WAW_ALEF.sub(WAW, bait)

        # Stage 2.2: Detach prefixes before الـ using intra-word marker so source word indices stay exact
        bait = _RE_DETACH_AL.sub(rf"\1\2{_INTRA_WORD_SEP}\3", bait)

        # Stage 2.3A: Iltiqa' al-Sakinayn BEFORE solar-lam deletion, across ALL Wasl words!
        # Strip explicit sukun on madd يْ / وْ before Wasl so they drop cleanly in Stage 2.3C
        bait = _RE_MADD_SUKUN_BEFORE_WASL.sub(r"\1", bait)
        bait = _RE_MIN_BEFORE_WASL.sub(rf"\1\2{FATHA}\3", bait)
        bait = _RE_PLURAL_MEEM_BEFORE_WASL.sub(rf"\1{DAMMA}\2", bait)
        bait = _RE_PLURAL_DIPHTHONG_WAW_BEFORE_WASL.sub(rf"\1{DAMMA}\2", bait)
        bait = _RE_SUKUN_BEFORE_WASL.sub(rf"{KASRA}\1", bait)
        bait = _RE_TANWEEN_BEFORE_WASL.sub(
            lambda m: TANWEEN_TO_HARAKA[m.group(1)] + NOON + KASRA + m.group(2),
            bait,
        )

        # Stage 2.3B: Solar Lam assimilation at start, mid-hemistich, and لِلـ
        bait = _RE_SOLAR_START.sub(rf"{ALEF_HAMZA_ABOVE}{FATHA}\1{SHADDA}", bait)
        bait = _RE_SOLAR_MID.sub(rf"\1{ALEF}\2{SHADDA}", bait)
        bait = _RE_SOLAR_LIL.sub(rf"\1\2\3{SHADDA}", bait)

        # Stage 2.3C: Long vowel before Wasl (preserving/restoring implied short vowel) + Space-Wasl
        # Preserve cross-word Wasl boundaries as _WASL_WORD_SEP so source word alignment stays exact!
        def _keep_wasl_sep(sep: str) -> str:
            return "" if sep == _INTRA_WORD_SEP else _WASL_WORD_SEP

        bait = _RE_LONG_ALEF_WASL.sub(
            lambda m: m.group(1) + (m.group(2) or FATHA) + _keep_wasl_sep(m.group(3)),
            bait,
        )
        bait = _RE_LONG_YEH_WASL.sub(
            lambda m: m.group(1) + (m.group(2) or KASRA) + _keep_wasl_sep(m.group(3)),
            bait,
        )
        bait = _RE_LONG_WAW_WASL.sub(
            lambda m: m.group(1) + (m.group(2) or DAMMA) + _keep_wasl_sep(m.group(3)),
            bait,
        )
        bait = _RE_INTRA_WASL.sub("", bait)
        bait = _RE_SPACE_WASL.sub(_WASL_WORD_SEP, bait)
        bait = bait.replace(_INTRA_WORD_SEP, "")

        # Connected non-ال Hamzat Wasl (وَاسْتَمَعَ, فَاصْبَحِينَا, بِاسْمِ, وَاتَّقَى, وَاسلَمي)
        bait = _RE_CONNECTED_WASL_SUKUN.sub(r"\1\2\3", bait)
        bait = _RE_CONNECTED_WASL_KASRA.sub(r"\1\2\3", bait)
        bait = _RE_CONNECTED_WASL_FORM8.sub(r"\1\2\3", bait)
        bait = _RE_CONNECTED_WASL_UNMARKED.sub(r"\1\2\3", bait)

        # Initial bare Alif (Hamzat Wasl pronounced at start of hemistich)
        if bait and bait[0] == ALEF:
            bait = ALEF_HAMZA_ABOVE + FATHA + bait[1:]

        # Stage 2.4: Expand Madda (آ -> أَا) AFTER ligatures & lexical expansion
        if ALEF_MADDA in bait:
            bait = bait.replace(ALEF_MADDA, ALEF_HAMZA_ABOVE + FATHA + ALEF)

        bait = _RE_DOUBLE_HARAKA.sub(r"\1", bait)
        return bait, norm_words_tuple

    def _parse_units(self, preprocessed: str, num_source_words: int) -> list[_PhoneticUnit]:
        """
        Parse preprocessed text into structured ``_PhoneticUnit`` tokens while
        cleanly discarding silent orthographic carriers (``ا``/``ى`` after Fathatan)
        without ever swallowing word-boundary spaces, and preserving exact source
        ``word_idx`` across Wasl-merged words (``_WASL_WORD_SEP``).
        """
        raw_groups = preprocessed.split(" ")
        units: list[_PhoneticUnit] = []
        max_w_idx = max(0, num_source_words - 1)
        src_w_idx = 0

        for raw_group in raw_groups:
            if not raw_group:
                continue

            sub_words = raw_group.split(_WASL_WORD_SEP)
            # Parse letters across the Wasl-merged phonological word while tracking exact src_w_idx
            parsed_in_group: list[tuple[str, str, str, bool, bool, int, str]] = []

            for sub_i, sub_word in enumerate(sub_words):
                if sub_i > 0:
                    src_w_idx += 1
                w_idx = min(src_w_idx, max_w_idx)
                word_plain = strip_tashkeel(sub_word)

                i = 0
                n = len(sub_word)
                while i < n:
                    ch = sub_word[i]
                    if ch not in LETTERS_SET:
                        i += 1
                        continue

                    haraka = ""
                    tanween = ""
                    has_shadda = False
                    is_sukun = False
                    j = i + 1
                    while j < n and sub_word[j] not in LETTERS_SET:
                        d = sub_word[j]
                        if d == SHADDA:
                            has_shadda = True
                        elif d in HARAKAT_SET:
                            haraka = d
                        elif d in TANWEEN_SET:
                            tanween = d
                        elif d == SUKUN:
                            is_sukun = True
                        j += 1

                    # Skip silent orthographic ا or ى immediately following Fathatan (كِتَابًا / هُدًى)
                    if (
                        ch in (ALEF, ALEF_MAKSURA)
                        and not haraka
                        and not tanween
                        and not has_shadda
                        and parsed_in_group
                        and parsed_in_group[-1][2] == FATHATAN
                    ):
                        i = j
                        continue

                    parsed_in_group.append((ch, haraka, tanween, has_shadda, is_sukun, w_idx, word_plain))
                    i = j

            src_w_idx += 1

            g_len = len(parsed_in_group)
            for k, (ch, haraka, tanween, has_shadda, is_sukun, w_idx, w_plain) in enumerate(parsed_in_group):
                units.append(
                    _PhoneticUnit(
                        letter=ch,
                        haraka=haraka,
                        tanween=tanween,
                        has_shadda=has_shadda,
                        is_sukun=is_sukun,
                        word_idx=w_idx,
                        is_word_start=(k == 0),
                        is_word_end=(k == g_len - 1),
                        word_plain=w_plain,
                    )
                )

        return units

    def _compile_units(
        self,
        original_text: str,
        units: list[_PhoneticUnit],
        normalized_words: tuple[str, ...],
        *,
        saturate: bool = True,
        muqayyad: bool = False,
        ha_damir_mode: str = "standard",
    ) -> ArudiAlignment:
        """
        Compile ``_PhoneticUnit``s into ``ArudiAlignment`` with a strict,
        unbreakable 1:1 bijection between non-space Arudi letters and pattern bits.

        ``ha_damir_mode``:
            - ``"standard"``: saturate pronominal ``ه`` (and ``هذه``) between two mutaharriks.
            - ``"no_ishba"``: poetic *ikhtilas/qasr* (do not saturate mid-line ``هاء الضمير``).
            - ``"after_sakin"``: poetic *ishba' ba'da sakin* (also saturate ``فِيهِ``/``عَلَيْهِ``/``مِنْهُ``).
        """
        if not units:
            return ArudiAlignment(
                original_text=original_text,
                arudi_text="",
                pattern="",
                arudi_positions=(),
                word_indices=(),
                normalized_words=normalized_words,
            )

        arudi_chars: list[str] = []
        bits: list[str] = []
        arudi_positions: list[int] = []
        word_indices: list[int] = []

        def _emit(ch: str, bit: str, w_idx: int) -> None:
            arudi_positions.append(len(arudi_chars))
            arudi_chars.append(ch)
            bits.append(bit)
            word_indices.append(w_idx)

        total = len(units)
        for idx, u in enumerate(units):
            if idx > 0 and u.is_word_start:
                arudi_chars.append(" ")

            is_last = idx == total - 1
            prev_bit = bits[-1] if bits else ""
            next_u = units[idx + 1] if idx + 1 < total else None
            next_next_u = units[idx + 2] if idx + 2 < total else None

            # Phonetic rendering of Ta Marbuta (ة -> ت when vocalized/connected, ه when paused quiescent)
            if u.letter == TEH_MARBUTA:
                if is_last and (muqayyad or u.is_sukun or (not u.haraka and not u.tanween)):
                    out_ch = HEH
                else:
                    out_ch = TEH
            else:
                out_ch = u.letter

            # Case 1: Bare Alif / Alif Maksura (always long vowel sakin "0")
            if u.letter in (ALEF, ALEF_MAKSURA):
                if prev_bit != "0":
                    _emit(out_ch, "0", u.word_idx)
                continue

            # Case 2: Geminated consonant (Shadda = sakin + mutaharrik)
            if u.has_shadda:
                if prev_bit != "0":
                    _emit(out_ch, "0", u.word_idx)
                elif is_last and muqayyad:
                    # End-of-verse pause on doubled letter after sakin (مقيد)
                    _emit(out_ch, "0", u.word_idx)
                second_bit = "0" if (is_last and muqayyad and not u.tanween) else "1"
                _emit(out_ch, second_bit, u.word_idx)
                if u.tanween:
                    if is_last and muqayyad:
                        bits[-1] = "0"
                    else:
                        _emit(NOON, "0", u.word_idx)
                continue

            # Case 3: Tanween (mutaharrik + sakin Noon)
            if u.tanween:
                if is_last and muqayyad:
                    _emit(out_ch, "0", u.word_idx)
                else:
                    _emit(out_ch, "1", u.word_idx)
                    _emit(NOON, "0", u.word_idx)
                continue

            # Case 4: Explicit short vowel (Haraka)
            if u.haraka:
                bit = "0" if (is_last and muqayyad) else "1"
                _emit(out_ch, bit, u.word_idx)

                # Mid-hemistich Ha' al-Damir (هاء الضمير / هذه) saturation — decoupled from `muqayyad`!
                if (
                    u.letter == HEH
                    and u.is_word_end
                    and not is_last
                    and u.haraka in (KASRA, DAMMA)
                    and u.word_plain not in _ROOT_HEH_PLAIN_STEMS
                ):
                    preceded_by_mutaharrik = len(bits) >= 2 and bits[-2] == "1"
                    preceded_by_sakin = len(bits) >= 2 and bits[-2] == "0"
                    should_saturate = (
                        (ha_damir_mode == "standard" and preceded_by_mutaharrik)
                        or (ha_damir_mode == "after_sakin" and (preceded_by_mutaharrik or preceded_by_sakin))
                    )
                    if should_saturate:
                        sat_ch = YEH if u.haraka == KASRA else WAW
                        _emit(sat_ch, "0", u.word_idx)
                continue

            # Case 5: Explicit Sukun
            if u.is_sukun:
                if prev_bit != "0" or is_last:
                    _emit(out_ch, "0", u.word_idx)
                continue

            # Case 6: Unmarked consonant (no haraka, no sukun, no shadda, no tanween)
            next_is_unmarked_madd_glide = (
                next_u is not None
                and not u.is_word_end
                and u.letter not in (WAW, YEH)
                and next_u.letter in (WAW, YEH)
                and not next_u.haraka
                and not next_u.tanween
                and not next_u.has_shadda
                and not next_u.is_sukun
                and (
                    next_u.is_word_end
                    or next_next_u is None
                    or next_next_u.letter not in (ALEF, ALEF_MAKSURA)
                )
            )
            if (next_u is not None and not u.is_word_end and next_u.letter in (ALEF, ALEF_MAKSURA)) or (
                next_is_unmarked_madd_glide
            ):
                # Unmarked consonant (including و/ي in أَيا / وَيا / شَرواهُما / الدُّنيا) before
                # long ا/ى, or non-glide consonant before unmarked madd و/ي, is necessarily mutaharrik
                _emit(out_ch, "1", u.word_idx)
                continue

            if u.letter in (WAW, YEH):
                # Long vowel / glide when preceded by mutaharrik (e.g. كَرِيم, نُور, فِي, قَلْبِي)
                if prev_bit == "1" and not u.is_word_start:
                    _emit(out_ch, "0", u.word_idx)
                elif prev_bit == "1" and is_last:
                    _emit(out_ch, "0", u.word_idx)
                else:
                    _emit(out_ch, "1", u.word_idx)
                continue

            if is_last:
                if muqayyad or prev_bit != "0":
                    _emit(out_ch, "0", u.word_idx)
                else:
                    _emit(out_ch, "1", u.word_idx)
                continue

            # Semi-diacritized mid-word consonant: NEVER emit consecutive mid-word 00!
            if prev_bit == "" or prev_bit == "0":
                _emit(out_ch, "1", u.word_idx)
            elif (
                next_u is not None
                and not u.is_word_end
                and (next_u.is_sukun or next_u.has_shadda or next_u.letter in (ALEF, ALEF_MAKSURA))
            ):
                _emit(out_ch, "1", u.word_idx)
            else:
                _emit(out_ch, "0", u.word_idx)

        # Stage 4: End-of-hemistich saturation (الإشباع في العروض والضرب)
        last_u = units[-1]
        if not muqayyad and saturate and bits:
            if last_u.tanween and bits[-1] == "0" and arudi_chars[arudi_positions[-1]] == NOON:
                # Replace pausal tanween Noon with matching saturation vowel (ٌ->و, ٍ->ي, ً->ا)
                sat_ch = HARAKA_TO_LONG_VOWEL[last_u.tanween]
                arudi_chars[arudi_positions[-1]] = sat_ch
            elif bits[-1] == "1":
                if last_u.haraka in HARAKA_TO_LONG_VOWEL:
                    sat_ch = HARAKA_TO_LONG_VOWEL[last_u.haraka]
                elif last_u.letter == WAW:
                    sat_ch = WAW
                elif last_u.letter == YEH:
                    sat_ch = YEH
                else:
                    sat_ch = ALEF
                _emit(sat_ch, "0", last_u.word_idx)

        effective_is_muqayyad = muqayyad or (
            last_u.is_sukun
            and not last_u.haraka
            and not last_u.tanween
            and last_u.letter not in (ALEF, ALEF_MAKSURA, WAW, YEH, HEH, TEH_MARBUTA)
        )

        return ArudiAlignment(
            original_text=original_text,
            arudi_text="".join(arudi_chars),
            pattern="".join(bits),
            arudi_positions=tuple(arudi_positions),
            word_indices=tuple(word_indices),
            normalized_words=normalized_words,
            is_muqayyad=effective_is_muqayyad,
        )

    def align_pattern(
        self,
        text: str,
        *,
        saturate: bool = True,
        muqayyad: bool = False,
    ) -> ArudiAlignment:
        """
        Convert Arabic poetic text into ``ArudiAlignment`` containing the Arudi
        phonetic text, binary metric pattern, and exact 1:1 bit-to-character mapping.
        """
        if not text or not text.strip():
            return ArudiAlignment(
                original_text=text,
                arudi_text="",
                pattern="",
                arudi_positions=(),
                word_indices=(),
                normalized_words=(),
            )

        normalized = self._normalize_input(text)
        if not normalized:
            return ArudiAlignment(
                original_text=text,
                arudi_text="",
                pattern="",
                arudi_positions=(),
                word_indices=(),
                normalized_words=(),
            )

        preprocessed, norm_words = self._preprocess(normalized, shorten_ana=True)
        units = self._parse_units(preprocessed, len(norm_words))
        return self._compile_units(
            text,
            units,
            norm_words,
            saturate=saturate,
            muqayyad=muqayyad,
        )

    def align_hemistich_variants(
        self,
        text: str,
        *,
        muqayyad: bool = False,
        include_licenses: bool = False,
    ) -> list[ArudiAlignment]:
        """
        Compile a hemistich ONCE and produce deduplicated ``ArudiAlignment`` candidates.

        Args:
            text: Input Arabic hemistich.
            muqayyad: If True, includes the quiescent-rhyme (مقيد) candidate alongside
                the saturated (مطلق) candidate (used for Ajuz). If False, includes the
                unsaturated candidate alongside the saturated candidate (used for Sadr).
            include_licenses: If True, also yields classical poetic-license variants
                (``أَنَا`` lengthened, mid-line ``هاء الضمير`` *ikhtilas* / *ishba' ba'da sakin*)
                only when the relevant constructs actually appear in ``text``.
        """
        if not text or not text.strip():
            return [
                ArudiAlignment(
                    original_text=text,
                    arudi_text="",
                    pattern="",
                    arudi_positions=(),
                    word_indices=(),
                    normalized_words=(),
                )
            ]

        normalized = self._normalize_input(text)
        if not normalized:
            return [
                ArudiAlignment(
                    original_text=text,
                    arudi_text="",
                    pattern="",
                    arudi_positions=(),
                    word_indices=(),
                    normalized_words=(),
                )
            ]

        preprocessed, norm_words = self._preprocess(normalized, shorten_ana=True)
        units = self._parse_units(preprocessed, len(norm_words))

        variants: list[ArudiAlignment] = []
        seen_patterns: set[str] = set()

        def _add(aln: ArudiAlignment) -> None:
            if aln.pattern not in seen_patterns:
                seen_patterns.add(aln.pattern)
                variants.append(aln)

        # Primary candidate: saturated (Mutlaqah / saturated Arudh)
        _add(self._compile_units(text, units, norm_words, saturate=True, muqayyad=False))

        # Secondary candidate: quiescent rhyme (Ajuz) or unsaturated ending (Sadr)
        if muqayyad:
            _add(self._compile_units(text, units, norm_words, saturate=False, muqayyad=True))
        else:
            _add(self._compile_units(text, units, norm_words, saturate=False, muqayyad=False))

        # Optional classical poetic license variants (triggered only when applicable)
        if include_licenses and units:
            has_mid_ha = any(
                u.letter == HEH
                and u.is_word_end
                and idx < len(units) - 1
                and u.haraka in (KASRA, DAMMA)
                and u.word_plain not in _ROOT_HEH_PLAIN_STEMS
                for idx, u in enumerate(units)
            )
            if has_mid_ha:
                _add(
                    self._compile_units(
                        text, units, norm_words, saturate=True, muqayyad=False, ha_damir_mode="no_ishba"
                    )
                )
                _add(
                    self._compile_units(
                        text, units, norm_words, saturate=True, muqayyad=False, ha_damir_mode="after_sakin"
                    )
                )
                if muqayyad:
                    _add(
                        self._compile_units(
                            text, units, norm_words, saturate=False, muqayyad=True, ha_damir_mode="no_ishba"
                        )
                    )

            has_mid_ana = any(
                strip_tashkeel(w) in ("أنا", "وأنا", "فأنا") for w in norm_words[:-1]
            )
            if has_mid_ana:
                pre_long, _ = self._preprocess(normalized, shorten_ana=False)
                units_long = self._parse_units(pre_long, len(norm_words))
                _add(self._compile_units(text, units_long, norm_words, saturate=True, muqayyad=False))
                if muqayyad:
                    _add(self._compile_units(text, units_long, norm_words, saturate=False, muqayyad=True))

        return variants

    def prepare_hemistich_variants(
        self,
        text: str,
        *,
        muqayyad: bool = False,
        include_licenses: bool = False,
    ) -> list[tuple[str, str]]:
        """
        Fast convenience wrapper returning deduplicated ``(arudi_text, pattern)``
        variants from a single normalization + preprocessing pass.
        """
        return [
            (aln.arudi_text, aln.pattern)
            for aln in self.align_hemistich_variants(
                text, muqayyad=muqayyad, include_licenses=include_licenses
            )
        ]

    def prepare_text(self, text: str, saturate: bool = True, muqayyad: bool = False) -> tuple[str, str]:
        """
        Converts standard Arabic text into phonetic Arudi writing and extracts its binary pattern.

        Args:
            text (str): Input Arabic verse or hemistich.
            saturate (bool): Whether to apply end-of-shatr saturation (Ishba'). Defaults to True.
            muqayyad (bool): Whether the verse has a restricted/quiescent rhyme (Muqayyad).

        Returns:
            tuple[str, str]: (arudi_phonetic_text, binary_pattern)
        """
        aln = self.align_pattern(text, saturate=saturate, muqayyad=muqayyad)
        return aln.arudi_text, aln.pattern

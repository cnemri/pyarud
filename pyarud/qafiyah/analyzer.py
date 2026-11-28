"""
Arabic Poetic Rhyme Analyzer (Ilm al-Qafiyah / علم القافية) for PyArud.

Implements classical Farahidian and Akhfashian Qafiyah theory:
- Exact Qafiyah boundary (من آخر ساكن إلى أول ساكن قبله مع المتحرك الذي قبله)
- The 6 Qafiyah letters: Rawi (الروي), Wasl (الوصل), Khuruj (الخروج),
  Ridf (الردف), Ta'sees (التأسيس), and Dakhil (الدخيل)
- The 6 Qafiyah movements: Majra (المجرى), Nafadh (النفاذ), Hadhw (الحذو),
  Ishba' (الإشباع), Rass (الرس), and Tawjih (التوجيه)
- Rhythmic classifications (المترادف، المتواتر، المتدارك، المتراكب، المتكاوس)
  and structural classifications (مطلقة/مقيدة × موصولة بلين/بهاء × مجردة/مردوفة/مؤسسة)
- Poem-level rhyme fault detection (الإقواء، الإصراف، الإكفاء، الإجازة، السناد، الإيطاء)
  and opening-verse Tasri' (التصريع) detection.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Final

from ..core.arabic import (
    normalize_ligatures,
    normalize_orthography,
    normalize_spaces,
    strip_punctuation,
    strip_tashkeel,
    strip_tatweel,
)
from ..core.constants import (
    ALEF,
    ALEF_HAMZA_ABOVE,
    ALEF_MADDA,
    ALEF_MAKSURA,
    DAMMA,
    FATHA,
    FATHATAN,
    HARAKA_NAMES,
    HARAKA_TO_LONG_VOWEL,
    HARAKAT_SET,
    HEH,
    KASRA,
    LAM,
    LETTERS_SET,
    LONG_VOWEL_TO_HARAKA,
    PHONETIC_PROXIMITY_GROUPS,
    SHADDA,
    SUKUN,
    TANWEEN_SET,
    TANWEEN_TO_HARAKA,
    TEH,
    TEH_MARBUTA,
    WAW,
    YEH,
)
from ..core.phonetics import (
    _ROOT_HEH_PLAIN_STEMS,
    ArudiAlignment,
    ArudiConverter,
)
from ..models.analysis import QafiyahAnalysis, RhymeFault
from ..models.enums import RhymeFaultType, RhymeType

# Precompiled regexes for Qafiyah surface cleanup
_RE_WAW_SUKUN_ALEF_END: Final = re.compile(f"{WAW}{SUKUN}{ALEF}$")
_RE_PLURAL_WAW_ALEF_END: Final = re.compile(f"(?<![{FATHA}{KASRA}]){WAW}{ALEF}$")

_HARAKA_AR_NAMES: Final[dict[str, str]] = {
    "fatha": "الفتحة",
    "damma": "الضمة",
    "kasra": "الكسرة",
    "sukun": "السكون",
}


@dataclass(frozen=True, slots=True)
class _QafToken:
    """Internal vocalized, shadda-unpacked phonetic token for Qafiyah analysis."""

    letter: str
    haraka: str  # FATHA / DAMMA / KASRA / ""
    tanween: str
    is_sakin: bool
    is_madd: bool
    is_shadda_half: bool
    is_wasl_alef: bool
    word_idx: int
    word_plain: str


def _canonical_rawi(rawi: str) -> str:
    """Normalize phonetically equivalent Rawi forms (vocalized ة == ت)."""
    if rawi == TEH_MARBUTA:
        return TEH
    return rawi


def _are_close_phonemes(c1: str, c2: str) -> bool:
    """True if two Arabic consonants share an articulatory proximity group (مخارج متقاربة)."""
    a = _canonical_rawi(c1)
    b = _canonical_rawi(c2)
    if a == b:
        return True
    return any(a in group and b in group for group in PHONETIC_PROXIMITY_GROUPS)


def _extract_arudi_span_without_alignment(arudi_text: str, bit_start: int, bit_end: int) -> str:
    """Slice ``arudi_text`` covering non-space indices ``[bit_start:bit_end]``."""
    positions: list[int] = [i for i, ch in enumerate(arudi_text) if ch != " "]
    n = len(positions)
    if n == 0 or bit_start >= bit_end or bit_start >= n or bit_end <= 0:
        return ""
    lo = max(0, bit_start)
    hi = min(n, bit_end)
    return arudi_text[positions[lo] : positions[hi - 1] + 1]


def _prepare_qafiyah_word(word: str) -> str:
    """Prepare a single normalized word for Qafiyah tokenization (preserving harakat & shadda)."""
    plain = strip_tashkeel(word)
    if not plain:
        return word

    # Strip trailing silent Alif of plural Waw (قَالُوا -> قَالُو, رَمَوْا -> رَمَوْ)
    word = _RE_WAW_SUKUN_ALEF_END.sub(WAW + SUKUN, word)
    word = _RE_PLURAL_WAW_ALEF_END.sub(WAW, word)

    # Handle classical silent trailing Waw of عمرو
    if plain.endswith("عمرو") and len(plain) <= 6:
        waw_pos = word.rfind(WAW)
        if waw_pos != -1:
            waw_diacs = word[waw_pos + 1 :]
            before = word[:waw_pos]
            word = (before + waw_diacs) if (waw_diacs and before and before[-1] in LETTERS_SET) else before

    # Expand unwritten alif in الله / لله so Ridf (ا) before ه is detected accurately
    if plain in ("الله", "والله", "بالله", "تالله", "فالله", "كالله", "لله", "ولله", "فلله"):
        heh_pos = word.rfind(HEH)
        if heh_pos != -1:
            end_diacs = word[heh_pos + 1 :]
            # Ensure ا precedes ه
            if heh_pos == 0 or word[heh_pos - 1] != ALEF:
                prefix_part = word[:heh_pos]
                if not prefix_part.endswith(FATHA):
                    prefix_part += FATHA
                word = prefix_part + ALEF + HEH + end_diacs

    # Expand Madda (آ -> أَا) so Ridf (الأَرْآمِ) and Ta'sees (آمِلِ) are detected accurately
    if ALEF_MADDA in word:
        word = word.replace(ALEF_MADDA, ALEF_HAMZA_ABOVE + FATHA + ALEF)

    return word


def _tokenize_for_qafiyah(text: str) -> tuple[list[_QafToken], tuple[str, ...]]:
    """
    Tokenize normalized Arabic text into vocalized, shadda-unpacked ``_QafToken``s
    while preserving word boundaries for strict intra-word Ridf and Ta'sees rules.
    """
    cleaned = strip_tatweel(text)
    cleaned = normalize_ligatures(cleaned)
    cleaned = strip_punctuation(cleaned, replace_with_space=True)
    cleaned = normalize_orthography(cleaned)
    cleaned = normalize_spaces(cleaned)
    if not cleaned:
        return [], ()

    norm_words = tuple(w for w in cleaned.split(" ") if w)
    tokens: list[_QafToken] = []

    for w_idx, orig_word in enumerate(norm_words):
        word = _prepare_qafiyah_word(orig_word)
        word_plain = strip_tashkeel(orig_word)

        # First collect letter+diacritics within the word
        raw_letters: list[tuple[str, str, str, bool, bool]] = []
        i = 0
        n = len(word)
        while i < n:
            ch = word[i]
            if ch not in LETTERS_SET:
                i += 1
                continue
            haraka = ""
            tanween = ""
            has_shadda = False
            is_sukun = False
            j = i + 1
            while j < n and word[j] not in LETTERS_SET:
                d = word[j]
                if d == SHADDA:
                    has_shadda = True
                elif d in HARAKAT_SET:
                    haraka = d
                elif d in TANWEEN_SET:
                    tanween = d
                elif d == SUKUN:
                    is_sukun = True
                j += 1

            # Skip silent orthographic carrier ا / ى immediately after Fathatan (كِتَابًا / ضَاحِكاً / هُدًى)
            if (
                ch in (ALEF, ALEF_MAKSURA)
                and not haraka
                and not tanween
                and not has_shadda
                and raw_letters
                and raw_letters[-1][2] == FATHATAN
            ):
                i = j
                continue

            raw_letters.append((ch, haraka, tanween, has_shadda, is_sukun))
            i = j

        # Convert into unpacked _QafTokens with exact madd/sakin classification
        word_tokens: list[_QafToken] = []
        for pos, (ch, haraka, tanween, has_shadda, is_sukun) in enumerate(raw_letters):
            eff_haraka = haraka or TANWEEN_TO_HARAKA.get(tanween, "")

            if has_shadda:
                # Shadda unpacks into [sakin half, vocalized half] — NEVER madd
                word_tokens.append(
                    _QafToken(
                        letter=ch,
                        haraka="",
                        tanween="",
                        is_sakin=True,
                        is_madd=False,
                        is_shadda_half=True,
                        is_wasl_alef=False,
                        word_idx=w_idx,
                        word_plain=word_plain,
                    )
                )
                word_tokens.append(
                    _QafToken(
                        letter=ch,
                        haraka=eff_haraka,
                        tanween=tanween,
                        is_sakin=is_sukun and not eff_haraka,
                        is_madd=False,
                        is_shadda_half=False,
                        is_wasl_alef=False,
                        word_idx=w_idx,
                        word_plain=word_plain,
                    )
                )
                continue

            prev_wt = word_tokens[-1] if word_tokens else None

            if ch in (ALEF, ALEF_MAKSURA):
                is_wasl = ch == ALEF and pos == 0
                word_tokens.append(
                    _QafToken(
                        letter=ch,
                        haraka="",
                        tanween="",
                        is_sakin=not is_wasl,
                        is_madd=not is_wasl,
                        is_shadda_half=False,
                        is_wasl_alef=is_wasl,
                        word_idx=w_idx,
                        word_plain=word_plain,
                    )
                )
                continue

            if ch == WAW:
                if eff_haraka:
                    # Vocalized Waw is a consonant (e.g. العَفْوُ) — NOT madd
                    word_tokens.append(
                        _QafToken(
                            letter=ch,
                            haraka=eff_haraka,
                            tanween=tanween,
                            is_sakin=False,
                            is_madd=False,
                            is_shadda_half=False,
                            is_wasl_alef=False,
                            word_idx=w_idx,
                            word_plain=word_plain,
                        )
                    )
                else:
                    # Sakin Waw: madd ONLY after Damma (or unmarked non-Fatha/non-Kasra in word interior)
                    is_madd_waw = (
                        prev_wt is not None
                        and not prev_wt.is_sakin
                        and (prev_wt.haraka == DAMMA or prev_wt.haraka == "")
                    )
                    is_sakin_waw = is_sukun or (prev_wt is not None and not prev_wt.is_sakin)
                    word_tokens.append(
                        _QafToken(
                            letter=ch,
                            haraka="",
                            tanween="",
                            is_sakin=is_sakin_waw,
                            is_madd=is_madd_waw,
                            is_shadda_half=False,
                            is_wasl_alef=False,
                            word_idx=w_idx,
                            word_plain=word_plain,
                        )
                    )
                continue

            if ch == YEH:
                if eff_haraka:
                    # Vocalized Yeh is a consonant (e.g. الظَّبْيِ) — NOT madd
                    word_tokens.append(
                        _QafToken(
                            letter=ch,
                            haraka=eff_haraka,
                            tanween=tanween,
                            is_sakin=False,
                            is_madd=False,
                            is_shadda_half=False,
                            is_wasl_alef=False,
                            word_idx=w_idx,
                            word_plain=word_plain,
                        )
                    )
                else:
                    # Sakin Yeh: madd ONLY after Kasra (or unmarked non-Fatha/non-Damma in word interior)
                    is_madd_yeh = (
                        prev_wt is not None
                        and not prev_wt.is_sakin
                        and (prev_wt.haraka == KASRA or prev_wt.haraka == "")
                    )
                    is_sakin_yeh = is_sukun or (prev_wt is not None and not prev_wt.is_sakin)
                    word_tokens.append(
                        _QafToken(
                            letter=ch,
                            haraka="",
                            tanween="",
                            is_sakin=is_sakin_yeh,
                            is_madd=is_madd_yeh,
                            is_shadda_half=False,
                            is_wasl_alef=False,
                            word_idx=w_idx,
                            word_plain=word_plain,
                        )
                    )
                continue

            # Regular consonant
            sakin_flag = is_sukun
            if not eff_haraka and not is_sukun:
                # Solar/lunar Lam right after word-initial Alif is sakin
                if ch == LAM and prev_wt is not None and prev_wt.is_wasl_alef:
                    sakin_flag = True
                elif pos == len(raw_letters) - 1 and prev_wt is not None and not prev_wt.is_sakin:
                    sakin_flag = True

            word_tokens.append(
                _QafToken(
                    letter=ch,
                    haraka=eff_haraka,
                    tanween=tanween,
                    is_sakin=sakin_flag,
                    is_madd=False,
                    is_shadda_half=False,
                    is_wasl_alef=False,
                    word_idx=w_idx,
                    word_plain=word_plain,
                )
            )

        tokens.extend(word_tokens)

    return tokens, norm_words


def _structural_classification(
    *,
    is_muqayyad: bool,
    wasl: str | None,
    ridf: str | None,
    tasees: str | None,
) -> tuple[str, str]:
    """Build classical Arabic and English structural Qafiyah typology (الأنواع التسعة)."""
    if tasees:
        mod_ar, mod_en = "مؤسسة", "Mu'assasah"
    elif ridf:
        mod_ar, mod_en = "مردوفة", "Mardufah"
    else:
        mod_ar, mod_en = "مجردة", "Mujarradah"

    if is_muqayyad:
        return f"مقيدة {mod_ar}", f"Muqayyadah {mod_en}"

    if wasl == HEH:
        return f"مطلقة {mod_ar} موصولة بهاء", f"Mutlaqah {mod_en} (Ha' Wasl)"
    return f"مطلقة {mod_ar} موصولة بلين", f"Mutlaqah {mod_en} (Madd Wasl)"


class QafiyahAnalyzer:
    """
    Analyzes Arabic poetic rhyme (علم القافية) according to classical prosody,
    including verse-level rhyme anatomy, poem-level rhyme fault detection
    (عيوب القافية), and opening-verse Tasri' (التصريع).
    """

    def __init__(self, converter: ArudiConverter | None = None) -> None:
        self.converter: ArudiConverter = converter if converter is not None else ArudiConverter()

    def analyze(
        self,
        ajuz_text: str,
        is_muqayyad: bool = False,
        *,
        arudi_text: str | None = None,
        pattern: str | None = None,
        alignment: ArudiAlignment | None = None,
    ) -> QafiyahAnalysis:
        """
        Extracts the full Qafiyah breakdown for the concluding hemistich (Ajuz).

        Args:
            ajuz_text: The concluding hemistich (or verse ending) to analyze.
            is_muqayyad: True if the poem uses a quiescent/restricted Rawi (قافية مقيدة).
            arudi_text: Optional precomputed Arudi transcription (avoids redundant conversion).
            pattern: Optional precomputed binary pattern (used together with ``arudi_text``).
            alignment: Optional precomputed ``ArudiAlignment`` (avoids redundant conversion
                and yields exact word/character Qafiyah span slicing).

        Returns:
            QafiyahAnalysis: Complete rhyme breakdown with letters, movements, spans, and types.
        """
        if not ajuz_text or not ajuz_text.strip():
            return QafiyahAnalysis(rawi="")

        # 1. Obtain Arudi phonetic alignment (reusing precomputed data when provided)
        if alignment is not None:
            resolved_arudi = alignment.arudi_text
            resolved_pattern = alignment.pattern
        elif arudi_text is not None and pattern is not None:
            resolved_arudi = arudi_text
            resolved_pattern = pattern
        else:
            alignment = self.converter.align_pattern(
                ajuz_text,
                saturate=not is_muqayyad,
                muqayyad=is_muqayyad,
            )
            resolved_arudi = alignment.arudi_text
            resolved_pattern = alignment.pattern

        # 2. Extract Qafiyah pattern boundary (Khalil's rule) & 5 rhythmic types
        qafiyah_pattern = ""
        qafiyah_type_ar = "المتواتر"
        qafiyah_type_en = "Al-Mutawatir"
        start_idx = 0
        end_idx = len(resolved_pattern)

        sakin_indices = [i for i, c in enumerate(resolved_pattern) if c == "0"]
        if len(sakin_indices) >= 2:
            last_sakin_idx = sakin_indices[-1]
            prev_sakin_idx = sakin_indices[-2]
            start_idx = max(0, prev_sakin_idx - 1)
            end_idx = last_sakin_idx + 1
            qafiyah_pattern = resolved_pattern[start_idx:end_idx]

            num_mutaharriks = max(0, last_sakin_idx - prev_sakin_idx - 1)
            if num_mutaharriks == 0:
                qafiyah_type_ar, qafiyah_type_en = "المترادف", "Al-Mutaradif"
            elif num_mutaharriks == 1:
                qafiyah_type_ar, qafiyah_type_en = "المتواتر", "Al-Mutawatir"
            elif num_mutaharriks == 2:
                qafiyah_type_ar, qafiyah_type_en = "المتدارك", "Al-Mutadarak"
            elif num_mutaharriks == 3:
                qafiyah_type_ar, qafiyah_type_en = "المتراكب", "Al-Mutarakib"
            else:
                qafiyah_type_ar, qafiyah_type_en = "المتكاوس", "Al-Mutakawis"
        elif len(sakin_indices) == 1:
            start_idx = max(0, sakin_indices[0] - 1)
            end_idx = len(resolved_pattern)
            qafiyah_pattern = resolved_pattern[start_idx:end_idx]

        # 3. Extract exact Qafiyah Arudi span and source word span
        if alignment is not None and qafiyah_pattern:
            qafiyah_arudi = alignment.slice_arudi(start_idx, end_idx)
            qafiyah_text = alignment.slice_words(start_idx, end_idx)
        elif qafiyah_pattern:
            qafiyah_arudi = _extract_arudi_span_without_alignment(resolved_arudi, start_idx, end_idx)
            words = ajuz_text.strip().split()
            word_count = qafiyah_arudi.count(" ") + 1 if qafiyah_arudi else 1
            qafiyah_text = " ".join(words[-word_count:]) if words else ""
        else:
            qafiyah_arudi = resolved_arudi
            qafiyah_text = ajuz_text.strip()

        # 4. Token-based extraction of all 6 Qafiyah letters & 6 movements
        tokens, _ = _tokenize_for_qafiyah(ajuz_text)
        if not tokens:
            return QafiyahAnalysis(
                rawi="",
                qafiyah_text=qafiyah_text,
                qafiyah_arudi=qafiyah_arudi,
                qafiyah_pattern=qafiyah_pattern,
                qafiyah_type_ar=qafiyah_type_ar,
                qafiyah_type_en=qafiyah_type_en,
            )

        (
            rawi,
            rawi_haraka,
            wasl,
            khuruj,
            ridf,
            tasees,
            dakhil,
            majra,
            nafadh,
            hadhw,
            ishba,
            rass,
            tawjih,
            effective_muqayyad,
        ) = self._extract_rhyme_components(tokens, is_muqayyad=is_muqayyad)

        classification = RhymeType.MUQAYYADAH if effective_muqayyad else RhymeType.MUTLAQAH
        struct_ar, struct_en = _structural_classification(
            is_muqayyad=effective_muqayyad,
            wasl=wasl,
            ridf=ridf,
            tasees=tasees,
        )

        return QafiyahAnalysis(
            rawi=rawi,
            rawi_haraka=rawi_haraka,
            wasl=wasl,
            khuruj=khuruj,
            ridf=ridf,
            tasees=tasees,
            dakhil=dakhil,
            qafiyah_text=qafiyah_text,
            qafiyah_arudi=qafiyah_arudi,
            qafiyah_pattern=qafiyah_pattern,
            qafiyah_type_ar=qafiyah_type_ar,
            qafiyah_type_en=qafiyah_type_en,
            rhyme_classification=classification,
            is_muqayyad=effective_muqayyad,
            majra=majra,
            nafadh=nafadh,
            hadhw=hadhw,
            ishba=ishba,
            rass=rass,
            tawjih=tawjih,
            structural_type_ar=struct_ar,
            structural_type_en=struct_en,
        )

    def _extract_rhyme_components(
        self,
        tokens: list[_QafToken],
        *,
        is_muqayyad: bool,
    ) -> tuple[
        str,  # rawi
        str,  # rawi_haraka
        str | None,  # wasl
        str | None,  # khuruj
        str | None,  # ridf
        str | None,  # tasees
        str | None,  # dakhil
        str,  # majra
        str,  # nafadh
        str,  # hadhw
        str,  # ishba
        str,  # rass
        str,  # tawjih
        bool,  # effective_muqayyad
    ]:
        """Apply the classical Farahidian Rawi / Wasl / Khuruj / Ridf / Ta'sees decision tree."""
        n = len(tokens)
        last = tokens[-1]
        rawi_idx = n - 1
        wasl: str | None = None
        khuruj: str | None = None
        nafadh = ""
        effective_muqayyad = is_muqayyad

        # Step 1: Peel off Wasl & Khuruj from the tail to locate the Rawi index
        # Case A: Tail ends in ه + madd vowel (رَسْمُهَا, مَنَازِلُهَا, كِتَابُهُو, فِيهَا, عَلَيْهَا)
        if (
            n >= 2
            and last.is_madd
            and tokens[-2].letter == HEH
            and tokens[-2].word_idx == last.word_idx
        ):
            heh_tok = tokens[-2]
            prev_before_heh = tokens[-3] if n >= 3 and tokens[-3].word_idx == heh_tok.word_idx else None
            if (
                prev_before_heh is not None
                and not prev_before_heh.is_sakin
                and heh_tok.word_plain not in _ROOT_HEH_PLAIN_STEMS
            ):
                # Pronoun Ha' after mutaharrik -> Ha' is Wasl, madd is Khuruj, preceding letter is Rawi
                khuruj = last.letter
                wasl = HEH
                nafadh_h = heh_tok.haraka or LONG_VOWEL_TO_HARAKA.get(last.letter, "")
                nafadh = HARAKA_NAMES.get(nafadh_h, "")
                rawi_idx = n - 3
                effective_muqayyad = False
            else:
                # Ha' after sakin (فِيهَا / عَلَيْهَا / عُلَاهَا) or root Ha' -> Ha' IS Rawi
                rawi_idx = n - 2
                wasl = last.letter
                effective_muqayyad = False

        # Case B: Tail ends in ه (فُلْفُلِهِ, تُقَسِّمُهُ, لَدَيْهِ, عُلَاهُ, قَتَلُوهُ, الوَجْهُ, وَجْهَهُ)
        elif last.letter == HEH:
            prev_tok = tokens[-2] if n >= 2 and tokens[-2].word_idx == last.word_idx else None
            if (
                prev_tok is not None
                and not prev_tok.is_sakin
                and last.word_plain not in _ROOT_HEH_PLAIN_STEMS
            ):
                # Pronoun Ha' after mutaharrik -> Wasl (with Khuruj if vocalized)
                wasl = HEH
                rawi_idx = n - 2
                effective_muqayyad = False
                if last.haraka and not is_muqayyad:
                    nafadh = HARAKA_NAMES.get(last.haraka, "")
                    khuruj = HARAKA_TO_LONG_VOWEL.get(last.haraka)
            else:
                # Root Ha' or Ha' preceded by sakin -> Ha' IS Rawi
                rawi_idx = n - 1
                if last.is_sakin and not last.haraka:
                    effective_muqayyad = True

        # Case C: Tail ends in ة (Ta Marbuta)
        elif last.letter == TEH_MARBUTA:
            prev_tok = tokens[-2] if n >= 2 and tokens[-2].word_idx == last.word_idx else None
            if (last.is_sakin or (is_muqayyad and not last.haraka)) and not last.haraka:
                if prev_tok is not None and not prev_tok.is_sakin:
                    # Paused هاء التأنيث الساكنة after mutaharrik (مَدْرَسَةْ) -> Wasl
                    wasl = HEH
                    rawi_idx = n - 2
                    effective_muqayyad = False
                else:
                    # Preceded by sakin (حَيَاةْ) -> Rawi مقيد
                    rawi_idx = n - 1
                    effective_muqayyad = True
            else:
                # Vocalized ة (صَلَاةُ / الحَيَاةِ / عَامَّةُ) -> Rawi
                rawi_idx = n - 1

        # Case D: Tail ends in a true madd long vowel (تَكَلَّمِي, يَتَكَلَّمَا, سَأَلُوا, مَضَى, عَلِيِّي)
        elif last.is_madd and n >= 2 and tokens[-2].word_idx == last.word_idx:
            wasl = last.letter
            rawi_idx = n - 2
            effective_muqayyad = False

        # Case E: Regular consonant (or vocalized/shadda'd/diphthong و/ي, or real ن with tanween)
        else:
            rawi_idx = n - 1
            if last.is_sakin and not last.haraka:
                effective_muqayyad = True

        # Step 2: Determine Rawi, Rawi Haraka, Majra, Wasl (from ishba'), and Tawjih
        rawi_tok = tokens[rawi_idx]
        rawi = rawi_tok.letter

        majra = ""
        tawjih = ""
        if effective_muqayyad and wasl is None:
            rawi_haraka = "sukun"
            # Tawjih (التوجيه): haraka of the vocalized consonant before quiescent Rawi
            if rawi_idx >= 1:
                before_rawi = tokens[rawi_idx - 1]
                if not before_rawi.is_sakin and before_rawi.haraka:
                    tawjih = HARAKA_NAMES.get(before_rawi.haraka, "")
        else:
            effective_muqayyad = False
            rawi_h = rawi_tok.haraka
            if not rawi_h and wasl is not None and wasl in LONG_VOWEL_TO_HARAKA:
                rawi_h = LONG_VOWEL_TO_HARAKA[wasl]
            rawi_haraka = HARAKA_NAMES.get(rawi_h, "")
            majra = rawi_haraka
            if wasl is None and rawi_h in HARAKA_TO_LONG_VOWEL:
                wasl = HARAKA_TO_LONG_VOWEL[rawi_h]

        # Step 3: Extract Ridf (+ Hadhw) OR Ta'sees + Dakhil (+ Ishba' + Rass)
        ridf: str | None = None
        tasees: str | None = None
        dakhil: str | None = None
        hadhw = ""
        ishba = ""
        rass = ""

        # Check Ridf: true madd vowel (ا/ى, و after damma, ي after kasra) directly before Rawi in SAME word
        if rawi_idx >= 1:
            prev1 = tokens[rawi_idx - 1]
            if prev1.word_idx == rawi_tok.word_idx and prev1.is_madd:
                ridf = prev1.letter
                if rawi_idx >= 2 and tokens[rawi_idx - 2].word_idx == prev1.word_idx and tokens[rawi_idx - 2].haraka:
                    hadhw = HARAKA_NAMES.get(tokens[rawi_idx - 2].haraka, "")
                else:
                    hadhw = HARAKA_NAMES.get(LONG_VOWEL_TO_HARAKA.get(ridf, ""), "")

        # Check Ta'sees + Dakhil: madd Alif separated from Rawi by exactly 1 vocalized letter in SAME word
        if ridf is None and rawi_idx >= 2:
            dakhil_tok = tokens[rawi_idx - 1]
            tasees_tok = tokens[rawi_idx - 2]
            if (
                tasees_tok.letter == ALEF
                and tasees_tok.is_madd
                and not tasees_tok.is_wasl_alef
                and tasees_tok.word_idx == rawi_tok.word_idx
                and dakhil_tok.word_idx == rawi_tok.word_idx
                and not dakhil_tok.is_sakin
                and not dakhil_tok.is_shadda_half
            ):
                tasees = ALEF
                dakhil = dakhil_tok.letter
                ishba = HARAKA_NAMES.get(dakhil_tok.haraka, "")
                if (
                    rawi_idx >= 3
                    and tokens[rawi_idx - 3].word_idx == tasees_tok.word_idx
                    and tokens[rawi_idx - 3].haraka
                ):
                    rass = HARAKA_NAMES.get(tokens[rawi_idx - 3].haraka, "fatha")
                else:
                    rass = "fatha"

        return (
            rawi,
            rawi_haraka,
            wasl,
            khuruj,
            ridf,
            tasees,
            dakhil,
            majra,
            nafadh,
            hadhw,
            ishba,
            rass,
            tawjih,
            effective_muqayyad,
        )

    def is_tasri_rhyme(
        self,
        sadr_text: str,
        ajuz_text: str,
        *,
        sadr_qafiyah: QafiyahAnalysis | None = None,
        ajuz_qafiyah: QafiyahAnalysis | None = None,
        is_muqayyad: bool = False,
    ) -> bool:
        """
        Determine whether a verse (typically verse 1 / المطلع) exhibits phonetic
        Tasri' (التصريع), where Sadr and Ajuz share the same Rawi, Majra, and Wasl.
        """
        if not sadr_text.strip() or not ajuz_text.strip():
            return False

        q_s = sadr_qafiyah if sadr_qafiyah is not None else self.analyze(sadr_text, is_muqayyad=is_muqayyad)
        q_a = ajuz_qafiyah if ajuz_qafiyah is not None else self.analyze(ajuz_text, is_muqayyad=is_muqayyad)

        if not q_s.rawi or not q_a.rawi:
            return False

        if _canonical_rawi(q_s.rawi) != _canonical_rawi(q_a.rawi):
            return False

        if q_s.is_muqayyad != q_a.is_muqayyad:
            return False

        if not q_s.is_muqayyad:
            if q_s.majra and q_a.majra and q_s.majra != q_a.majra:
                return False
            if (q_s.wasl == HEH) != (q_a.wasl == HEH):
                return False

        return True

    def detect_rhyme_faults(
        self,
        qafiyahs: Sequence[QafiyahAnalysis | None],
    ) -> list[RhymeFault]:
        """
        Detect classical poem-level rhyme faults (عيوب القافية) across verses:
        - الإقواء (Al-Iqwa'): Majra alternates between damma and kasra.
        - الإصراف (Al-Israf): Majra mixes fatha with damma or kasra.
        - الإكفاء (Al-Ikfa'): Rawi differs by phonetically proximate consonants.
        - الإجازة (Al-Ijazah): Rawi differs by phonetically distant consonants.
        - السناد (Al-Sinad): all 5 classical types (الردف، التأسيس، الحذو، الإشباع، التوجيه),
          respecting valid و/ي Ridf pairing and vocalized ة/ت Rawi equivalence.
        - الإيطاء (Al-Ita'): lexical repetition of the final rhyme word within < 7 verses (warning).
        """
        valid: list[tuple[int, QafiyahAnalysis]] = [
            (i, q) for i, q in enumerate(qafiyahs) if q is not None and q.rawi
        ]
        if len(valid) < 2:
            return []

        faults: list[RhymeFault] = []

        # 1. Rawi consistency: الإكفاء (close makharij) vs الإجازة (distant makharij)
        rawi_counts: Counter[str] = Counter(_canonical_rawi(q.rawi) for _, q in valid)
        dom_rawi = rawi_counts.most_common(1)[0][0]

        ikfa_indices: list[int] = []
        ijazah_indices: list[int] = []
        for idx, q in valid:
            c_rawi = _canonical_rawi(q.rawi)
            if c_rawi != dom_rawi:
                if _are_close_phonemes(c_rawi, dom_rawi):
                    ikfa_indices.append(idx)
                else:
                    ijazah_indices.append(idx)

        if ikfa_indices:
            faults.append(
                RhymeFault(
                    fault_type=RhymeFaultType.IKFA,
                    name_ar="الإكفاء",
                    name_en="Al-Ikfa'",
                    verse_indices=ikfa_indices,
                    description_ar=f"اختلاف حرف الروي بحرف متقارب في المخرج مع الروي السائد ({dom_rawi}).",
                    description_en=(
                        f"Rawi diverges to a phonetically close consonant relative to dominant Rawi ({dom_rawi})."
                    ),
                    severity="error",
                )
            )

        if ijazah_indices:
            faults.append(
                RhymeFault(
                    fault_type=RhymeFaultType.IJAZAH,
                    name_ar="الإجازة",
                    name_en="Al-Ijazah",
                    verse_indices=ijazah_indices,
                    description_ar=f"اختلاف حرف الروي بحرف متباعد في المخرج عن الروي السائد ({dom_rawi}).",
                    description_en=(
                        f"Rawi diverges to a phonetically distant consonant relative to dominant Rawi ({dom_rawi})."
                    ),
                    severity="error",
                )
            )

        # 2. Majra consistency (mutlaqah verses): الإقواء (damma vs kasra) & الإصراف (fatha vs damma/kasra)
        mut_majras = [
            (idx, q.majra)
            for idx, q in valid
            if not q.is_muqayyad and q.majra in ("fatha", "damma", "kasra")
        ]
        if len(mut_majras) >= 2:
            majra_counts: Counter[str] = Counter(m for _, m in mut_majras)
            if len(majra_counts) > 1:
                dom_majra = majra_counts.most_common(1)[0][0]
                iqwa_indices: list[int] = []
                israf_indices: list[int] = []
                for idx, m in mut_majras:
                    if m == dom_majra:
                        continue
                    pair = {dom_majra, m}
                    if pair == {"damma", "kasra"}:
                        iqwa_indices.append(idx)
                    else:
                        israf_indices.append(idx)

                if iqwa_indices:
                    dom_ar = _HARAKA_AR_NAMES.get(dom_majra, dom_majra)
                    faults.append(
                        RhymeFault(
                            fault_type=RhymeFaultType.IQWA,
                            name_ar="الإقواء",
                            name_en="Al-Iqwa'",
                            verse_indices=iqwa_indices,
                            description_ar=f"اختلاف حركة المجرى بين الضمة والكسرة (المجرى السائد: {dom_ar}).",
                            description_en=f"Majra alternates between damma and kasra (dominant Majra: {dom_majra}).",
                            severity="error",
                        )
                    )

                if israf_indices:
                    dom_ar = _HARAKA_AR_NAMES.get(dom_majra, dom_majra)
                    faults.append(
                        RhymeFault(
                            fault_type=RhymeFaultType.ISRAF,
                            name_ar="الإصراف",
                            name_en="Al-Israf",
                            verse_indices=israf_indices,
                            description_ar=f"اختلاف حركة المجرى بين الفتحة والضمة أو الكسرة (المجرى السائد: {dom_ar}).",
                            description_en=f"Majra mixes fatha with damma/kasra (dominant Majra: {dom_majra}).",
                            severity="error",
                        )
                    )

        # 3a. سناد الردف (Sinad al-Ridf): none vs alef vs waw/yeh (و and ي validly inter-rhyme)
        def _ridf_class(r: str | None) -> str:
            if not r:
                return "none"
            if r in (ALEF, ALEF_MAKSURA):
                return "alef"
            return "waw_yeh"

        ridf_classes = [(idx, _ridf_class(q.ridf)) for idx, q in valid]
        ridf_counts: Counter[str] = Counter(rc for _, rc in ridf_classes)
        if len(ridf_counts) > 1:
            dom_rc = ridf_counts.most_common(1)[0][0]
            sinad_ridf_indices = [idx for idx, rc in ridf_classes if rc != dom_rc]
            faults.append(
                RhymeFault(
                    fault_type=RhymeFaultType.SINAD_RIDF,
                    name_ar="سناد الردف",
                    name_en="Sinad al-Ridf",
                    verse_indices=sinad_ridf_indices,
                    description_ar="عدم التزام الردف أو الخلط بين ردف الألف وردف الواو والياء.",
                    description_en="Inconsistent Ridf presence or mixing Alif Ridf with Waw/Yeh Ridf.",
                    severity="error",
                )
            )

        # 3b. سناد التأسيس (Sinad al-Ta'sees)
        tasees_flags = [(idx, bool(q.tasees)) for idx, q in valid]
        tasees_counts: Counter[bool] = Counter(tf for _, tf in tasees_flags)
        if len(tasees_counts) > 1:
            dom_tf = tasees_counts.most_common(1)[0][0]
            sinad_tasees_indices = [idx for idx, tf in tasees_flags if tf != dom_tf]
            faults.append(
                RhymeFault(
                    fault_type=RhymeFaultType.SINAD_TASEES,
                    name_ar="سناد التأسيس",
                    name_en="Sinad al-Ta'sees",
                    verse_indices=sinad_tasees_indices,
                    description_ar="الجمع بين قوافٍ مؤسسة بألف التأسيس وأخرى غير مؤسسة.",
                    description_en="Mixing Ta'sees-bearing rhymes with rhymes lacking Ta'sees.",
                    severity="error",
                )
            )

        # 3c. سناد الحذو (Sinad al-Hadhw): fatha vs damma/kasra within same Ridf class
        # (only when Ridf class itself is consistent, avoiding double-reporting with Sinad al-Ridf)
        if len(ridf_counts) == 1:
            hadhw_entries = [(idx, q.hadhw) for idx, q in valid if q.ridf and q.hadhw]
            if len(hadhw_entries) >= 2:
                hadhw_groups = [
                    (idx, "fatha" if h == "fatha" else "high") for idx, h in hadhw_entries
                ]
                hg_counts: Counter[str] = Counter(g for _, g in hadhw_groups)
                if len(hg_counts) > 1:
                    dom_hg = hg_counts.most_common(1)[0][0]
                    sinad_hadhw_indices = [idx for idx, g in hadhw_groups if g != dom_hg]
                    faults.append(
                        RhymeFault(
                            fault_type=RhymeFaultType.SINAD_HADHW,
                            name_ar="سناد الحذو",
                            name_en="Sinad al-Hadhw",
                            verse_indices=sinad_hadhw_indices,
                            description_ar="اختلاف حركة الحذو (ما قبل الردف) بين الفتحة والضمة أو الكسرة.",
                            description_en="Hadhw (vowel preceding Ridf) mixes fatha with damma/kasra.",
                            severity="error",
                        )
                    )

        # 3d. سناد الإشباع (Sinad al-Ishba'): Dakhil vowel mismatch among Ta'sees verses
        ishba_entries = [(idx, q.ishba) for idx, q in valid if q.tasees and q.ishba]
        if len(ishba_entries) >= 2:
            ishba_counts: Counter[str] = Counter(h for _, h in ishba_entries)
            if len(ishba_counts) > 1:
                dom_ish = ishba_counts.most_common(1)[0][0]
                sinad_ishba_indices = [idx for idx, h in ishba_entries if h != dom_ish]
                has_fatha_clash = any({dom_ish, h} != {"damma", "kasra"} for _, h in ishba_entries if h != dom_ish)
                faults.append(
                    RhymeFault(
                        fault_type=RhymeFaultType.SINAD_ISHBA,
                        name_ar="سناد الإشباع",
                        name_en="Sinad al-Ishba'",
                        verse_indices=sinad_ishba_indices,
                        description_ar="اختلاف حركة الدخيل (الإشباع) بين أبيات القافية المؤسسة.",
                        description_en="Ishba' (vowel on Dakhil) varies across Ta'sees rhymes.",
                        severity="error" if has_fatha_clash else "warning",
                    )
                )

        # 3e. سناد التوجيه (Sinad al-Tawjih): pre-Rawi vowel mismatch in Muqayyad verses
        tawjih_entries = [(idx, q.tawjih) for idx, q in valid if q.is_muqayyad and q.tawjih]
        if len(tawjih_entries) >= 2:
            tawjih_counts: Counter[str] = Counter(t for _, t in tawjih_entries)
            if len(tawjih_counts) > 1:
                dom_tw = tawjih_counts.most_common(1)[0][0]
                sinad_tawjih_indices = [idx for idx, t in tawjih_entries if t != dom_tw]
                faults.append(
                    RhymeFault(
                        fault_type=RhymeFaultType.SINAD_TAWJIH,
                        name_ar="سناد التوجيه",
                        name_en="Sinad al-Tawjih",
                        verse_indices=sinad_tawjih_indices,
                        description_ar="اختلاف حركة ما قبل الروي المقيد (التوجيه) بين الأبيات.",
                        description_en="Tawjih (vowel preceding quiescent Rawi) varies across verses.",
                        severity="warning",
                    )
                )

        # 4. الإيطاء (Al-Ita'): repeated rhyme word within < 7 verses (lexical warning; homonyms excluded)
        last_seen_word: dict[str, int] = {}
        ita_indices_set: set[int] = set()
        for idx, q in valid:
            words = q.qafiyah_text.strip().split()
            if not words:
                continue
            rhyme_word_plain = strip_tashkeel(strip_punctuation(strip_tatweel(words[-1])))
            if not rhyme_word_plain:
                continue
            prev_idx = last_seen_word.get(rhyme_word_plain)
            if prev_idx is not None and (idx - prev_idx) < 7:
                ita_indices_set.add(prev_idx)
                ita_indices_set.add(idx)
            last_seen_word[rhyme_word_plain] = idx

        if ita_indices_set:
            faults.append(
                RhymeFault(
                    fault_type=RhymeFaultType.ITA,
                    name_ar="الإيطاء",
                    name_en="Al-Ita'",
                    verse_indices=sorted(ita_indices_set),
                    description_ar="تكرار كلمة القافية بلفظها قبل مرور سبعة أبيات (يُستثنى اختلاف المعنى / الجناس).",
                    description_en="Final rhyme word repeated within 7 verses (warning: valid if homonymous / Jinas).",
                    severity="warning",
                )
            )

        return faults

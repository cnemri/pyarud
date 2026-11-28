"""
Unit tests for PyArud console, compact, and Markdown formatters.
"""

from __future__ import annotations

import pytest

from pyarud.formatter import format_poem_report as legacy_format_poem_report
from pyarud.formatter import format_verse_report as legacy_format_verse_report
from pyarud.formatters import format_poem_report, format_verse_report
from pyarud.models import (
    FootAnalysis,
    FootStatus,
    MeterKey,
    MeterMatchCandidate,
    MeterTier,
    MeterVariation,
    PoemAnalysis,
    QafiyahAnalysis,
    RhymeFault,
    RhymeFaultType,
    RhymeType,
    ShatrAnalysis,
    VerseAnalysis,
)


def _sample_verse(
    *,
    score: float = 1.0,
    is_valid: bool = True,
    is_tasri: bool = True,
    with_errors: bool = False,
) -> VerseAnalysis:
    sadr_feet = [
        FootAnalysis(
            foot_index=0,
            expected_pattern="11010",
            actual_segment="11010",
            base_tafeela="فعولن",
            actual_tafeela="فعولن",
            zihaf_name_ar="سالمة",
            zihaf_name_en="Salim",
            status=FootStatus.OK,
            arudi_text="قِفَا نَبْ",
            span=(0, 5),
        ),
        FootAnalysis(
            foot_index=1,
            expected_pattern="1101010",
            actual_segment="110110",
            base_tafeela="مفاعيلن",
            actual_tafeela="مفاعلن",
            zihaf_name_ar="مقبوضة (القبض)",
            zihaf_name_en="Qabadh",
            status=FootStatus.OK if not with_errors else FootStatus.BROKEN,
            arudi_text="كِ مِنْ ذِكْرَى",
            span=(5, 11),
        ),
    ]
    ajuz_feet = [
        FootAnalysis(
            foot_index=0,
            expected_pattern="11010",
            actual_segment="1101",
            base_tafeela="فعولن",
            actual_tafeela="فعولُ",
            zihaf_name_ar="مقبوضة (القبض)",
            zihaf_name_en="Qabadh",
            status=FootStatus.OK,
            arudi_text="بِسِقْطِ",
        ),
    ]
    qafiyah = QafiyahAnalysis(
        rawi="ل",
        rawi_haraka="kasra",
        wasl="ه",
        khuruj="ي",
        ridf="ا",
        tasees="ا",
        dakhil="م",
        qafiyah_text="حَوْمَلِهِ",
        qafiyah_arudi="حَوْمَلِهِي",
        qafiyah_pattern="10110",
        qafiyah_type_ar="المتدارك",
        qafiyah_type_en="Al-Mutadarak",
        rhyme_classification=RhymeType.MUTLAQAH,
        majra="kasra",
        nafadh="kasra",
        hadhw="fatha",
        ishba="kasra",
        rass="fatha",
        tawjih="fatha",
        structural_type_ar="مطلقة موصولة بهاء مردوفة",
        structural_type_en="Mutlaqah with Ha' Wasl and Ridf",
        is_muqayyad=False,
    )
    alts = [
        MeterMatchCandidate(
            meter_key="mustateel",
            meter_name_ar="بحر المستطيل",
            meter_name_en="Al-Mustateel",
            bahr_type=MeterVariation.MUHMAL,
            score=0.92,
            is_valid_pair=True,
            tier=MeterTier.MUHMAL,
            is_tasri=False,
            zihaf_cost=2,
        )
    ]
    return VerseAnalysis(
        verse_index=0,
        sadr_text="قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ",
        ajuz_text="بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ",
        meter_key=MeterKey.TAWEEL,
        meter_name_ar="بحر الطويل",
        meter_name_en="Al-Taweel",
        bahr_type=MeterVariation.TAM,
        standard_pattern="11010 1101010",
        score=score,
        sadr=ShatrAnalysis(
            text="قِفَا نَبْكِ",
            arudi_text="قِفَا نَبْكِ مِنْ ذِكْرَى",
            pattern="11010110110",
            feet=sadr_feet,
            score=score,
            is_valid=is_valid,
        ),
        ajuz=ShatrAnalysis(
            text="بِسِقْطِ اللِّوَى",
            arudi_text="بِسِقْطِ لْلِوَى",
            pattern="1101",
            feet=ajuz_feet,
            score=score,
            is_valid=is_valid,
        ),
        qafiyah=qafiyah,
        is_valid=is_valid,
        errors=["Sadr Foot 2 is broken: expected 1101010, got 110110"] if with_errors else [],
        alternatives=alts,
        is_tasri=is_tasri,
    )


def _sample_poem(*, score: float = 1.004) -> PoemAnalysis:
    v1 = _sample_verse(score=score, is_valid=True, is_tasri=True)
    v2 = _sample_verse(score=0.72, is_valid=False, is_tasri=False, with_errors=True)
    v2.verse_index = 1
    faults = [
        RhymeFault(
            fault_type=RhymeFaultType.IQWA,
            name_ar="الإقواء",
            name_en="Iqwa",
            verse_indices=[0, 1],
            description_ar="اختلاف حركة المجرى بين الكسرة والضمة",
            description_en="Majra vowel mismatch between kasra and damma",
            severity="error",
        )
    ]
    return PoemAnalysis(
        meter_key=MeterKey.TAWEEL,
        meter_name_ar="بحر الطويل المخصّص ذو التسمية الطويلة جداً",
        meter_name_en="Al-Taweel Extended",
        bahr_type=MeterVariation.TAM,
        verses=[v1, v2],
        average_score=score,
        is_homogeneous=False,
        dominant_rawi="ل",
        total_verses=2,
        valid_verses_count=1,
        rhyme_faults=faults,
        has_tasri=True,
    )


def test_backward_compatible_imports_and_defaults() -> None:
    verse = _sample_verse()
    poem = _sample_poem()

    assert legacy_format_verse_report is format_verse_report
    assert legacy_format_poem_report is format_poem_report

    v_out = format_verse_report(verse)
    p_out = format_poem_report(poem)

    assert "بحر الطويل" in v_out
    assert "تام" in v_out
    assert "قِفَا نَبْكِ" in v_out
    assert "تقرير التحليل العروضي الشامل" in p_out
    # RTL-safe banner: no fragile fixed-width right box border
    assert "║" not in p_out


def test_score_clamping_within_0_to_100_percent() -> None:
    high_verse = _sample_verse(score=1.004)
    low_verse = _sample_verse(score=-0.25, is_valid=False)

    assert "100.0%" in format_verse_report(high_verse, color=False)
    assert "100.4%" not in format_verse_report(high_verse, color=False)
    assert "0.0%" in format_verse_report(low_verse, color=False)
    assert "-25.0%" not in format_verse_report(low_verse, color=False)

    poem = _sample_poem(score=1.05)
    assert "100.0%" in format_poem_report(poem, color=False)
    assert "105.0%" not in format_poem_report(poem, color=False)


def test_pretty_arabic_renders_all_rich_fields() -> None:
    verse = _sample_verse(is_valid=False, with_errors=True)
    out = format_verse_report(verse, lang="ar", style="pretty", color=False)

    assert "[تصريع]" in out
    assert "تام" in out
    assert "الكتابة العروضية" in out
    assert "11010110110" in out
    assert "مفاعلن [الأصل: مفاعيلن]" in out
    assert "«قِفَا نَبْ»" in out
    assert "الأخطاء والملاحظات" in out
    assert "Sadr Foot 2 is broken" in out
    # Full Qafiyah fields including khuruj, movements, structural type, arudi
    assert "الوصل: ه" in out
    assert "الخروج: ي" in out
    assert "الردف: ا" in out
    assert "التأسيس: ا (الدخيل: م)" in out
    assert "مطلقة موصولة بهاء مردوفة" in out
    assert "حَوْمَلِهِي" in out
    assert "المجرى: كسرة" in out
    assert "التوجيه: فتحة" in out
    # Alternatives
    assert "بدائل محتملة" in out
    assert "بحر المستطيل" in out


def test_pretty_english_and_poem_rhyme_faults() -> None:
    poem = _sample_poem(score=0.91)
    out = format_poem_report(poem, lang="en", style="pretty", color=False)

    assert "Prosodic Analysis Report" in out
    assert "Tam" in out
    assert "Tasri': Present in opening verse" in out
    assert "Rhyme Faults" in out
    assert "Iqwa" in out
    assert "verses: 1, 2" in out
    assert "Majra vowel mismatch" in out
    assert "Khuruj: ي" in out
    assert "Alternative Candidates" in out
    assert "Al-Mustateel" in out


def test_compact_style_ar_and_en() -> None:
    poem = _sample_poem(score=0.95)
    ar_compact = format_poem_report(poem, lang="ar", style="compact", color=False)
    en_compact = format_poem_report(poem, lang="en", style="compact", color=False)

    assert "95.0%" in ar_compact
    assert "عيوب القافية:" in ar_compact
    assert "الإقواء(1,2)" in ar_compact
    assert "[تصريع]" in ar_compact

    assert "Rhyme faults:" in en_compact
    assert "Iqwa(1,2)" in en_compact
    assert "[Tasri']" in en_compact
    assert "Alts:" in en_compact


def test_markdown_style_is_always_ansi_free() -> None:
    poem = _sample_poem(score=0.88)
    md_ar = format_poem_report(poem, lang="ar", style="markdown", color=True)
    md_en = format_poem_report(poem, lang="en", style="markdown", color=True)

    assert "\033[" not in md_ar
    assert "\033[" not in md_en
    assert "## تقرير التحليل العروضي الشامل:" in md_ar
    assert "| # | التفعيلة | الأصل | النمط | النص العروضي | الزحاف / العلة | الحالة |" in md_ar
    assert "### عيوب القافية" in md_ar
    assert "| الإقواء |" in md_ar

    assert "## Prosodic Analysis Report:" in md_en
    assert "| # | Foot | Base | Pattern | Arudi | Zihaf / 'Ilah | Status |" in md_en
    assert "### Rhyme Faults" in md_en
    assert "| Iqwa |" in md_en


def test_color_controls_and_no_color_env(monkeypatch: pytest.MonkeyPatch) -> None:
    verse = _sample_verse()

    colored = format_verse_report(verse, style="pretty", color=True)
    plain = format_verse_report(verse, style="pretty", color=False)
    assert "\033[" in colored
    assert "\033[" not in plain

    monkeypatch.setenv("NO_COLOR", "1")
    auto_no_color = format_verse_report(verse, style="pretty", color=None)
    assert "\033[" not in auto_no_color


def test_invalid_lang_and_style_raise() -> None:
    verse = _sample_verse()
    with pytest.raises(ValueError, match="Unsupported lang"):
        format_verse_report(verse, lang="fr")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="Unsupported style"):
        format_verse_report(verse, style="xml")  # type: ignore[arg-type]

"""
Integration and API tests for ArudhProcessor, top-level helpers, custom meters,
scoped registries, error handling, poem homogeneity, Tasri', rhyme faults, and shims.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import pyarud
from pyarud import (
    MUHMAL_METERS,
    ArudhProcessor,
    ArudProcessor,
    FootStatus,
    MeterKey,
    MeterNotFoundError,
    MeterRegistry,
    MeterSpec,
    MeterVariation,
    ProsodicRule,
    RhymeFaultType,
    RhymeType,
    TafeelaSpec,
    TashkeelError,
    analyze_poem,
    analyze_verse,
    scan,
)
from pyarud.meters.specs import EDMAAR, HATHATH, MUTAFAELON, QATAA, SALIM


def test_canonical_alias_and_zero_shadowed_shims() -> None:
    assert ArudProcessor is ArudhProcessor
    pkg_dir = Path(pyarud.__file__).resolve().parent
    assert not (pkg_dir / "models.py").exists()
    assert not (pkg_dir / "qafiyah.py").exists()

    # Verify all remaining compatibility shims import cleanly with key symbols
    import pyarud.arabic as s_arabic
    import pyarud.arudi as s_arudi
    import pyarud.bahr as s_bahr
    import pyarud.constants as s_const
    import pyarud.engine as s_engine
    import pyarud.formatter as s_fmt
    import pyarud.models as s_models
    import pyarud.phonetics as s_phon
    import pyarud.qafiyah as s_qaf
    import pyarud.tafeela as s_taf
    import pyarud.zihaf as s_zih

    assert hasattr(s_arabic, "validate_tashkeel")
    assert hasattr(s_arabic, "normalize_spaces")
    assert hasattr(s_arudi, "ArudiAlignment")
    assert hasattr(s_phon, "ArudiConverter")
    assert hasattr(s_const, "METER_PRIORITY")
    assert hasattr(s_bahr, "Taweel")
    assert hasattr(s_taf, "resolve_actual_tafeela_name")
    assert hasattr(s_zih, "KhabanAndQasar")
    assert hasattr(s_engine, "ExactVerseMatch")
    assert hasattr(s_fmt, "format_verse_report")
    assert hasattr(s_models, "RhymeFault")
    assert hasattr(s_qaf, "QafiyahAnalyzer")


def test_processor_registry_scoping_and_zero_global_mutation() -> None:
    base = ArudhProcessor()
    assert base.converter is base.qafiyah_analyzer.converter
    assert not base.registry.has("mustateel")
    assert base.registry.has("taweel")

    # Immutable with_meters / without_meters do NOT mutate base
    custom = MeterSpec.from_patterns(
        key="my_custom_rhythm",
        name_ar="وزني الخاص",
        name_en="My Custom Rhythm",
        sadr=["10110", "11010", "10110"],
        ajuz=["10110", "11010", "1010"],
    )
    extended = base.with_meters(custom)
    assert extended.registry.has("my_custom_rhythm")
    assert not base.registry.has("my_custom_rhythm")

    trimmed = base.without_meters("taweel")
    assert not trimmed.registry.has("taweel")
    assert base.registry.has("taweel")

    # Muhmal opt-in
    with_muhmal = ArudhProcessor(include_muhmal=True)
    for spec in MUHMAL_METERS:
        assert with_muhmal.registry.has(spec.key)
        assert not base.registry.has(spec.key)


def test_top_level_custom_args_do_not_mutate_default_processor() -> None:
    custom = MeterSpec.from_patterns(
        key="ephemeral_meter",
        name_ar="بحر مؤقت",
        name_en="Ephemeral Meter",
        sadr=["1101010", "11010"],
        ajuz=["1101010", "11010"],
    )
    # Using extra_meters at top level works and does NOT leak into default processor
    res = analyze_verse(
        "مَفَاعِيلُنْ فَعُولُنْ",
        "مَفَاعِيلُنْ فَعُولُنْ",
        forced_meter="ephemeral_meter",
        extra_meters=[custom],
    )
    assert res.meter_key == "ephemeral_meter"
    assert res.is_valid is True

    with pytest.raises(MeterNotFoundError):
        analyze_verse("مَفَاعِيلُنْ فَعُولُنْ", "مَفَاعِيلُنْ فَعُولُنْ", forced_meter="ephemeral_meter")


def test_meter_not_found_and_tashkeel_validation_errors() -> None:
    proc = ArudhProcessor()

    with pytest.raises(MeterNotFoundError):
        proc.analyze_verse("قِفَا نَبْكِ", "بِسِقْطِ اللِّوَى", forced_meter="nonexistent")

    with pytest.raises(MeterNotFoundError):
        proc.analyze_poem([], forced_meter="nonexistent")

    with pytest.raises(MeterNotFoundError):
        proc.analyze_poem([("قِفَا نَبْكِ", "")], meter_name="nonexistent")

    with pytest.raises(ValueError, match="Conflicting meter arguments"):
        proc.analyze_poem([("قِفَا نَبْكِ", "")], forced_meter="taweel", meter_name="kamel")

    assert proc.validate_tashkeel("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ") is True
    assert proc.validate_tashkeel("قفا نبك من ذكرى حبيب ومنزل") is False
    with pytest.raises(TashkeelError):
        proc.validate_tashkeel("قفا نبك من ذكرى حبيب ومنزل", raise_on_error=True)


def test_verse_analysis_rich_fields_score_bounds_and_json() -> None:
    proc = ArudhProcessor()
    v = proc.analyze_verse(
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ",
        "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ",
        verse_index=0,
    )
    assert v.meter_key == MeterKey.TAWEEL
    assert v.bahr_type == MeterVariation.TAM
    assert 0.0 <= v.score <= 1.0
    assert v.is_valid is True
    assert bool(v) is True
    assert v.is_tasri is True
    assert v.sadr is not None and len(v.sadr.feet) == 4
    assert all(f.arudi_text for f in v.sadr.feet)
    assert all(f.span is not None for f in v.sadr.feet)
    assert v.qafiyah is not None and v.qafiyah.rawi == "ل"
    assert v.qafiyah.rhyme_classification == RhymeType.MUTLAQAH
    assert v.qafiyah.is_muqayyad is False
    assert v.qafiyah.rawi_haraka == "kasra"
    assert v.ajuz is not None and v.ajuz.feet[-1].zihaf_name_en == "Qabadh"

    # UTF-8 JSON export preserves Arabic text cleanly
    payload = v.to_json()
    assert "بحر الطويل" in payload
    parsed = json.loads(payload)
    assert parsed["meter_key"] == "taweel"
    assert parsed["is_tasri"] is True
    assert parsed["sadr"]["feet"][0]["is_valid"] is True


def test_taweel_metric_tasri_verified_with_qafiyah() -> None:
    proc = ArudhProcessor()
    # Imru' al-Qays opening verse with metric + phonetic Tasri' (Salim-Salim on Taweel)
    v = proc.analyze_verse(
        "أَلَا عِمْ صَبَاحًا أَيُّهَا الطَّلَلُ الْبَالِي",
        "وَهَلْ يَعِمَنْ مَنْ كَانَ فِي الْعُصُرِ الْخَالِي",
        verse_index=0,
    )
    assert v.meter_key == MeterKey.TAWEEL
    assert v.is_valid is True
    assert v.is_tasri is True


def test_license_variant_preserves_mutlaqah_and_tasri_and_iqwa() -> None:
    proc = ArudhProcessor()

    # #28 bug #4B: Ajuz with long vowel + أَنَا license variant must remain mutlaqah & detect Tasri'
    v_lic = proc.analyze_verse(
        "أَلَا عِمْ صَبَاحًا أَيُّهَا الطَّلَلُ البَالِ",
        "وَقَالَتْ أَنَا مِنْكُمْ فَعُولُنْ وَقَدْ بَالِي",
        verse_index=0,
    )
    assert v_lic.qafiyah is not None
    assert v_lic.qafiyah.is_muqayyad is False
    assert v_lic.qafiyah.rhyme_classification == RhymeType.MUTLAQAH
    assert v_lic.is_tasri is True

    # #28 bug #1: Explicitly vocalized Taweel (فَحَوْمَلِ vs فَحَوْمَلُ) must stay mutlaqah & detect IQWA
    iqwa_poem = proc.analyze_poem(
        [
            ("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ", "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"),
            ("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلُ", "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلُ"),
        ]
    )
    assert iqwa_poem.verses[0].qafiyah is not None and iqwa_poem.verses[0].qafiyah.rawi_haraka == "kasra"
    assert iqwa_poem.verses[1].qafiyah is not None and iqwa_poem.verses[1].qafiyah.rawi_haraka == "damma"
    assert any(f.fault_type == RhymeFaultType.IQWA for f in iqwa_poem.rhyme_faults)


def test_invalid_arud_darb_pair_is_never_marked_valid() -> None:
    # Build a strict custom meter where only (SALIM, SALIM) is a valid pair,
    # and test an exact pattern with (QATAA, SALIM) — or (SALIM, QATAA) via two rules.
    foot = TafeelaSpec(key="f1", name_ar="فاعلن", name_en="Faelon", pattern="10110")
    r_a = ProsodicRule.explicit("r_a", {"10110": "1110"}, name_ar="أ", name_en="A", kind="illah", cost=0)
    r_b = ProsodicRule.explicit("r_b", {"10110": "1010"}, name_ar="ب", name_en="B", kind="illah", cost=0)
    spec = MeterSpec(
        key="strict_pair_meter",
        name_ar="بحر مقيد الزوج",
        name_en="Strict Pair Meter",
        sadr_feet=(foot, foot),
        arud_darb_rules={r_a: (r_a,), r_b: (r_b,)},
    )
    proc = ArudhProcessor(registry=MeterRegistry.from_specs([spec]))
    # Sadr ends with r_a (1110: فَعِلُنْ), Ajuz ends with r_b (1010: فَعْلُنْ) -> mismatched pair!
    v = proc.analyze_verse("فَاعِلُنْ فَعِلُنْ", "فَاعِلُنْ فَعْلُنْ")
    assert v.meter_key == "strict_pair_meter"
    assert v.is_valid is False
    assert bool(v) is False
    assert any("Incompatible Arudh-Dharb" in err for err in v.errors)


def test_custom_free_verse_and_muhmal_through_processor() -> None:
    # 1. Muhmal: Al-Mustateel (مفاعيلن فعولن مفاعيلن فعولن)
    proc_muhmal = ArudhProcessor(include_muhmal=True)
    v_m = proc_muhmal.analyze_verse(
        "لَقَدْ هَاجَ اشْتِيَاقِي غَزَالٌ فِي المَرَاعِي",
        "أَمِيرُ الحُسْنِ يَزْهُو عَلَى كُلِّ البِقَاعِ",
    )
    assert v_m.meter_key == "mustateel"
    assert v_m.bahr_type == MeterVariation.MUHMAL
    assert v_m.is_valid is True

    # 2. Free-verse Taf'ilah meter (variable length, exact & broken Viterbi alignment!)
    free_kamel = MeterSpec.free_verse(
        key="tafeela_kamel",
        name_ar="تفعيلة الكامل",
        name_en="Free-Verse Kamel",
        foot=MUTAFAELON,
        min_feet=1,
        max_feet=8,
        ending_rules=(SALIM, EDMAAR, QATAA, HATHATH),
    )
    proc_free = ArudhProcessor(registry=MeterRegistry.from_specs([free_kamel]))

    # Exact 5-foot single-shatr free-verse line
    v_ok = proc_free.analyze_verse("مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ")
    assert v_ok.meter_key == "tafeela_kamel"
    assert v_ok.bahr_type == MeterVariation.TAFEELA
    assert v_ok.is_valid is True
    assert v_ok.sadr is not None and len(v_ok.sadr.feet) == 5

    # Broken free-verse line -> Viterbi DP still aligns and localizes broken/extra foot
    v_broken = proc_free.analyze_verse("مُتَفَاعِلُنْ مُتَفَاعِلُنْ كَلَامٌ مَكْسُورٌ جِدًّا")
    assert v_broken.meter_key == "tafeela_kamel"
    assert v_broken.is_valid is False
    assert v_broken.sadr is not None and any(f.status != FootStatus.OK for f in v_broken.sadr.feet)


def test_poem_homogeneity_bahr_type_tasri_and_rhyme_faults() -> None:
    proc = ArudhProcessor()

    # 1. Mixed-meter poem MUST report is_homogeneous=False (even after consensus re-evaluation!)
    mixed = proc.analyze_poem(
        [
            ("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ", "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"),
            ("كَمُلَ الجَمَالُ مِنَ البُحُورِ الكَامِلُ", "مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُ"),
            ("فَتُوضِحَ فَالْمِقْرَاةِ لَمْ يَعْفُ رَسْمُهَا", "لِمَا نَسَجَتْهَا مِنْ جَنُوبٍ وَشَمْأَلِ"),
        ]
    )
    assert mixed.meter_key == MeterKey.TAWEEL
    assert mixed.is_homogeneous is False
    assert mixed.has_tasri is True
    # Verse 1 ends in kasra (فَحَوْمَلِ) while Verse 2 ends in damma (الكَامِلُ/مُتَفَاعِلُ) -> Iqwa fault!
    assert len(mixed.rhyme_faults) >= 1

    # 2. Sub-meter consensus bahr_type (Mukhalla' al-Baseet, NOT tam!)
    mukhalla_poem = proc.analyze_poem(
        [
            ("وَجْهُكَ يَا عَمْرُو فِيهِ طُولُ", "وَفِي وُجُوهِ الكِلَابِ طُولُ"),
            ("مُقَابِحُ الكَلْبِ فِيكَ طُرًّا", "يَزُولُ عَنْهَا وَلَا تَزُولُ"),
        ]
    )
    assert mukhalla_poem.meter_key == MeterKey.BASEET
    assert mukhalla_poem.bahr_type == MeterVariation.MUKHALLA
    assert mukhalla_poem.is_homogeneous is True
    assert mukhalla_poem.has_tasri is True
    assert 0.0 <= mukhalla_poem.average_score <= 1.0


@pytest.mark.parametrize("sep", [" * ", " ... ", "...", " | ", "   ", " # ", " - ", "\t"])
def test_unified_hemistich_separators_across_scan_and_analyze_poem(sep: str) -> None:
    sadr = "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ"
    ajuz = "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"
    combined = f"{sadr}{sep}{ajuz}"

    v = scan(combined)
    assert isinstance(v, pyarud.VerseAnalysis)
    assert v.meter_key == MeterKey.TAWEEL
    assert v.sadr_text == sadr
    assert v.ajuz_text == ajuz
    assert v.is_valid is True

    p = analyze_poem([combined])
    assert p.meter_key == MeterKey.TAWEEL
    assert p.verses[0].sadr_text == sadr
    assert p.verses[0].ajuz_text == ajuz


def test_alternatives_and_empty_input() -> None:
    proc = ArudhProcessor()
    # Pure Mustafelon x3 matches both Rajaz (salim) and Kamel (3x Idmar) -> alternatives populated!
    v = proc.analyze_verse(
        "مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ",
        "مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ",
    )
    assert v.meter_key == MeterKey.RAJAZ
    assert any(c.meter_key == "kamel" for c in v.alternatives)

    # Empty verse handled gracefully
    empty = proc.analyze_verse("   ", "")
    assert empty.meter_key == MeterKey.UNKNOWN
    assert empty.is_valid is False
    assert empty.score == 0.0

    # Empty poem handled gracefully
    empty_poem = proc.analyze_poem([])
    assert empty_poem.total_verses == 0
    assert empty_poem.meter_key == MeterKey.UNKNOWN

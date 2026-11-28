"""
PyArud: High-Performance, Zero-Dependency Arabic Prosody and Meter Analysis Engine.

Provides comprehensive tools for:
- Phonetic Arudi transcription & alignment (الكتابة العروضية)
- Metric pattern extraction (التقطيع العروضي بالترميز الثنائي)
- Classical Arabic meter identification (16 Buhur + sub-meters + opt-in Muhmal & custom meters)
- Foot-by-foot Zihaf & 'Ilal diagnosis (الزحافات والعلل)
- Classical rhyme & rhyme-fault analysis (علم القافية وعيوبها)
"""

from __future__ import annotations

from collections.abc import Sequence

__version__ = "2.0.0"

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
from .core.phonetics import ArudiAlignment, ArudiConverter
from .exceptions import (
    InvalidMeterSpecError,
    InvalidVerseError,
    MeterNotFoundError,
    ProsodyScansionError,
    PyArudError,
    TashkeelError,
)
from .formatters.console import format_poem_report, format_verse_report
from .meters.bahr import (
    AdjacentFootConstraint,
    Bahr,
    Baseet,
    BaseetMajzoo,
    BaseetMukhalla,
    Hazaj,
    Kamel,
    KamelMajzoo,
    Khafeef,
    KhafeefMajzoo,
    Madeed,
    Mudhare,
    Mujtath,
    Munsareh,
    MunsarehManhook,
    Muqtadheb,
    Mutadarak,
    MutadarakMajzoo,
    Mutakareb,
    MutakarebMajzoo,
    Rajaz,
    RajazMajzoo,
    RajazManhook,
    RajazMashtoor,
    Ramal,
    RamalMajzoo,
    Saree,
    SareeMashtoor,
    Taweel,
    Wafer,
    WaferMajzoo,
    get_all_meters,
)
from .meters.engine import (
    BrokenFootAlignment,
    BrokenShatrAlignment,
    BrokenVerseMatch,
    DeterministicProsodyEngine,
    ExactVerseMatch,
    FootVariation,
    MeterGrammar,
    ShatrDerivation,
    get_deterministic_engine,
)
from .meters.muhmal import (
    MUHMAL_METERS,
    MUHMAL_METERS_BY_KEY,
    MUMTADD,
    MUNSARID,
    MUSTATEEL,
    MUTAWAFFIR,
    MUTTAID,
    MUTTARID,
)
from .meters.registry import MeterRegistry
from .meters.specs import (
    CLASSICAL_RULES,
    CLASSICAL_TAFEELAT,
    FootSlotSpec,
    MeterBuilder,
    MeterSpec,
    ProsodicRule,
    TafeelaSpec,
    rule_from_legacy,
)
from .meters.tafeela import (
    Fae_laton,
    Faelaton,
    Faelon,
    Fawlon,
    Mafaeelon,
    Mafaelaton,
    Mafoolato,
    Mustafe_lon,
    Mustafelon,
    Mutafaelon,
    Tafeela,
)
from .meters.zihaf import (
    BaseEllahZehaf,
    NoZehafNorEllah,
)
from .models.analysis import (
    FootAnalysis,
    MeterMatchCandidate,
    PoemAnalysis,
    QafiyahAnalysis,
    RhymeFault,
    ShatrAnalysis,
    VerseAnalysis,
)
from .models.enums import (
    FootStatus,
    MeterKey,
    MeterTier,
    MeterVariation,
    RhymeFaultType,
    RhymeType,
)
from .processor import ArudhProcessor, ArudProcessor, split_verse_string
from .qafiyah.analyzer import QafiyahAnalyzer

_DEFAULT_PROCESSOR: ArudhProcessor | None = None


def _get_processor(
    *,
    registry: MeterRegistry | None = None,
    extra_meters: Sequence[MeterSpec | type[Bahr]] = (),
    include_muhmal: bool = False,
    prefer_custom: bool = False,
) -> ArudhProcessor:
    """Return the cached default classical processor, or a fresh scoped processor if customized."""
    global _DEFAULT_PROCESSOR
    if registry is not None or extra_meters or include_muhmal or prefer_custom:
        return ArudhProcessor(
            registry=registry,
            extra_meters=extra_meters,
            include_muhmal=include_muhmal,
            prefer_custom=prefer_custom,
        )
    if _DEFAULT_PROCESSOR is None:
        _DEFAULT_PROCESSOR = ArudhProcessor()
    return _DEFAULT_PROCESSOR


def analyze_verse(
    sadr: str,
    ajuz: str = "",
    forced_meter: str | None = None,
    *,
    registry: MeterRegistry | None = None,
    extra_meters: Sequence[MeterSpec | type[Bahr]] = (),
    include_muhmal: bool = False,
    prefer_custom: bool = False,
) -> VerseAnalysis:
    """Convenience top-level function to analyze a single Arabic verse."""
    proc = _get_processor(
        registry=registry,
        extra_meters=extra_meters,
        include_muhmal=include_muhmal,
        prefer_custom=prefer_custom,
    )
    return proc.analyze_verse(sadr, ajuz, forced_meter=forced_meter)


def analyze_poem(
    verses: Sequence[tuple[str, str] | Sequence[str] | str],
    forced_meter: str | None = None,
    *,
    registry: MeterRegistry | None = None,
    extra_meters: Sequence[MeterSpec | type[Bahr]] = (),
    include_muhmal: bool = False,
    prefer_custom: bool = False,
) -> PoemAnalysis:
    """Convenience top-level function to analyze a full Arabic poem."""
    proc = _get_processor(
        registry=registry,
        extra_meters=extra_meters,
        include_muhmal=include_muhmal,
        prefer_custom=prefer_custom,
    )
    return proc.analyze_poem(verses, forced_meter=forced_meter)


def scan(
    verse_or_poem: str | Sequence[tuple[str, str] | Sequence[str] | str],
    forced_meter: str | None = None,
    *,
    registry: MeterRegistry | None = None,
    extra_meters: Sequence[MeterSpec | type[Bahr]] = (),
    include_muhmal: bool = False,
    prefer_custom: bool = False,
) -> VerseAnalysis | PoemAnalysis:
    """
    Ergonomic scansion helper accepting either a single verse string
    (e.g. ``'Sadr ... Ajuz'`` or ``'Sadr * Ajuz'``) or a sequence of verses.
    """
    if isinstance(verse_or_poem, str):
        sadr, ajuz = split_verse_string(verse_or_poem)
        return analyze_verse(
            sadr,
            ajuz,
            forced_meter=forced_meter,
            registry=registry,
            extra_meters=extra_meters,
            include_muhmal=include_muhmal,
            prefer_custom=prefer_custom,
        )
    return analyze_poem(
        verse_or_poem,
        forced_meter=forced_meter,
        registry=registry,
        extra_meters=extra_meters,
        include_muhmal=include_muhmal,
        prefer_custom=prefer_custom,
    )


def to_arudi(text: str, saturate: bool = True, muqayyad: bool = False) -> tuple[str, str]:
    """Convert Arabic text to Arudi phonetic text and binary pattern."""
    return _get_processor().converter.prepare_text(text, saturate=saturate, muqayyad=muqayyad)


def get_qafiyah(ajuz_text: str, is_muqayyad: bool = False) -> QafiyahAnalysis:
    """Analyze the rhyme (Qafiyah) of an Arabic verse ending."""
    return _get_processor().qafiyah_analyzer.analyze(ajuz_text, is_muqayyad=is_muqayyad)


__all__ = [
    # Top-Level Core Classes & Functions
    "ArudProcessor",
    "ArudhProcessor",
    "ArudiAlignment",
    "ArudiConverter",
    "QafiyahAnalyzer",
    "DeterministicProsodyEngine",
    "MeterRegistry",
    "analyze_verse",
    "analyze_poem",
    "scan",
    "to_arudi",
    "get_qafiyah",
    "format_verse_report",
    "format_poem_report",
    "split_verse_string",
    # Enums & Models
    "MeterKey",
    "MeterTier",
    "MeterVariation",
    "FootStatus",
    "RhymeType",
    "RhymeFaultType",
    "FootAnalysis",
    "ShatrAnalysis",
    "QafiyahAnalysis",
    "RhymeFault",
    "VerseAnalysis",
    "PoemAnalysis",
    "MeterMatchCandidate",
    # Exceptions
    "PyArudError",
    "TashkeelError",
    "InvalidVerseError",
    "MeterNotFoundError",
    "InvalidMeterSpecError",
    "ProsodyScansionError",
    # Arabic normalizers, validators & classifiers
    "strip_tashkeel",
    "strip_tatweel",
    "strip_punctuation",
    "normalize_spaces",
    "normalize_ligatures",
    "normalize_orthography",
    "tashkeel_ratio",
    "validate_tashkeel",
    "is_arabic_letter",
    "is_long_vowel",
    "is_sun_letter",
    "is_moon_letter",
    "is_haraka",
    "is_tanween",
    "is_shadda",
    "is_sukun",
    # Custom Meter Specs, Builder & Muhmal Pack
    "ProsodicRule",
    "TafeelaSpec",
    "FootSlotSpec",
    "MeterSpec",
    "MeterBuilder",
    "rule_from_legacy",
    "CLASSICAL_RULES",
    "CLASSICAL_TAFEELAT",
    "MUHMAL_METERS",
    "MUHMAL_METERS_BY_KEY",
    "MUSTATEEL",
    "MUMTADD",
    "MUTAWAFFIR",
    "MUTTAID",
    "MUNSARID",
    "MUTTARID",
    # Classical Meters & Sub-Meters
    "Bahr",
    "AdjacentFootConstraint",
    "get_all_meters",
    "Taweel",
    "Madeed",
    "Baseet",
    "Wafer",
    "Kamel",
    "Hazaj",
    "Rajaz",
    "Ramal",
    "Saree",
    "Munsareh",
    "Khafeef",
    "Mudhare",
    "Muqtadheb",
    "Mujtath",
    "Mutakareb",
    "Mutadarak",
    "BaseetMajzoo",
    "BaseetMukhalla",
    "WaferMajzoo",
    "KamelMajzoo",
    "RajazMajzoo",
    "RajazMashtoor",
    "RajazManhook",
    "RamalMajzoo",
    "SareeMashtoor",
    "MunsarehManhook",
    "KhafeefMajzoo",
    "MutakarebMajzoo",
    "MutadarakMajzoo",
    # Feet, Zihaf & Engine Structures
    "Tafeela",
    "Fawlon",
    "Faelon",
    "Mafaeelon",
    "Mustafelon",
    "Mutafaelon",
    "Mafaelaton",
    "Mafoolato",
    "Fae_laton",
    "Mustafe_lon",
    "Faelaton",
    "BaseEllahZehaf",
    "NoZehafNorEllah",
    "MeterGrammar",
    "FootVariation",
    "ShatrDerivation",
    "ExactVerseMatch",
    "BrokenFootAlignment",
    "BrokenShatrAlignment",
    "BrokenVerseMatch",
    "get_deterministic_engine",
    "__version__",
]

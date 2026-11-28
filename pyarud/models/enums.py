"""
Enumerations for Arabic Prosody, Meters, and Rhyme Analysis.
"""

from __future__ import annotations

from enum import StrEnum


class MeterKey(StrEnum):
    """Canonical identifier keys for the 16 classical Arabic meters."""

    TAWEEL = "taweel"
    MADEED = "madeed"
    BASEET = "baseet"
    WAFER = "wafer"
    KAMEL = "kamel"
    HAZAJ = "hazaj"
    RAJAZ = "rajaz"
    RAMAL = "ramal"
    SAREE = "saree"
    MUNSAREH = "munsareh"
    KHAFEEF = "khafeef"
    MUDHARE = "mudhare"
    MUQTADHEB = "muqtadheb"
    MUJTATH = "mujtath"
    MUTAKAREB = "mutakareb"
    MUTADARAK = "mutadarak"
    UNKNOWN = "unknown"


class MeterVariation(StrEnum):
    """Sub-meter metric length and structure variations."""

    TAM = "tam"
    MAJZOO = "majzoo"
    MASHTOOR = "mashtoor"
    MANHOOK = "manhook"
    MUKHALLA = "mukhalla"
    MUHMAL = "muhmal"
    TAFEELA = "tafeela"
    CUSTOM = "custom"
    UNKNOWN = "unknown"


class MeterTier(StrEnum):
    """Classification tier controlling meter provenance and tie-break precedence."""

    CLASSICAL = "classical"
    MUHMAL = "muhmal"
    CUSTOM = "custom"


class FootStatus(StrEnum):
    """Diagnostic scansion status of an individual metric foot (Taf'eela)."""

    OK = "ok"
    BROKEN = "broken"
    MISSING = "missing"
    EXTRA_BITS = "extra_bits"


class RhymeType(StrEnum):
    """Classical Arabic rhyme movement type (حركة القافية)."""

    MUTLAQAH = "mutlaqah"  # المطلقة (Vocalized Rawi)
    MUQAYYADAH = "muqayyadah"  # المقيدة (Sakin Rawi)


class RhymeFaultType(StrEnum):
    """Classical Arabic rhyme faults (عيوب القافية)."""

    IQWA = "iqwa"  # الإقواء
    ISRAF = "israf"  # الإصراف
    IKFA = "ikfa"  # الإكفاء
    IJAZAH = "ijazah"  # الإجازة
    SINAD_RIDF = "sinad_ridf"  # سناد الردف
    SINAD_TASEES = "sinad_tasees"  # سناد التأسيس
    SINAD_HADHW = "sinad_hadhw"  # سناد الحذو
    SINAD_ISHBA = "sinad_ishba"  # سناد الإشباع
    SINAD_TAWJIH = "sinad_tawjih"  # سناد التوجيه
    ITA = "ita"  # الإيطاء


__all__ = [
    "FootStatus",
    "MeterKey",
    "MeterTier",
    "MeterVariation",
    "RhymeFaultType",
    "RhymeType",
    "StrEnum",
]

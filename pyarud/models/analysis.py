"""
Domain Models and Strongly Typed Dataclasses for Arabic Prosody Scansion.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

from .enums import (
    FootStatus,
    MeterKey,
    MeterTier,
    MeterVariation,
    RhymeFaultType,
    RhymeType,
)


def _dump_json(data: dict[str, Any], *, indent: int | None = 2, ensure_ascii: bool = False) -> str:
    return json.dumps(data, indent=indent, ensure_ascii=ensure_ascii)


@dataclass(slots=True)
class FootAnalysis:
    """Detailed metric analysis of a single poetic foot (Taf'eela)."""

    foot_index: int
    expected_pattern: str
    actual_segment: str
    base_tafeela: str = ""
    actual_tafeela: str = ""
    zihaf_name_ar: str = "سالمة"
    zihaf_name_en: str = "Salim"
    score: float = 1.0
    status: FootStatus | str = FootStatus.OK
    arudi_text: str = ""
    span: tuple[int, int] | None = None

    @property
    def is_valid(self) -> bool:
        """True if the foot matched standard or permitted Zihaf/'Ilal variations."""
        return self.status == FootStatus.OK

    def to_dict(self) -> dict[str, Any]:
        """Convert foot analysis to a JSON-serializable dictionary."""
        return {
            "foot_index": self.foot_index,
            "expected_pattern": self.expected_pattern,
            "actual_segment": self.actual_segment,
            "base_tafeela": self.base_tafeela,
            "actual_tafeela": self.actual_tafeela,
            "zihaf_name_ar": self.zihaf_name_ar,
            "zihaf_name_en": self.zihaf_name_en,
            "score": self.score,
            "status": str(self.status),
            "is_valid": self.is_valid,
            "arudi_text": self.arudi_text,
            "span": list(self.span) if self.span is not None else None,
        }

    def to_json(self, *, indent: int | None = 2, ensure_ascii: bool = False) -> str:
        """Serialize foot analysis to a UTF-8 JSON string."""
        return _dump_json(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)

    def __bool__(self) -> bool:
        return self.is_valid

    def __str__(self) -> str:
        name = self.actual_tafeela or self.base_tafeela or "تفعيلة"
        return f"{name} ({self.actual_segment}) - {self.zihaf_name_ar}"


@dataclass(slots=True)
class ShatrAnalysis:
    """Prosodic analysis of a single hemistich (Sadr or Ajuz)."""

    text: str
    arudi_text: str
    pattern: str
    feet: list[FootAnalysis] = field(default_factory=list)
    score: float = 1.0
    is_valid: bool = True

    def __iter__(self) -> Iterator[FootAnalysis]:
        """Iterate over individual feet within this hemistich."""
        return iter(self.feet)

    def __len__(self) -> int:
        """Number of feet in this hemistich."""
        return len(self.feet)

    def __getitem__(self, index: int) -> FootAnalysis:
        """Access foot analysis by index."""
        return self.feet[index]

    def __bool__(self) -> bool:
        return bool(self.text)

    def to_dict(self) -> dict[str, Any]:
        """Convert shatr analysis to a JSON-serializable dictionary."""
        return {
            "text": self.text,
            "arudi_text": self.arudi_text,
            "pattern": self.pattern,
            "score": self.score,
            "is_valid": self.is_valid,
            "feet": [f.to_dict() for f in self.feet],
        }

    def to_json(self, *, indent: int | None = 2, ensure_ascii: bool = False) -> str:
        """Serialize shatr analysis to a UTF-8 JSON string."""
        return _dump_json(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)


@dataclass(slots=True)
class QafiyahAnalysis:
    """Comprehensive Rhyme (علم القافية) extraction and classification."""

    rawi: str = ""
    rawi_haraka: str = ""
    wasl: str | None = None
    khuruj: str | None = None
    ridf: str | None = None
    tasees: str | None = None
    dakhil: str | None = None
    qafiyah_text: str = ""
    qafiyah_pattern: str = ""
    qafiyah_type_ar: str = "المتواتر"
    qafiyah_type_en: str = "Al-Mutawatir"
    rhyme_classification: RhymeType | str = RhymeType.MUTLAQAH
    majra: str = ""
    nafadh: str = ""
    hadhw: str = ""
    ishba: str = ""
    rass: str = ""
    tawjih: str = ""
    structural_type_ar: str = ""
    structural_type_en: str = ""
    qafiyah_arudi: str = ""
    is_muqayyad: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Convert rhyme analysis to a JSON-serializable dictionary."""
        return {
            "rawi": self.rawi,
            "rawi_haraka": self.rawi_haraka,
            "wasl": self.wasl,
            "khuruj": self.khuruj,
            "ridf": self.ridf,
            "tasees": self.tasees,
            "dakhil": self.dakhil,
            "qafiyah_text": self.qafiyah_text,
            "qafiyah_arudi": self.qafiyah_arudi,
            "qafiyah_pattern": self.qafiyah_pattern,
            "qafiyah_type_ar": self.qafiyah_type_ar,
            "qafiyah_type_en": self.qafiyah_type_en,
            "rhyme_classification": str(self.rhyme_classification),
            "is_muqayyad": self.is_muqayyad,
            "majra": self.majra,
            "nafadh": self.nafadh,
            "hadhw": self.hadhw,
            "ishba": self.ishba,
            "rass": self.rass,
            "tawjih": self.tawjih,
            "structural_type_ar": self.structural_type_ar,
            "structural_type_en": self.structural_type_en,
        }

    def to_json(self, *, indent: int | None = 2, ensure_ascii: bool = False) -> str:
        """Serialize rhyme analysis to a UTF-8 JSON string."""
        return _dump_json(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)

    def __bool__(self) -> bool:
        return bool(self.rawi)

    def __str__(self) -> str:
        return f"الروي: {self.rawi} ({self.rawi_haraka}) | القافية: {self.qafiyah_type_ar}"


@dataclass(slots=True)
class RhymeFault:
    """Represents a poem-level classical rhyme fault (عيب من عيوب القافية)."""

    fault_type: RhymeFaultType | str
    name_ar: str
    name_en: str
    verse_indices: list[int] = field(default_factory=list)
    description_ar: str = ""
    description_en: str = ""
    severity: str = "error"  # 'error' or 'warning'

    def to_dict(self) -> dict[str, Any]:
        """Convert rhyme fault to a JSON-serializable dictionary."""
        return {
            "fault_type": str(self.fault_type),
            "name_ar": self.name_ar,
            "name_en": self.name_en,
            "verse_indices": list(self.verse_indices),
            "description_ar": self.description_ar,
            "description_en": self.description_en,
            "severity": self.severity,
        }

    def to_json(self, *, indent: int | None = 2, ensure_ascii: bool = False) -> str:
        """Serialize rhyme fault to a UTF-8 JSON string."""
        return _dump_json(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)

    def __str__(self) -> str:
        indices = ", ".join(str(i + 1) for i in self.verse_indices)
        return f"[{self.severity.upper()}] {self.name_ar} ({self.name_en}) — أبيات: {indices}"


@dataclass(slots=True)
class MeterMatchCandidate:
    """Candidate meter match used for disambiguation and alternative reporting."""

    meter_key: str
    meter_name_ar: str = ""
    meter_name_en: str = ""
    bahr_type: MeterVariation | str = MeterVariation.TAM
    score: float = 0.0
    is_valid_pair: bool = True
    tier: MeterTier | str = MeterTier.CLASSICAL
    is_tasri: bool = False
    zihaf_cost: int = 0
    valid_pair: bool | None = None
    sadr_match: dict[str, Any] | None = None
    ajuz_match: dict[str, Any] | None = None
    sadr_input_pattern: str = ""
    ajuz_input_pattern: str = ""

    def __post_init__(self) -> None:
        if self.valid_pair is not None:
            self.is_valid_pair = self.valid_pair
        else:
            self.valid_pair = self.is_valid_pair

    def to_dict(self) -> dict[str, Any]:
        """Convert match candidate to a JSON-serializable dictionary."""
        return {
            "meter_key": self.meter_key,
            "meter_name_ar": self.meter_name_ar,
            "meter_name_en": self.meter_name_en,
            "bahr_type": str(self.bahr_type),
            "tier": str(self.tier),
            "score": self.score,
            "is_valid_pair": self.is_valid_pair,
            "is_tasri": self.is_tasri,
            "zihaf_cost": self.zihaf_cost,
            "sadr_input_pattern": self.sadr_input_pattern,
            "ajuz_input_pattern": self.ajuz_input_pattern,
        }

    def to_json(self, *, indent: int | None = 2, ensure_ascii: bool = False) -> str:
        """Serialize match candidate to a UTF-8 JSON string."""
        return _dump_json(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)


@dataclass(slots=True)
class VerseAnalysis:
    """Full prosodic analysis of an entire poetic verse (Bait)."""

    verse_index: int = 0
    sadr_text: str = ""
    ajuz_text: str = ""
    meter_key: MeterKey | str = MeterKey.UNKNOWN
    meter_name_ar: str = "غير معروف"
    meter_name_en: str = "Unknown"
    bahr_type: MeterVariation | str = MeterVariation.TAM
    standard_pattern: str = ""
    score: float = 0.0
    sadr: ShatrAnalysis | None = None
    ajuz: ShatrAnalysis | None = None
    qafiyah: QafiyahAnalysis | None = None
    is_valid: bool = True
    errors: list[str] = field(default_factory=list)
    alternatives: list[MeterMatchCandidate] = field(default_factory=list)
    is_tasri: bool = False

    @property
    def meter(self) -> str:
        """Alias for meter_key for ergonomic access."""
        return str(self.meter_key)

    @property
    def is_sound(self) -> bool:
        """Alias for is_valid."""
        return self.is_valid

    def __bool__(self) -> bool:
        """Truthiness of the verse evaluation: True iff the verse is metrically valid."""
        return self.is_valid

    def __str__(self) -> str:
        status = "صحيح" if self.is_valid else "مكسور"
        return f"[{self.meter_name_ar} ({self.bahr_type})] {self.sadr_text} ... {self.ajuz_text} ({status})"

    def to_dict(self) -> dict[str, Any]:
        """Convert entire verse analysis to a deeply nested JSON-serializable dictionary."""
        return {
            "verse_index": self.verse_index,
            "sadr_text": self.sadr_text,
            "ajuz_text": self.ajuz_text,
            "meter_key": str(self.meter_key),
            "meter_name_ar": self.meter_name_ar,
            "meter_name_en": self.meter_name_en,
            "bahr_type": str(self.bahr_type),
            "standard_pattern": self.standard_pattern,
            "score": self.score,
            "is_valid": self.is_valid,
            "is_tasri": self.is_tasri,
            "errors": list(self.errors),
            "sadr": self.sadr.to_dict() if self.sadr is not None else None,
            "ajuz": self.ajuz.to_dict() if self.ajuz is not None else None,
            "qafiyah": self.qafiyah.to_dict() if self.qafiyah is not None else None,
            "alternatives": [c.to_dict() for c in self.alternatives],
        }

    def to_json(self, *, indent: int | None = 2, ensure_ascii: bool = False) -> str:
        """Serialize verse analysis to a UTF-8 JSON string."""
        return _dump_json(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)


@dataclass(slots=True)
class PoemAnalysis:
    """Comprehensive prosodic and metric analysis of an entire multi-verse poem."""

    meter_key: MeterKey | str = MeterKey.UNKNOWN
    meter_name_ar: str = "غير محدد"
    meter_name_en: str = "Unknown"
    bahr_type: MeterVariation | str = MeterVariation.UNKNOWN
    verses: list[VerseAnalysis] = field(default_factory=list)
    average_score: float = 0.0
    is_homogeneous: bool = True
    dominant_rawi: str | None = None
    total_verses: int = 0
    valid_verses_count: int = 0
    rhyme_faults: list[RhymeFault] = field(default_factory=list)
    has_tasri: bool = False

    def __iter__(self) -> Iterator[VerseAnalysis]:
        """Iterate over the verses in the poem."""
        return iter(self.verses)

    def __len__(self) -> int:
        """Total number of verses in the poem."""
        return len(self.verses)

    def __getitem__(self, index: int) -> VerseAnalysis:
        """Access a verse analysis by index."""
        return self.verses[index]

    def __bool__(self) -> bool:
        """True if the poem has analyzed verses and a recognized meter."""
        return bool(self.verses) and self.meter_key != MeterKey.UNKNOWN

    def __str__(self) -> str:
        return (
            f"Poem({self.meter_name_ar}, {self.total_verses} verses, "
            f"{self.valid_verses_count} valid, avg_score={self.average_score:.2f})"
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert entire poem analysis to a JSON-serializable dictionary."""
        return {
            "meter_key": str(self.meter_key),
            "meter_name_ar": self.meter_name_ar,
            "meter_name_en": self.meter_name_en,
            "bahr_type": str(self.bahr_type),
            "average_score": self.average_score,
            "is_homogeneous": self.is_homogeneous,
            "dominant_rawi": self.dominant_rawi,
            "total_verses": self.total_verses,
            "valid_verses_count": self.valid_verses_count,
            "has_tasri": self.has_tasri,
            "rhyme_faults": [f.to_dict() for f in self.rhyme_faults],
            "verses": [v.to_dict() for v in self.verses],
        }

    def to_json(self, *, indent: int | None = 2, ensure_ascii: bool = False) -> str:
        """Serialize poem analysis to a UTF-8 JSON string."""
        return _dump_json(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)


__all__ = [
    "FootAnalysis",
    "MeterMatchCandidate",
    "PoemAnalysis",
    "QafiyahAnalysis",
    "RhymeFault",
    "ShatrAnalysis",
    "VerseAnalysis",
]

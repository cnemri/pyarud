"""
Core Prosody Processor and Poetic Meter Detector for PyArud.

Coordinates Arudi phonetic alignment, unified deterministic grammar scansion,
slot-level Viterbi broken-verse diagnosis, custom meter registries, and classical
Qafiyah (rhyme & rhyme-fault) analysis — with zero global mutable state.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from typing import Any

from .core.arabic import validate_tashkeel as _validate_tashkeel
from .core.constants import METER_PRIORITY
from .core.phonetics import ArudiAlignment, ArudiConverter
from .exceptions import MeterNotFoundError
from .meters.bahr import Bahr
from .meters.engine import (
    BrokenVerseMatch,
    DeterministicProsodyEngine,
    ExactVerseMatch,
)
from .meters.muhmal import MUHMAL_METERS
from .meters.registry import MeterRegistry
from .meters.specs import MeterSpec
from .models.analysis import (
    FootAnalysis,
    MeterMatchCandidate,
    PoemAnalysis,
    QafiyahAnalysis,
    ShatrAnalysis,
    VerseAnalysis,
)
from .models.enums import FootStatus, MeterKey, MeterVariation
from .qafiyah.analyzer import QafiyahAnalyzer

# Unified hemistich separators shared across scan() and analyze_poem()
HEMISTICH_SEPARATORS: tuple[str, ...] = (
    " * ",
    " ... ",
    "...",
    " | ",
    "   ",
    " # ",
    " - ",
    "\t",
)


def split_verse_string(line: str) -> tuple[str, str]:
    """Split a single verse string into ``(sadr, ajuz)`` using canonical separators."""
    for sep in HEMISTICH_SEPARATORS:
        if sep in line:
            left, right = line.split(sep, 1)
            return left.strip(), right.strip()
    return line.strip(), ""


def _coerce_meter_key(key: str) -> MeterKey | str:
    try:
        return MeterKey(key)
    except ValueError:
        return key


def _coerce_variation(variation: str) -> MeterVariation | str:
    try:
        return MeterVariation(variation)
    except ValueError:
        return variation


def _clamp_score(score: float) -> float:
    return round(max(0.0, min(1.0, float(score))), 4)


def _select_alignment(
    alignments: Sequence[ArudiAlignment],
    target_pattern: str,
) -> ArudiAlignment:
    for aln in alignments:
        if aln.pattern == target_pattern:
            return aln
    return alignments[0]


def _attach_arudi_slices(feet: list[FootAnalysis], alignment: ArudiAlignment) -> list[FootAnalysis]:
    """Populate space-preserving ``arudi_text`` on each foot from ``alignment``."""
    for foot in feet:
        if foot.status == FootStatus.MISSING or foot.span is None:
            foot.arudi_text = ""
        else:
            foot.arudi_text = alignment.slice_arudi(foot.span[0], foot.span[1])
    return feet


class ArudhProcessor:
    """
    Prosodic Engine for Arabic Poetry.

    Performs phonetic Arudi alignment, deterministic meter identification across
    classical, Muhmal, free-verse, and custom user-defined meters, foot-by-foot
    Zihaf/'Ilal diagnosis, and poem-level Qafiyah & rhyme-fault analysis.
    """

    def __init__(
        self,
        custom_replacements: dict[str, str] | None = None,
        *,
        registry: MeterRegistry | None = None,
        extra_meters: Sequence[MeterSpec | type[Bahr]] = (),
        include_muhmal: bool = False,
        prefer_custom: bool = False,
    ) -> None:
        if registry is not None:
            resolved_registry = registry.with_meters(*MUHMAL_METERS) if include_muhmal else registry
        else:
            resolved_registry = (
                MeterRegistry.classical_with_muhmal() if include_muhmal else MeterRegistry.classical()
            )
        if extra_meters:
            resolved_registry = resolved_registry.with_meters(*extra_meters)

        self._custom_replacements: dict[str, str] | None = (
            dict(custom_replacements) if custom_replacements else None
        )
        self._registry: MeterRegistry = resolved_registry
        self._prefer_custom: bool = prefer_custom

        self.converter: ArudiConverter = ArudiConverter(custom_replacements=self._custom_replacements)
        self.qafiyah_analyzer: QafiyahAnalyzer = QafiyahAnalyzer(converter=self.converter)
        self.engine: DeterministicProsodyEngine = self._registry.create_engine(prefer_custom=prefer_custom)

    @property
    def registry(self) -> MeterRegistry:
        """The immutable ``MeterRegistry`` backing this processor."""
        return self._registry

    @property
    def prefer_custom(self) -> bool:
        """Whether custom/Muhmal meters outrank classical meters on exact tie-breaks."""
        return self._prefer_custom

    def with_meters(
        self,
        *meters: MeterSpec | type[Bahr],
        prefer_custom: bool | None = None,
    ) -> ArudhProcessor:
        """Return a new scoped ``ArudhProcessor`` with ``meters`` added (non-mutating)."""
        eff_prefer = self._prefer_custom if prefer_custom is None else prefer_custom
        return ArudhProcessor(
            custom_replacements=self._custom_replacements,
            registry=self._registry.with_meters(*meters),
            prefer_custom=eff_prefer,
        )

    def without_meters(self, *keys: str) -> ArudhProcessor:
        """Return a new scoped ``ArudhProcessor`` excluding meter keys in ``keys`` (non-mutating)."""
        return ArudhProcessor(
            custom_replacements=self._custom_replacements,
            registry=self._registry.without_meters(*keys),
            prefer_custom=self._prefer_custom,
        )

    def list_meters(self) -> list[MeterSpec]:
        """Return all ``MeterSpec`` definitions registered in this processor."""
        return self._registry.list_meters()

    def validate_tashkeel(
        self,
        text: str,
        *,
        min_ratio: float = 0.4,
        raise_on_error: bool = False,
    ) -> bool:
        """Validate that ``text`` carries sufficient diacritization for accurate scansion."""
        return _validate_tashkeel(text, min_ratio=min_ratio, raise_on_error=raise_on_error)

    def _validate_target_meter(self, meter_key: str | None) -> None:
        if meter_key is not None and not self._registry.has(meter_key):
            raise MeterNotFoundError(
                f"Meter '{meter_key}' is not registered in this processor's MeterRegistry."
            )

    def _build_exact_verse_analysis(
        self,
        best: ExactVerseMatch,
        alternatives: list[MeterMatchCandidate],
        sadr_text: str,
        ajuz_text: str,
        sadr_alignments: Sequence[ArudiAlignment],
        ajuz_alignments: Sequence[ArudiAlignment],
        verse_index: int,
    ) -> VerseAnalysis:
        grammar = best.grammar
        chosen_sadr_aln = _select_alignment(sadr_alignments, best.sadr_candidate[1])
        chosen_ajuz_aln = (
            _select_alignment(ajuz_alignments, best.ajuz_candidate[1])
            if (ajuz_text and best.ajuz_candidate is not None and ajuz_alignments)
            else None
        )

        sadr_feet = _attach_arudi_slices(best.sadr_deriv.to_foot_analyses(), chosen_sadr_aln)
        ajuz_feet = (
            _attach_arudi_slices(best.ajuz_deriv.to_foot_analyses(), chosen_ajuz_aln)
            if (best.ajuz_deriv is not None and chosen_ajuz_aln is not None)
            else None
        )

        sadr_analysis = ShatrAnalysis(
            text=sadr_text,
            arudi_text=chosen_sadr_aln.arudi_text,
            pattern=chosen_sadr_aln.pattern,
            feet=sadr_feet,
            score=1.0,
            is_valid=True,
        )
        ajuz_analysis = (
            ShatrAnalysis(
                text=ajuz_text,
                arudi_text=chosen_ajuz_aln.arudi_text,
                pattern=chosen_ajuz_aln.pattern,
                feet=ajuz_feet or [],
                score=1.0,
                is_valid=True,
            )
            if (ajuz_text and chosen_ajuz_aln is not None)
            else None
        )

        # Qafiyah analysis reusing precomputed Ajuz alignment (zero redundant conversion)
        qafiyah_obj: QafiyahAnalysis | None = None
        ajuz_is_muqayyad = False
        if ajuz_text and chosen_ajuz_aln is not None:
            ajuz_is_muqayyad = chosen_ajuz_aln.is_muqayyad
            qafiyah_obj = self.qafiyah_analyzer.analyze(
                ajuz_text,
                is_muqayyad=ajuz_is_muqayyad,
                alignment=chosen_ajuz_aln,
            )

        # Verify Tasri' (التصريع) via QafiyahAnalyzer when a Tasri' derivation wins or on verse 0
        is_tasri = False
        if ajuz_text and (best.is_tasri or verse_index == 0):
            sadr_qaf = self.qafiyah_analyzer.analyze(
                sadr_text,
                is_muqayyad=chosen_sadr_aln.is_muqayyad,
                alignment=chosen_sadr_aln,
            )
            rhyme_tasri = self.qafiyah_analyzer.is_tasri_rhyme(
                sadr_text,
                ajuz_text,
                sadr_qafiyah=sadr_qaf,
                ajuz_qafiyah=qafiyah_obj,
                is_muqayyad=ajuz_is_muqayyad,
            )
            is_tasri = rhyme_tasri

        sadr_std = " ".join(f.pattern for f in best.sadr_deriv.feet)
        ajuz_std = (" " + " ".join(f.pattern for f in best.ajuz_deriv.feet)) if best.ajuz_deriv else ""
        standard_pattern = (sadr_std + ajuz_std).strip()

        errors: list[str] = []
        is_valid = True
        if not best.is_valid_pair:
            is_valid = False
            arud_k = best.sadr_deriv.arudh_or_dharb_key
            darb_k = best.ajuz_deriv.arudh_or_dharb_key if best.ajuz_deriv else ""
            errors.append(
                f"Incompatible Arudh-Dharb pairing for {grammar.name_en} ({arud_k} / {darb_k})."
            )

        return VerseAnalysis(
            verse_index=verse_index,
            sadr_text=sadr_text,
            ajuz_text=ajuz_text,
            meter_key=_coerce_meter_key(grammar.meter_key),
            meter_name_ar=grammar.name_ar,
            meter_name_en=grammar.name_en,
            bahr_type=_coerce_variation(grammar.bahr_type),
            standard_pattern=standard_pattern,
            score=_clamp_score(best.score),
            sadr=sadr_analysis,
            ajuz=ajuz_analysis,
            qafiyah=qafiyah_obj,
            is_valid=is_valid,
            errors=errors,
            alternatives=alternatives,
            is_tasri=is_tasri,
        )

    def _build_broken_verse_analysis(
        self,
        best: BrokenVerseMatch,
        alternatives: list[MeterMatchCandidate],
        sadr_text: str,
        ajuz_text: str,
        sadr_alignments: Sequence[ArudiAlignment],
        ajuz_alignments: Sequence[ArudiAlignment],
        verse_index: int,
    ) -> VerseAnalysis:
        grammar = best.grammar
        chosen_sadr_aln = _select_alignment(sadr_alignments, best.sadr_candidate[1])
        chosen_ajuz_aln = (
            _select_alignment(ajuz_alignments, best.ajuz_candidate[1])
            if (ajuz_text and best.ajuz_candidate is not None and ajuz_alignments)
            else None
        )

        sadr_feet = _attach_arudi_slices(
            [f.to_foot_analysis() for f in best.sadr_alignment.feet],
            chosen_sadr_aln,
        )
        ajuz_feet = (
            _attach_arudi_slices(
                [f.to_foot_analysis() for f in best.ajuz_alignment.feet],
                chosen_ajuz_aln,
            )
            if (best.ajuz_alignment is not None and chosen_ajuz_aln is not None)
            else None
        )

        sadr_score = _clamp_score(best.sadr_alignment.score)
        sadr_valid = best.sadr_alignment.is_valid and all(f.is_valid for f in sadr_feet)
        sadr_analysis = ShatrAnalysis(
            text=sadr_text,
            arudi_text=chosen_sadr_aln.arudi_text,
            pattern=chosen_sadr_aln.pattern,
            feet=sadr_feet,
            score=sadr_score,
            is_valid=sadr_valid,
        )

        ajuz_analysis: ShatrAnalysis | None = None
        if ajuz_text and best.ajuz_alignment is not None and chosen_ajuz_aln is not None:
            ajuz_score = _clamp_score(best.ajuz_alignment.score)
            ajuz_valid = best.ajuz_alignment.is_valid and all(f.is_valid for f in (ajuz_feet or []))
            ajuz_analysis = ShatrAnalysis(
                text=ajuz_text,
                arudi_text=chosen_ajuz_aln.arudi_text,
                pattern=chosen_ajuz_aln.pattern,
                feet=ajuz_feet or [],
                score=ajuz_score,
                is_valid=ajuz_valid,
            )

        qafiyah_obj: QafiyahAnalysis | None = None
        ajuz_is_muqayyad = False
        if ajuz_text and chosen_ajuz_aln is not None:
            ajuz_is_muqayyad = chosen_ajuz_aln.is_muqayyad
            qafiyah_obj = self.qafiyah_analyzer.analyze(
                ajuz_text,
                is_muqayyad=ajuz_is_muqayyad,
                alignment=chosen_ajuz_aln,
            )

        is_tasri = False
        if ajuz_text and (best.is_tasri or verse_index == 0):
            sadr_qaf = self.qafiyah_analyzer.analyze(
                sadr_text,
                is_muqayyad=chosen_sadr_aln.is_muqayyad,
                alignment=chosen_sadr_aln,
            )
            is_tasri = self.qafiyah_analyzer.is_tasri_rhyme(
                sadr_text,
                ajuz_text,
                sadr_qafiyah=sadr_qaf,
                ajuz_qafiyah=qafiyah_obj,
                is_muqayyad=ajuz_is_muqayyad,
            )

        sadr_exp = best.sadr_alignment.expected_pattern
        ajuz_exp = best.ajuz_alignment.expected_pattern if best.ajuz_alignment else ""
        standard_pattern = (sadr_exp + (" " + ajuz_exp if ajuz_exp else "")).strip()

        combined_score = _clamp_score(best.score)
        is_valid = (
            best.is_valid_pair
            and combined_score >= 0.85
            and sadr_analysis.is_valid
            and (ajuz_analysis is None or ajuz_analysis.is_valid)
        )

        errors: list[str] = []
        if not best.is_valid_pair:
            arud_k = best.sadr_alignment.arudh_or_dharb_key
            darb_k = best.ajuz_alignment.arudh_or_dharb_key if best.ajuz_alignment else ""
            errors.append(
                f"Incompatible Arudh-Dharb pairing for {grammar.name_en} ({arud_k} / {darb_k})."
            )
        if combined_score < 0.85:
            errors.append(f"Low metric similarity score: {combined_score:.2f}")
        for foot in sadr_feet:
            if not foot.is_valid:
                errors.append(
                    f"Sadr Foot {foot.foot_index + 1} is {foot.status}: "
                    f"expected {foot.expected_pattern}, got {foot.actual_segment}"
                )
        if ajuz_feet:
            for foot in ajuz_feet:
                if not foot.is_valid:
                    errors.append(
                        f"Ajuz Foot {foot.foot_index + 1} is {foot.status}: "
                        f"expected {foot.expected_pattern}, got {foot.actual_segment}"
                    )

        return VerseAnalysis(
            verse_index=verse_index,
            sadr_text=sadr_text,
            ajuz_text=ajuz_text,
            meter_key=_coerce_meter_key(grammar.meter_key),
            meter_name_ar=grammar.name_ar,
            meter_name_en=grammar.name_en,
            bahr_type=_coerce_variation(grammar.bahr_type),
            standard_pattern=standard_pattern,
            score=combined_score,
            sadr=sadr_analysis,
            ajuz=ajuz_analysis,
            qafiyah=qafiyah_obj,
            is_valid=is_valid,
            errors=errors,
            alternatives=alternatives,
            is_tasri=is_tasri,
        )

    def analyze_verse(
        self,
        sadr_text: str,
        ajuz_text: str | None = None,
        forced_meter: str | None = None,
        verse_index: int = 0,
    ) -> VerseAnalysis:
        """
        Analyze a single poetic verse (Sadr and optional Ajuz).

        Args:
            sadr_text: First hemistich (الصدر).
            ajuz_text: Optional second hemistich (العجز).
            forced_meter: Target meter key to constrain analysis against.
                Raises ``MeterNotFoundError`` if not registered.
            verse_index: Zero-based index of the verse in its poem.

        Returns:
            VerseAnalysis: Strongly typed prosodic, metric, and Qafiyah breakdown.
        """
        self._validate_target_meter(forced_meter)
        ajuz_str = ajuz_text or ""

        # Compile hemistich variants ONCE (reused for exact matching, fallback, & Qafiyah)
        sadr_alignments = self.converter.align_hemistich_variants(
            sadr_text,
            muqayyad=False,
            include_licenses=False,
        )
        ajuz_alignments = (
            self.converter.align_hemistich_variants(
                ajuz_str,
                muqayyad=True,
                include_licenses=False,
            )
            if ajuz_str.strip()
            else []
        )

        sadr_cands = [(a.arudi_text, a.pattern) for a in sadr_alignments if a.pattern]
        ajuz_cands = [(a.arudi_text, a.pattern) for a in ajuz_alignments if a.pattern]

        if not sadr_cands:
            return VerseAnalysis(
                verse_index=verse_index,
                sadr_text=sadr_text,
                ajuz_text=ajuz_str,
                meter_key=MeterKey.UNKNOWN,
                meter_name_ar="بحر غير محدد",
                meter_name_en="Unknown Meter",
                bahr_type=MeterVariation.UNKNOWN,
                standard_pattern="",
                score=0.0,
                sadr=ShatrAnalysis(text=sadr_text, arudi_text="", pattern="", score=0.0, is_valid=False),
                ajuz=(
                    ShatrAnalysis(text=ajuz_str, arudi_text="", pattern="", score=0.0, is_valid=False)
                    if ajuz_str
                    else None
                ),
                is_valid=False,
                errors=["Could not determine poetic meter."],
            )

        # 1. Exact deterministic grammar matching
        exact_matches = self.engine.match_verse_detailed(
            sadr_cands,
            ajuz_cands,
            target_meter=forced_meter,
        )

        # 1b. Classical poetic-license fallback (أَنَا lengthening, mid-line هاء الضمير ikhtilas/ishba')
        if not exact_matches or not exact_matches[0].is_valid_pair:
            lic_sadr = self.converter.align_hemistich_variants(
                sadr_text,
                muqayyad=False,
                include_licenses=True,
            )
            lic_ajuz = (
                self.converter.align_hemistich_variants(
                    ajuz_str,
                    muqayyad=True,
                    include_licenses=True,
                )
                if ajuz_str.strip()
                else []
            )
            if len(lic_sadr) > len(sadr_alignments) or len(lic_ajuz) > len(ajuz_alignments):
                lic_s_cands = [(a.arudi_text, a.pattern) for a in lic_sadr if a.pattern]
                lic_a_cands = [(a.arudi_text, a.pattern) for a in lic_ajuz if a.pattern]
                lic_matches = self.engine.match_verse_detailed(
                    lic_s_cands,
                    lic_a_cands,
                    target_meter=forced_meter,
                )
                if lic_matches and (
                    not exact_matches
                    or (lic_matches[0].is_valid_pair and not exact_matches[0].is_valid_pair)
                    or (
                        lic_matches[0].is_valid_pair == exact_matches[0].is_valid_pair
                        and lic_matches[0].score > exact_matches[0].score
                    )
                ):
                    sadr_alignments = lic_sadr
                    ajuz_alignments = lic_ajuz
                    sadr_cands = lic_s_cands
                    ajuz_cands = lic_a_cands
                    exact_matches = lic_matches

        if exact_matches:
            best_exact = exact_matches[0]
            alts = [m.to_candidate() for m in exact_matches[1:5]]
            return self._build_exact_verse_analysis(
                best=best_exact,
                alternatives=alts,
                sadr_text=sadr_text,
                ajuz_text=ajuz_str,
                sadr_alignments=sadr_alignments,
                ajuz_alignments=ajuz_alignments,
                verse_index=verse_index,
            )

        # 2. Unified slot-level Viterbi DP diagnostic alignment for broken/irregular verses
        broken_matches = self.engine.match_broken_verse(
            sadr_cands,
            ajuz_cands,
            target_meter=forced_meter,
        )
        if not broken_matches:
            s_aln = sadr_alignments[0]
            a_aln = ajuz_alignments[0] if ajuz_alignments else None
            return VerseAnalysis(
                verse_index=verse_index,
                sadr_text=sadr_text,
                ajuz_text=ajuz_str,
                meter_key=MeterKey.UNKNOWN,
                meter_name_ar="بحر غير محدد",
                meter_name_en="Unknown Meter",
                bahr_type=MeterVariation.UNKNOWN,
                standard_pattern="",
                score=0.0,
                sadr=ShatrAnalysis(
                    text=sadr_text,
                    arudi_text=s_aln.arudi_text,
                    pattern=s_aln.pattern,
                    score=0.0,
                    is_valid=False,
                ),
                ajuz=(
                    ShatrAnalysis(
                        text=ajuz_str,
                        arudi_text=a_aln.arudi_text,
                        pattern=a_aln.pattern,
                        score=0.0,
                        is_valid=False,
                    )
                    if a_aln is not None
                    else None
                ),
                is_valid=False,
                errors=["Could not determine poetic meter."],
            )

        best_broken = broken_matches[0]
        broken_alts = [m.to_candidate() for m in broken_matches[1:5]]
        return self._build_broken_verse_analysis(
            best=best_broken,
            alternatives=broken_alts,
            sadr_text=sadr_text,
            ajuz_text=ajuz_str,
            sadr_alignments=sadr_alignments,
            ajuz_alignments=ajuz_alignments,
            verse_index=verse_index,
        )

    def _resolve_spec_metadata(
        self,
        meter_key: str,
        bahr_type: str,
    ) -> tuple[str, str]:
        if meter_key == MeterKey.UNKNOWN or not self._registry.has(meter_key):
            return "غير محدد", "Unknown"
        variants = self._registry.get_variants(meter_key)
        for spec in variants:
            if spec.variation == bahr_type:
                return spec.name_ar, spec.name_en
        primary = variants[0]
        return primary.name_ar, primary.name_en

    def analyze_poem(
        self,
        verses: Sequence[tuple[str, str] | Sequence[str] | str],
        forced_meter: str | None = None,
        *,
        meter_name: str | None = None,
    ) -> PoemAnalysis:
        """
        Analyze a multi-verse Arabic poem for consensus meter, homogeneity,
        opening-verse Tasri', dominant Rawi, and poem-level rhyme faults.

        Args:
            verses: Sequence of ``(sadr, ajuz)`` tuples/lists or separator-delimited verse strings.
            forced_meter: Optional meter key to enforce across all verses.
            meter_name: Backward-compatible alias for ``forced_meter``.

        Returns:
            PoemAnalysis: Complete poem-level prosodic and Qafiyah report.
        """
        if forced_meter is not None and meter_name is not None and forced_meter != meter_name:
            raise ValueError(
                f"Conflicting meter arguments: forced_meter={forced_meter!r}, meter_name={meter_name!r}."
            )
        target_meter = forced_meter if forced_meter is not None else meter_name
        self._validate_target_meter(target_meter)

        normalized_verses: list[tuple[str, str]] = []
        for v in verses:
            if isinstance(v, str):
                normalized_verses.append(split_verse_string(v))
            elif isinstance(v, tuple) and len(v) >= 2:
                normalized_verses.append((str(v[0]), str(v[1])))
            elif isinstance(v, Sequence) and len(v) >= 2:
                normalized_verses.append((str(v[0]), str(v[1])))
            elif isinstance(v, Sequence) and len(v) == 1:
                normalized_verses.append((str(v[0]), ""))

        if not normalized_verses:
            if target_meter is not None:
                spec = self._registry.get(target_meter)
                return PoemAnalysis(
                    meter_key=_coerce_meter_key(spec.key),
                    meter_name_ar=spec.name_ar,
                    meter_name_en=spec.name_en,
                    bahr_type=_coerce_variation(spec.variation),
                    verses=[],
                    average_score=0.0,
                    is_homogeneous=True,
                    dominant_rawi=None,
                    total_verses=0,
                    valid_verses_count=0,
                    rhyme_faults=[],
                    has_tasri=False,
                )
            return PoemAnalysis()

        # Pass 1: independent per-verse detection (or forced meter)
        detected_counts: Counter[str] = Counter()
        detected_valid_counts: Counter[str] = Counter()
        detected_score_sums: dict[str, float] = {}
        first_pass_analyses: list[VerseAnalysis] = []

        for i, (sadr, ajuz) in enumerate(normalized_verses):
            v_analysis = self.analyze_verse(sadr, ajuz, forced_meter=target_meter, verse_index=i)
            first_pass_analyses.append(v_analysis)
            mk = str(v_analysis.meter_key)
            if mk != MeterKey.UNKNOWN:
                detected_counts[mk] += 1
                if v_analysis.is_valid:
                    detected_valid_counts[mk] += 1
                detected_score_sums[mk] = detected_score_sums.get(mk, 0.0) + v_analysis.score

        # Compute homogeneity BEFORE consensus re-evaluation (fixes false-positive homogeneity bug)
        first_pass_meters = {
            str(v.meter_key)
            for v in first_pass_analyses
            if str(v.meter_key) != MeterKey.UNKNOWN
        }
        is_homogeneous = len(first_pass_meters) <= 1

        if target_meter is not None:
            global_meter = target_meter
        elif detected_counts:
            global_meter = max(
                detected_counts.keys(),
                key=lambda k: (
                    detected_counts[k],
                    detected_valid_counts[k],
                    round(detected_score_sums.get(k, 0.0), 6),
                    METER_PRIORITY.get(k, 0),
                ),
            )
        else:
            global_meter = str(MeterKey.UNKNOWN)

        # Pass 2: re-evaluate only verses that differed from the consensus meter
        final_verses: list[VerseAnalysis] = []
        rawi_counter: Counter[str] = Counter()
        bahr_type_counter: Counter[str] = Counter()

        for i, (sadr, ajuz) in enumerate(normalized_verses):
            if (
                target_meter is not None
                or global_meter == MeterKey.UNKNOWN
                or str(first_pass_analyses[i].meter_key) == global_meter
            ):
                v_res = first_pass_analyses[i]
            else:
                v_res = self.analyze_verse(sadr, ajuz, forced_meter=global_meter, verse_index=i)

            final_verses.append(v_res)
            if str(v_res.meter_key) == global_meter:
                bahr_type_counter[str(v_res.bahr_type)] += 1
            if v_res.qafiyah and v_res.qafiyah.rawi:
                rawi_counter[v_res.qafiyah.rawi] += 1

        consensus_bahr_type = (
            bahr_type_counter.most_common(1)[0][0]
            if bahr_type_counter
            else str(MeterVariation.UNKNOWN)
        )
        meter_name_ar, meter_name_en = self._resolve_spec_metadata(global_meter, consensus_bahr_type)

        scores = [v.score for v in final_verses]
        avg_score = _clamp_score(sum(scores) / len(scores)) if scores else 0.0
        valid_count = sum(1 for v in final_verses if v.is_valid)
        dominant_rawi = rawi_counter.most_common(1)[0][0] if rawi_counter else None
        rhyme_faults = self.qafiyah_analyzer.detect_rhyme_faults([v.qafiyah for v in final_verses])
        has_tasri = bool(final_verses and final_verses[0].is_tasri)

        return PoemAnalysis(
            meter_key=_coerce_meter_key(global_meter),
            meter_name_ar=meter_name_ar,
            meter_name_en=meter_name_en,
            bahr_type=_coerce_variation(consensus_bahr_type),
            verses=final_verses,
            average_score=avg_score,
            is_homogeneous=is_homogeneous,
            dominant_rawi=dominant_rawi,
            total_verses=len(final_verses),
            valid_verses_count=valid_count,
            rhyme_faults=rhyme_faults,
            has_tasri=has_tasri,
        )

    def process_poem(
        self,
        verses: Sequence[tuple[str, str] | Sequence[str] | str],
        meter_name: str | None = None,
        *,
        forced_meter: str | None = None,
    ) -> dict[str, Any]:
        """
        Backward-compatible wrapper returning a legacy dictionary payload.
        """
        poem_analysis = self.analyze_poem(verses, forced_meter=forced_meter, meter_name=meter_name)
        if poem_analysis.meter_key == MeterKey.UNKNOWN:
            return {"error": "Could not detect any valid meter."}

        legacy_verses: list[dict[str, Any]] = []
        for v in poem_analysis.verses:
            v_dict = v.to_dict()
            v_dict["sadr_analysis"] = [f.to_dict() for f in v.sadr.feet] if v.sadr is not None else None
            v_dict["ajuz_analysis"] = [f.to_dict() for f in v.ajuz.feet] if v.ajuz is not None else None
            legacy_verses.append(v_dict)

        return {
            "meter": str(poem_analysis.meter_key),
            "meter_name_ar": poem_analysis.meter_name_ar,
            "meter_name_en": poem_analysis.meter_name_en,
            "bahr_type": str(poem_analysis.bahr_type),
            "verses": legacy_verses,
        }


ArudProcessor = ArudhProcessor

__all__ = [
    "ArudProcessor",
    "ArudhProcessor",
    "HEMISTICH_SEPARATORS",
    "METER_PRIORITY",
    "split_verse_string",
]

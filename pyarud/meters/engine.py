"""
Unified Deterministic Metric Grammar Engine for Classical, Muhmal, Free-Verse, and Custom Meters.

Implements:
- Exact formal grammar compilation from ``MeterSpec`` or legacy ``Bahr`` classes with
  dynamic per-slot suffix length pruning (supporting feet of any length, including
  length-2 ``Batr`` and length-9 ``Tarfeel``).
- Free-verse ``repeat_range=(min_feet, max_feet)`` bounded DP/DFS matching.
- Contextual constraint enforcement (المعاقبة Mu'aqabah, الاعتماد I'timad, اتساق الخبب).
- Deterministic Arud-Darb & Tasri' (التصريع) pair validation with zero hash-seed sensitivity.
- Strictly normalized ``[0.0, 1.0]`` scoring using Salim ratios and Hashw Zihaf costs.
- Fast slot-level Levenshtein Viterbi DP broken-verse alignment working uniformly across
  all classical, Muhmal, free-verse, and custom meters.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from typing import TYPE_CHECKING

from ..models.analysis import FootAnalysis, MeterMatchCandidate
from ..models.enums import FootStatus, MeterTier, MeterVariation
from .bahr import (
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
)
from .specs import (
    SALIM,
    FootSlotSpec,
    MeterSpec,
    ProsodicRule,
)
from .zihaf import (
    BaseEllahZehaf,
    NoZehafNorEllah,
)

if TYPE_CHECKING:
    from .registry import MeterRegistry


# Authoritative cost map for Zihaf/'Ilal variations (0 = Salim/pure Illah, 1 = Common, 2 = Rare, 3 = Double)
ZIHAF_COST_MAP: dict[str, int] = {
    "NoZehafNorEllah": 0,
    # Common Single Zihafs
    "Khaban": 1,
    "Edmaar": 1,
    "Tay": 1,
    "Qabadh": 1,
    "Asab": 1,
    # Rare Single Zihafs & Kharm
    "Kaff": 2,
    "Akal": 2,
    "Waqas": 2,
    "Thalm": 2,
    # Double Zihafs & Compound Kharm
    "Khabal": 3,
    "Khazal": 3,
    "Shakal": 3,
    "Nakas": 3,
    "Tharm": 3,
    # Pure 'Ilal (structural cadences — zero Hashw blemish cost)
    "Hadhf": 0,
    "Qataa": 0,
    "Qasar": 0,
    "Tatheel": 0,
    "Tarfeel": 0,
    "Tasbeegh": 0,
    "Qataf": 0,
    "Kasf": 0,
    "Waqf": 0,
    "Salam": 0,
    "Batr": 0,
    "Hathath": 0,
    "WaqfAndTay": 0,
    "TayAndKasf": 0,
    # Ma Yajri Majra al-Illah & Compound 'Ilal (Illah + optional Zihaf)
    "Tasheeth": 1,
    "HadhfAndKhaban": 1,
    "KhabanAndQataa": 1,
    "KhabanAndQasar": 1,
    "QataaAndEdmaar": 1,
    "TarfeelAndEdmaar": 1,
    "TarfeelAndKhaban": 1,
    "TatheelAndEdmaar": 1,
    "TatheelAndKhaban": 1,
    "TatheelAndTay": 1,
    "TasbeeghAndKhaban": 1,
    "KhabalAndKasf": 1,
    "HathathAndEdmaar": 1,
}

_CLASSICAL_BAHR_CLASSES: tuple[type[Bahr], ...] = (
    # 1. Taweel
    Taweel,
    # 2. Madeed
    Madeed,
    # 3. Baseet (Tam, Mukhalla, Majzoo)
    Baseet,
    BaseetMukhalla,
    BaseetMajzoo,
    # 4. Wafer (Tam, Majzoo)
    Wafer,
    WaferMajzoo,
    # 5. Kamel (Tam, Majzoo)
    Kamel,
    KamelMajzoo,
    # 6. Hazaj
    Hazaj,
    # 7. Rajaz (Tam, Majzoo, Mashtoor, Manhook)
    Rajaz,
    RajazMajzoo,
    RajazMashtoor,
    RajazManhook,
    # 8. Ramal (Tam, Majzoo)
    Ramal,
    RamalMajzoo,
    # 9. Saree (Tam, Mashtoor)
    Saree,
    SareeMashtoor,
    # 10. Munsareh (Tam, Manhook)
    Munsareh,
    MunsarehManhook,
    # 11. Khafeef (Tam, Majzoo)
    Khafeef,
    KhafeefMajzoo,
    # 12. Mudhare
    Mudhare,
    # 13. Muqtadheb
    Muqtadheb,
    # 14. Mujtath
    Mujtath,
    # 15. Mutakareb (Tam, Majzoo)
    Mutakareb,
    MutakarebMajzoo,
    # 16. Mutadarak (Tam, Majzoo — no spurious MutadarakMashtoor!)
    Mutadarak,
    MutadarakMajzoo,
)


@dataclass(slots=True)
class FootVariation:
    """Represents a permissible variation of a metric foot at a specific position."""

    pattern: str
    base_tafeela: str
    actual_tafeela: str
    zihaf_class: type[BaseEllahZehaf]
    zihaf_name_ar: str
    zihaf_name_en: str
    zihaf_cost: int
    is_salim: bool
    rule_key: str = "NoZehafNorEllah"
    is_illah: bool = False


@dataclass(slots=True)
class ShatrDerivation:
    """Represents an exact decomposition of a hemistich into feet under a specific meter."""

    meter_key: str
    bahr_type: str
    feet: list[FootVariation]
    pattern: str
    total_zihaf_cost: int
    salim_count: int
    arudh_or_dharb_class: type[BaseEllahZehaf]
    is_exact: bool = True
    arudh_or_dharb_key: str = "NoZehafNorEllah"
    constraint_penalty: int = 0

    def to_foot_analyses(self, arudi_no_space: str = "") -> list[FootAnalysis]:
        """Convert exact derivation feet into ``FootAnalysis`` models with exact spans."""
        out: list[FootAnalysis] = []
        cursor = 0
        for i, fv in enumerate(self.feet):
            plen = len(fv.pattern)
            end = cursor + plen
            seg_arudi = arudi_no_space[cursor:end] if arudi_no_space and end <= len(arudi_no_space) else ""
            out.append(
                FootAnalysis(
                    foot_index=i,
                    expected_pattern=fv.pattern,
                    actual_segment=fv.pattern,
                    base_tafeela=fv.base_tafeela,
                    actual_tafeela=fv.actual_tafeela,
                    zihaf_name_ar=fv.zihaf_name_ar,
                    zihaf_name_en=fv.zihaf_name_en,
                    score=1.0,
                    status=FootStatus.OK,
                    arudi_text=seg_arudi,
                    span=(cursor, end),
                )
            )
            cursor = end
        return out


@dataclass(slots=True)
class BrokenFootAlignment:
    """Diagnostic alignment of one foot slot in a broken or irregular hemistich."""

    foot_index: int
    variation: FootVariation | None
    expected_pattern: str
    actual_segment: str
    span: tuple[int, int]
    edit_distance: int
    score: float
    status: FootStatus

    def to_foot_analysis(self, arudi_no_space: str = "") -> FootAnalysis:
        """Convert to a public ``FootAnalysis`` model."""
        start, end = self.span
        seg_arudi = (
            arudi_no_space[start:end]
            if arudi_no_space and 0 <= start <= end <= len(arudi_no_space)
            else ""
        )
        if self.status == FootStatus.MISSING:
            return FootAnalysis(
                foot_index=self.foot_index,
                expected_pattern=self.expected_pattern,
                actual_segment="MISSING",
                base_tafeela=self.variation.base_tafeela if self.variation else "",
                actual_tafeela=self.variation.actual_tafeela if self.variation else "",
                zihaf_name_ar="مفقودة",
                zihaf_name_en="Missing",
                score=0.0,
                status=FootStatus.MISSING,
                arudi_text="",
                span=self.span,
            )
        if self.status == FootStatus.EXTRA_BITS:
            return FootAnalysis(
                foot_index=self.foot_index,
                expected_pattern="",
                actual_segment=self.actual_segment,
                base_tafeela="",
                actual_tafeela="",
                zihaf_name_ar="زيادة غير مطابقة",
                zihaf_name_en="Extra Bits",
                score=0.0,
                status=FootStatus.EXTRA_BITS,
                arudi_text=seg_arudi,
                span=self.span,
            )
        fv = self.variation
        return FootAnalysis(
            foot_index=self.foot_index,
            expected_pattern=self.expected_pattern,
            actual_segment=self.actual_segment,
            base_tafeela=fv.base_tafeela if fv else "",
            actual_tafeela=fv.actual_tafeela if fv else "",
            zihaf_name_ar=fv.zihaf_name_ar if fv else "سالمة",
            zihaf_name_en=fv.zihaf_name_en if fv else "Salim",
            score=self.score,
            status=self.status,
            arudi_text=seg_arudi,
            span=self.span,
        )


@dataclass(slots=True)
class BrokenShatrAlignment:
    """Slot-level Viterbi edit-distance alignment of a hemistich against a ``MeterGrammar``."""

    grammar: MeterGrammar
    pattern: str
    feet: list[BrokenFootAlignment]
    total_edit_distance: int
    total_zihaf_cost: int
    score: float
    is_valid: bool
    arudh_or_dharb_key: str = "NoZehafNorEllah"

    @property
    def expected_pattern(self) -> str:
        return " ".join(f.expected_pattern for f in self.feet if f.expected_pattern)


@dataclass(slots=True)
class ExactVerseMatch:
    """Rich result for an exact formal grammar match of a verse."""

    grammar: MeterGrammar
    sadr_deriv: ShatrDerivation
    ajuz_deriv: ShatrDerivation | None
    sadr_candidate: tuple[str, str]
    ajuz_candidate: tuple[str, str] | None
    score: float
    is_valid_pair: bool
    is_tasri: bool
    is_extended_pair: bool
    total_zihaf_cost: int
    salim_ratio: float
    sadr_cand_idx: int = 0
    ajuz_cand_idx: int = 0

    @property
    def is_primary_reading(self) -> bool:
        """True if both hemistichs matched their primary (index 0) faithful phonetic reading."""
        return self.sadr_cand_idx == 0 and self.ajuz_cand_idx == 0

    def to_candidate(self) -> MeterMatchCandidate:
        return MeterMatchCandidate(
            meter_key=self.grammar.meter_key,
            meter_name_ar=self.grammar.name_ar,
            meter_name_en=self.grammar.name_en,
            bahr_type=_to_meter_variation(self.grammar.bahr_type),
            score=round(self.score, 4),
            is_valid_pair=self.is_valid_pair,
            tier=_to_meter_tier(self.grammar.tier),
            is_tasri=self.is_tasri,
            zihaf_cost=self.total_zihaf_cost,
            sadr_input_pattern=self.sadr_candidate[1],
            ajuz_input_pattern=self.ajuz_candidate[1] if self.ajuz_candidate else "",
        )


@dataclass(slots=True)
class BrokenVerseMatch:
    """Diagnostic Viterbi DP match for a broken or irregular verse."""

    grammar: MeterGrammar
    sadr_alignment: BrokenShatrAlignment
    ajuz_alignment: BrokenShatrAlignment | None
    sadr_candidate: tuple[str, str]
    ajuz_candidate: tuple[str, str] | None
    score: float
    is_valid_pair: bool
    is_tasri: bool
    sadr_cand_idx: int = 0
    ajuz_cand_idx: int = 0

    @property
    def is_primary_reading(self) -> bool:
        """True if both hemistichs matched their primary (index 0) faithful phonetic reading."""
        return self.sadr_cand_idx == 0 and self.ajuz_cand_idx == 0

    def to_candidate(self) -> MeterMatchCandidate:
        total_zc = self.sadr_alignment.total_zihaf_cost + (
            self.ajuz_alignment.total_zihaf_cost if self.ajuz_alignment else 0
        )
        return MeterMatchCandidate(
            meter_key=self.grammar.meter_key,
            meter_name_ar=self.grammar.name_ar,
            meter_name_en=self.grammar.name_en,
            bahr_type=_to_meter_variation(self.grammar.bahr_type),
            score=round(self.score, 4),
            is_valid_pair=self.is_valid_pair,
            tier=_to_meter_tier(self.grammar.tier),
            is_tasri=self.is_tasri,
            zihaf_cost=total_zc,
            sadr_input_pattern=self.sadr_candidate[1],
            ajuz_input_pattern=self.ajuz_candidate[1] if self.ajuz_candidate else "",
        )


@dataclass(slots=True)
class MeterGrammar:
    """Compiled deterministic formal metric grammar for a classical, Muhmal, free-verse, or custom meter."""

    bahr_cls: type[Bahr] | None
    name_ar: str
    name_en: str
    meter_key: str
    bahr_type: str
    only_one_shatr: bool
    tier: str = "classical"
    priority: int = 5
    spec: MeterSpec | None = None
    repeat_range: tuple[int, int] | None = None
    sadr_foot_slots: list[list[FootVariation]] = field(default_factory=list)
    ajuz_foot_slots: list[list[FootVariation]] = field(default_factory=list)
    sadr_min_rem: tuple[int, ...] = ()
    sadr_max_rem: tuple[int, ...] = ()
    ajuz_min_rem: tuple[int, ...] = ()
    ajuz_max_rem: tuple[int, ...] = ()
    valid_arudh_dharb_pairs: set[tuple[str, str]] = field(default_factory=set)
    tasri_arudh_dharb_pairs: set[tuple[str, str]] = field(default_factory=set)
    extended_arudh_dharb_pairs: set[tuple[str, str]] = field(default_factory=set)
    valid_arudh_keys: tuple[str, ...] = ()
    valid_dharb_keys: tuple[str, ...] = ()
    valid_arudh_classes: set[type[BaseEllahZehaf]] = field(default_factory=set)
    valid_dharb_classes: set[type[BaseEllahZehaf]] = field(default_factory=set)
    adjacent_constraints: tuple[AdjacentFootConstraint, ...] = ()
    _cached_sadr_patterns: set[str] | None = field(default=None, repr=False)
    _cached_ajuz_patterns: set[str] | None = field(default=None, repr=False)

    @property
    def canonical_patterns_sadr(self) -> set[str]:
        """Lazily computed set of exact Sadr patterns (for fixed-length meters)."""
        if self._cached_sadr_patterns is None:
            if self.repeat_range is not None:
                self._cached_sadr_patterns = set()
            else:
                self._cached_sadr_patterns = _expand_slot_patterns(self.sadr_foot_slots)
        return self._cached_sadr_patterns

    @property
    def canonical_patterns_ajuz(self) -> set[str]:
        """Lazily computed set of exact Ajuz patterns (for fixed-length meters)."""
        if self._cached_ajuz_patterns is None:
            if self.only_one_shatr or self.repeat_range is not None:
                self._cached_ajuz_patterns = set()
            else:
                self._cached_ajuz_patterns = _expand_slot_patterns(self.ajuz_foot_slots)
        return self._cached_ajuz_patterns


def _to_meter_variation(value: str) -> MeterVariation | str:
    try:
        return MeterVariation(value)
    except ValueError:
        return value


def _to_meter_tier(value: str) -> MeterTier | str:
    try:
        return MeterTier(value)
    except ValueError:
        return value


def _expand_slot_patterns(slots: list[list[FootVariation]]) -> set[str]:
    if not slots:
        return set()
    results: set[str] = {""}
    for slot in slots:
        pats = {fv.pattern for fv in slot}
        results = {prefix + p for prefix in results for p in pats}
    return results


def _compute_suffix_bounds(slots: list[list[FootVariation]]) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Precompute exact ``(min_rem, max_rem)`` suffix length sums for every slot index."""
    n = len(slots)
    if n == 0:
        return (), ()
    mins = [0] * n
    maxs = [0] * n
    run_min = 0
    run_max = 0
    for i in range(n - 1, -1, -1):
        slot = slots[i]
        s_min = min(len(fv.pattern) for fv in slot) if slot else 0
        s_max = max(len(fv.pattern) for fv in slot) if slot else 0
        run_min += s_min
        run_max += s_max
        mins[i] = run_min
        maxs[i] = run_max
    return tuple(mins), tuple(maxs)


def _rule_to_foot_variation(
    slot: FootSlotSpec,
    rule: ProsodicRule,
    *,
    is_cadence_slot: bool = False,
    is_sole_cadence: bool = False,
) -> FootVariation | None:
    """Apply ``rule`` to ``slot.tafeela`` and construct a ``FootVariation`` with real Arabic name."""
    pat = slot.tafeela.apply_rule(rule)
    if pat is None:
        return None
    is_salim = rule.kind == "salim" or rule is SALIM
    actual_ar = slot.tafeela.resolve_form_name(rule)
    z_cls: type[BaseEllahZehaf] = rule.legacy_cls if rule.legacy_cls is not None else NoZehafNorEllah

    if is_salim:
        cost = 0
    elif is_cadence_slot:
        # Obligatory cadence rule or pure structural Illah carries zero Hashw penalty
        if is_sole_cadence:
            cost = 0
        else:
            cost = ZIHAF_COST_MAP.get(rule.key, 0 if rule.is_illah else rule.cost)
    else:
        # Hashw slot: even Qataa (in Mutadarak/Khabab) is a non-salim variation (cost >= 1)
        base_cost = ZIHAF_COST_MAP.get(rule.key, rule.cost)
        cost = max(1, base_cost)

    return FootVariation(
        pattern=pat,
        base_tafeela=slot.tafeela.name_ar,
        actual_tafeela=actual_ar,
        zihaf_class=z_cls,
        zihaf_name_ar=rule.name_ar,
        zihaf_name_en=rule.name_en,
        zihaf_cost=cost,
        is_salim=is_salim,
        rule_key=rule.key,
        is_illah=rule.is_illah,
    )


def _build_hashw_slot(slot: FootSlotSpec) -> list[FootVariation]:
    """Compile a Hashw ``FootSlotSpec`` into ordered unique ``FootVariation`` objects."""
    variations: list[FootVariation] = []
    seen_pat_key: set[tuple[str, str]] = set()

    for rule in slot.effective_rules():
        fv = _rule_to_foot_variation(slot, rule, is_cadence_slot=False)
        if fv is not None and (fv.pattern, fv.rule_key) not in seen_pat_key:
            seen_pat_key.add((fv.pattern, fv.rule_key))
            variations.append(fv)

    for idx, extra_pat in enumerate(slot.extra_patterns):
        key = f"extra_{idx}"
        if (extra_pat, key) not in seen_pat_key:
            seen_pat_key.add((extra_pat, key))
            variations.append(
                FootVariation(
                    pattern=extra_pat,
                    base_tafeela=slot.tafeela.name_ar,
                    actual_tafeela=slot.tafeela.name_ar,
                    zihaf_class=NoZehafNorEllah,
                    zihaf_name_ar="صورة مخصصة",
                    zihaf_name_en="Custom",
                    zihaf_cost=1,
                    is_salim=(extra_pat == slot.tafeela.pattern),
                    rule_key=key,
                    is_illah=False,
                )
            )
    return variations


def build_grammar_from_spec(spec: MeterSpec) -> MeterGrammar:
    """Compile an immutable ``MeterSpec`` into a deterministic ``MeterGrammar``."""
    grammar = MeterGrammar(
        bahr_cls=spec.legacy_bahr_cls,
        name_ar=spec.name_ar,
        name_en=spec.name_en,
        meter_key=spec.key,
        bahr_type=spec.variation,
        only_one_shatr=spec.single_shatr,
        tier=spec.tier,
        priority=spec.priority,
        spec=spec,
        repeat_range=spec.repeat_range,
        adjacent_constraints=spec.adjacent_constraints,
    )

    # Collect ordered Arud & Darb rules deterministically (insertion-ordered, zero set randomness)
    arud_rules_ordered: list[ProsodicRule] = []
    darb_rules_ordered: list[ProsodicRule] = []
    seen_arud_keys: set[str] = set()
    seen_darb_keys: set[str] = set()

    def _reg_arud(r: ProsodicRule) -> None:
        if r.key not in seen_arud_keys:
            seen_arud_keys.add(r.key)
            arud_rules_ordered.append(r)

    def _reg_darb(r: ProsodicRule) -> None:
        if r.key not in seen_darb_keys:
            seen_darb_keys.add(r.key)
            darb_rules_ordered.append(r)

    if isinstance(spec.arud_darb_rules, tuple):
        for r in spec.arud_darb_rules:
            _reg_arud(r)
            if not spec.single_shatr:
                _reg_darb(r)
                grammar.valid_arudh_dharb_pairs.add((r.key, r.key))
    else:
        for a_rule, d_tuple in spec.arud_darb_rules.items():
            _reg_arud(a_rule)
            for d_rule in d_tuple:
                _reg_darb(d_rule)
                grammar.valid_arudh_dharb_pairs.add((a_rule.key, d_rule.key))

    if not spec.single_shatr:
        if spec.allow_tasri:
            for a_rule, d_rule in spec.tasri_pairs:
                _reg_arud(a_rule)
                _reg_darb(d_rule)
                grammar.tasri_arudh_dharb_pairs.add((a_rule.key, d_rule.key))
        for a_rule, d_rule in spec.extended_pairs:
            _reg_arud(a_rule)
            _reg_darb(d_rule)
            grammar.extended_arudh_dharb_pairs.add((a_rule.key, d_rule.key))

    # Determine if primary strict Arud / Darb has a single obligatory form
    strict_arud_count = (
        len(spec.arud_darb_rules)
        if not isinstance(spec.arud_darb_rules, tuple)
        else len(spec.arud_darb_rules)
    )
    strict_darb_keys = {d for _, d in grammar.valid_arudh_dharb_pairs}
    sole_arud = strict_arud_count == 1
    sole_darb = len(strict_darb_keys) == 1

    # Build Sadr slots
    sadr_slots: list[list[FootVariation]] = []
    if spec.repeat_range is not None:
        # Free-verse grammar: slot[0] = repeated Hashw foot, slot[1] = ending foot
        hashw_slot_spec = spec.sadr_feet[0]
        ending_slot_spec = spec.sadr_feet[-1]
        sadr_slots.append(_build_hashw_slot(hashw_slot_spec))
        end_vars: list[FootVariation] = []
        seen_end: set[tuple[str, str]] = set()
        for r in arud_rules_ordered:
            fv = _rule_to_foot_variation(ending_slot_spec, r, is_cadence_slot=True, is_sole_cadence=sole_arud)
            if fv is not None and (fv.pattern, fv.rule_key) not in seen_end:
                seen_end.add((fv.pattern, fv.rule_key))
                end_vars.append(fv)
        sadr_slots.append(end_vars)
    else:
        for slot_spec in spec.sadr_feet[:-1]:
            sadr_slots.append(_build_hashw_slot(slot_spec))

        last_sadr_slot = spec.sadr_feet[-1]
        arud_vars: list[FootVariation] = []
        seen_arud_pv: set[tuple[str, str]] = set()
        for r in arud_rules_ordered:
            is_strict_sole = sole_arud and (
                (not isinstance(spec.arud_darb_rules, tuple) and r in spec.arud_darb_rules)
                or (isinstance(spec.arud_darb_rules, tuple) and r in spec.arud_darb_rules)
            )
            fv = _rule_to_foot_variation(
                last_sadr_slot, r, is_cadence_slot=True, is_sole_cadence=is_strict_sole
            )
            if fv is not None and (fv.pattern, fv.rule_key) not in seen_arud_pv:
                seen_arud_pv.add((fv.pattern, fv.rule_key))
                arud_vars.append(fv)
                if r.legacy_cls is not None:
                    grammar.valid_arudh_classes.add(r.legacy_cls)
        sadr_slots.append(arud_vars)

    grammar.sadr_foot_slots = sadr_slots
    grammar.sadr_min_rem, grammar.sadr_max_rem = _compute_suffix_bounds(sadr_slots)
    grammar.valid_arudh_keys = tuple(r.key for r in arud_rules_ordered)

    # Build Ajuz slots (for 2-shatr meters)
    if not spec.single_shatr:
        eff_ajuz = spec.effective_ajuz_feet
        ajuz_slots: list[list[FootVariation]] = [
            _build_hashw_slot(slot_spec) for slot_spec in eff_ajuz[:-1]
        ]
        last_ajuz_slot = eff_ajuz[-1]
        darb_vars: list[FootVariation] = []
        seen_darb_pv: set[tuple[str, str]] = set()
        for r in darb_rules_ordered:
            is_strict_sole_d = sole_darb and r.key in strict_darb_keys
            fv = _rule_to_foot_variation(
                last_ajuz_slot, r, is_cadence_slot=True, is_sole_cadence=is_strict_sole_d
            )
            if fv is not None and (fv.pattern, fv.rule_key) not in seen_darb_pv:
                seen_darb_pv.add((fv.pattern, fv.rule_key))
                darb_vars.append(fv)
                if r.legacy_cls is not None:
                    grammar.valid_dharb_classes.add(r.legacy_cls)
        ajuz_slots.append(darb_vars)
        grammar.ajuz_foot_slots = ajuz_slots
        grammar.ajuz_min_rem, grammar.ajuz_max_rem = _compute_suffix_bounds(ajuz_slots)
        grammar.valid_dharb_keys = tuple(r.key for r in darb_rules_ordered)

    return grammar


def build_meter_grammar(bahr_cls: type[Bahr]) -> MeterGrammar:
    """Build a ``MeterGrammar`` from a classical or legacy ``Bahr`` class."""
    spec = MeterSpec.from_bahr_class(bahr_cls, tier="classical")
    return build_grammar_from_spec(spec)


# Lazily populated classical grammar cache (preserves ALL_GRAMMARS compatibility without import-time cost)
_CLASSICAL_GRAMMARS_CACHE: tuple[MeterGrammar, ...] | None = None


def get_classical_grammars() -> tuple[MeterGrammar, ...]:
    """Return the lazily compiled tuple of all 29 classical Farahidian meter grammars."""
    global _CLASSICAL_GRAMMARS_CACHE
    if _CLASSICAL_GRAMMARS_CACHE is None:
        _CLASSICAL_GRAMMARS_CACHE = tuple(build_meter_grammar(cls) for cls in _CLASSICAL_BAHR_CLASSES)
    return _CLASSICAL_GRAMMARS_CACHE


# Backward-compatible module attribute (list of classical grammars)
ALL_GRAMMARS: list[MeterGrammar] = list(get_classical_grammars())


@lru_cache(maxsize=65536)
def _levenshtein(a: str, b: str) -> int:
    """Fast iterative two-row Levenshtein edit distance on binary pattern slices."""
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if la == 0:
        return lb
    if lb == 0:
        return la
    if la > lb:
        a, b = b, a
        la, lb = lb, la

    prev = list(range(la + 1))
    curr = [0] * (la + 1)
    for j in range(1, lb + 1):
        bj = b[j - 1]
        curr[0] = j
        for i in range(1, la + 1):
            cost = 0 if a[i - 1] == bj else 1
            curr[i] = min(prev[i] + 1, curr[i - 1] + 1, prev[i - 1] + cost)
        prev, curr = curr, prev
    return prev[la]


def _evaluate_adjacent_constraints(
    feet: Sequence[FootVariation],
    constraints: Sequence[AdjacentFootConstraint],
) -> tuple[bool, int]:
    """Check adjacent-foot constraints on a derivation.

    Returns ``(is_allowed, total_soft_penalty)``.
    """
    if not constraints or len(feet) < 2:
        return True, 0

    penalty = 0
    for i in range(len(feet) - 1):
        left_k = feet[i].rule_key
        right_k = feet[i + 1].rule_key
        for c in constraints:
            if c.slot_index is not None and c.slot_index != i:
                continue
            if c.left_rule == left_k and c.right_rule == right_k:
                if c.forbidden:
                    return False, 0
                penalty += c.penalty
    return True, penalty


def _compute_exact_score(
    total_cost: int,
    salim_ratio: float,
    *,
    is_valid_pair: bool,
    is_tasri: bool,
    is_extended_pair: bool,
) -> float:
    """Compute a strictly normalized score in ``(0.0, 1.0]`` for an exact derivation."""
    penalty = total_cost * 0.004 + (1.0 - salim_ratio) * 0.003
    if is_tasri:
        penalty += 0.0015
    if is_extended_pair:
        penalty += 0.003
    if not is_valid_pair:
        penalty += 0.05
    return max(0.0, min(1.0, 1.0 - penalty))


class DeterministicProsodyEngine:
    """
    Unified Deterministic Prosody Parser and Broken-Verse Aligner.

    Supports classical Farahidian meters, Muhmal meters, modern free-verse Taf'ilah
    meters, and arbitrary user-defined ``MeterSpec`` grammars via ``MeterRegistry``.
    """

    def __init__(
        self,
        grammars: Sequence[MeterGrammar] | None = None,
        *,
        registry: MeterRegistry | None = None,
        prefer_custom: bool = False,
    ) -> None:
        if registry is not None:
            self.grammars: list[MeterGrammar] = list(registry.grammars)
        elif grammars is not None:
            self.grammars = list(grammars)
        else:
            self.grammars = list(get_classical_grammars())
        self.prefer_custom = prefer_custom

    @classmethod
    def from_registry(
        cls,
        registry: MeterRegistry,
        *,
        prefer_custom: bool = False,
    ) -> DeterministicProsodyEngine:
        """Create an engine scoped strictly to ``registry``."""
        return cls(registry=registry, prefer_custom=prefer_custom)

    def parse_shatr_exact(
        self,
        pattern: str,
        slots: list[list[FootVariation]],
        meter_key: str,
        bahr_type: str,
        *,
        min_rem: tuple[int, ...] | None = None,
        max_rem: tuple[int, ...] | None = None,
        constraints: Sequence[AdjacentFootConstraint] = (),
        repeat_range: tuple[int, int] | None = None,
    ) -> list[ShatrDerivation]:
        """Deterministically parse a binary pattern against foot slots.

        Supports both fixed-length meters (with exact suffix-length pruning) and
        variable-length free-verse meters (``repeat_range=(lo, hi)``).
        """
        if not pattern or not slots:
            return []

        if repeat_range is not None:
            return self._parse_free_verse_exact(
                pattern, slots, meter_key, bahr_type, repeat_range, constraints
            )

        num_slots = len(slots)
        if min_rem is None or max_rem is None or len(min_rem) != num_slots:
            min_rem, max_rem = _compute_suffix_bounds(slots)

        pat_len = len(pattern)
        if pat_len < min_rem[0] or pat_len > max_rem[0]:
            return []

        derivations: list[ShatrDerivation] = []

        def _dfs(slot_idx: int, char_idx: int, current_feet: list[FootVariation]) -> None:
            if slot_idx == num_slots:
                if char_idx == pat_len:
                    allowed, c_pen = _evaluate_adjacent_constraints(current_feet, constraints)
                    if not allowed:
                        return
                    total_cost = sum(f.zihaf_cost for f in current_feet) + c_pen
                    salim_count = sum(1 for f in current_feet if f.is_salim)
                    last_fv = current_feet[-1]
                    derivations.append(
                        ShatrDerivation(
                            meter_key=meter_key,
                            bahr_type=bahr_type,
                            feet=list(current_feet),
                            pattern=pattern,
                            total_zihaf_cost=total_cost,
                            salim_count=salim_count,
                            arudh_or_dharb_class=last_fv.zihaf_class,
                            is_exact=True,
                            arudh_or_dharb_key=last_fv.rule_key,
                            constraint_penalty=c_pen,
                        )
                    )
                return

            remaining = pat_len - char_idx
            if remaining < min_rem[slot_idx] or remaining > max_rem[slot_idx]:
                return

            for fv in slots[slot_idx]:
                fpat = fv.pattern
                plen = len(fpat)
                if char_idx + plen <= pat_len and pattern[char_idx : char_idx + plen] == fpat:
                    current_feet.append(fv)
                    _dfs(slot_idx + 1, char_idx + plen, current_feet)
                    current_feet.pop()

        _dfs(0, 0, [])
        derivations.sort(key=lambda d: (d.total_zihaf_cost, -d.salim_count))
        return derivations

    def _parse_free_verse_exact(
        self,
        pattern: str,
        slots: list[list[FootVariation]],
        meter_key: str,
        bahr_type: str,
        repeat_range: tuple[int, int],
        constraints: Sequence[AdjacentFootConstraint],
    ) -> list[ShatrDerivation]:
        """Exact bounded DP/DFS parser for variable-length free-verse Taf'ilah meters."""
        hashw_slot = slots[0]
        ending_slot = slots[-1]
        if not hashw_slot or not ending_slot:
            return []

        lo, hi = repeat_range
        pat_len = len(pattern)
        min_h = min(len(fv.pattern) for fv in hashw_slot)
        max_h = max(len(fv.pattern) for fv in hashw_slot)
        min_e = min(len(fv.pattern) for fv in ending_slot)
        max_e = max(len(fv.pattern) for fv in ending_slot)

        if pat_len < (lo - 1) * min_h + min_e or pat_len > (hi - 1) * max_h + max_e:
            return []

        # Memoize dead states (char_idx, feet_count) that cannot reach pat_len
        dead: set[tuple[int, int]] = set()
        derivations: list[ShatrDerivation] = []

        def _dfs(char_idx: int, feet_used: int, current_feet: list[FootVariation]) -> bool:
            state = (char_idx, feet_used)
            if state in dead:
                return False

            remaining = pat_len - char_idx
            max_more = hi - feet_used
            if max_more <= 0:
                dead.add(state)
                return False
            if remaining < min_e or remaining > (max_more - 1) * max_h + max_e:
                dead.add(state)
                return False

            found_any = False

            # Option A: close hemistich with ending foot if feet_used + 1 >= lo
            if feet_used + 1 >= lo and min_e <= remaining <= max_e:
                for fv in ending_slot:
                    if len(fv.pattern) == remaining and pattern[char_idx:] == fv.pattern:
                        current_feet.append(fv)
                        allowed, c_pen = _evaluate_adjacent_constraints(current_feet, constraints)
                        if allowed:
                            total_cost = sum(f.zihaf_cost for f in current_feet) + c_pen
                            salim_count = sum(1 for f in current_feet if f.is_salim)
                            derivations.append(
                                ShatrDerivation(
                                    meter_key=meter_key,
                                    bahr_type=bahr_type,
                                    feet=list(current_feet),
                                    pattern=pattern,
                                    total_zihaf_cost=total_cost,
                                    salim_count=salim_count,
                                    arudh_or_dharb_class=fv.zihaf_class,
                                    is_exact=True,
                                    arudh_or_dharb_key=fv.rule_key,
                                    constraint_penalty=c_pen,
                                )
                            )
                            found_any = True
                        current_feet.pop()

            # Option B: consume another Hashw foot if we can still place an ending foot
            if feet_used + 1 < hi and remaining > min_e:
                for fv in hashw_slot:
                    plen = len(fv.pattern)
                    if char_idx + plen < pat_len and pattern[char_idx : char_idx + plen] == fv.pattern:
                        current_feet.append(fv)
                        if _dfs(char_idx + plen, feet_used + 1, current_feet):
                            found_any = True
                        current_feet.pop()

            if not found_any:
                dead.add(state)
            return found_any

        _dfs(0, 0, [])
        derivations.sort(key=lambda d: (d.total_zihaf_cost, -d.salim_count, len(d.feet)))
        return derivations

    def match_verse_detailed(
        self,
        sadr_candidates: Sequence[tuple[str, str]],
        ajuz_candidates: Sequence[tuple[str, str]],
        *,
        target_meter: str | None = None,
        prefer_custom: bool | None = None,
    ) -> list[ExactVerseMatch]:
        """Match candidate patterns against all grammars, checking ALL candidate & derivation pairs."""
        has_ajuz = any(c[1] for c in ajuz_candidates)
        grammars_to_check = (
            [g for g in self.grammars if g.meter_key == target_meter]
            if target_meter
            else self.grammars
        )

        matches: list[ExactVerseMatch] = []

        for g in grammars_to_check:
            if g.only_one_shatr and has_ajuz:
                continue

            # Parse ALL Sadr candidates (never greedy-break on first candidate!)
            sadr_parsed: list[tuple[int, tuple[str, str], list[ShatrDerivation]]] = []
            for s_idx, cand in enumerate(sadr_candidates):
                if not cand[1]:
                    continue
                derivs = self.parse_shatr_exact(
                    cand[1],
                    g.sadr_foot_slots,
                    g.meter_key,
                    g.bahr_type,
                    min_rem=g.sadr_min_rem,
                    max_rem=g.sadr_max_rem,
                    constraints=g.adjacent_constraints,
                    repeat_range=g.repeat_range,
                )
                if derivs:
                    sadr_parsed.append((s_idx, cand, derivs))

            if not sadr_parsed:
                continue

            if g.only_one_shatr or not has_ajuz:
                best_single: ExactVerseMatch | None = None
                for s_idx, cand, derivs in sadr_parsed:
                    for sd in derivs:
                        is_valid = (not g.valid_arudh_keys) or (sd.arudh_or_dharb_key in g.valid_arudh_keys)
                        salim_ratio = sd.salim_count / max(len(sd.feet), 1)
                        score = _compute_exact_score(
                            sd.total_zihaf_cost,
                            salim_ratio,
                            is_valid_pair=is_valid,
                            is_tasri=False,
                            is_extended_pair=False,
                        )
                        em = ExactVerseMatch(
                            grammar=g,
                            sadr_deriv=sd,
                            ajuz_deriv=None,
                            sadr_candidate=cand,
                            ajuz_candidate=None,
                            score=score,
                            is_valid_pair=is_valid,
                            is_tasri=False,
                            is_extended_pair=False,
                            total_zihaf_cost=sd.total_zihaf_cost,
                            salim_ratio=salim_ratio,
                            sadr_cand_idx=s_idx,
                            ajuz_cand_idx=0,
                        )
                        if best_single is None or _single_grammar_better(em, best_single):
                            best_single = em
                if best_single is not None:
                    matches.append(best_single)
                continue

            # Parse ALL Ajuz candidates
            ajuz_parsed: list[tuple[int, tuple[str, str], list[ShatrDerivation]]] = []
            for a_idx, cand in enumerate(ajuz_candidates):
                if not cand[1]:
                    continue
                derivs = self.parse_shatr_exact(
                    cand[1],
                    g.ajuz_foot_slots,
                    g.meter_key,
                    g.bahr_type,
                    min_rem=g.ajuz_min_rem,
                    max_rem=g.ajuz_max_rem,
                    constraints=g.adjacent_constraints,
                    repeat_range=None,
                )
                if derivs:
                    ajuz_parsed.append((a_idx, cand, derivs))

            if not ajuz_parsed:
                continue

            # Evaluate ALL (sadr_deriv, ajuz_deriv) pairs across candidates to pick the best valid pair
            best_pair: ExactVerseMatch | None = None
            has_pair_constraints = bool(
                g.valid_arudh_dharb_pairs or g.tasri_arudh_dharb_pairs or g.extended_arudh_dharb_pairs
            )

            for s_idx, s_cand, s_derivs in sadr_parsed:
                for a_idx, a_cand, a_derivs in ajuz_parsed:
                    for sd in s_derivs:
                        for ad in a_derivs:
                            pkey = (sd.arudh_or_dharb_key, ad.arudh_or_dharb_key)
                            is_strict = (not has_pair_constraints) or (pkey in g.valid_arudh_dharb_pairs)
                            is_tasri = (not is_strict) and (pkey in g.tasri_arudh_dharb_pairs)
                            is_ext = (not is_strict) and (not is_tasri) and (pkey in g.extended_arudh_dharb_pairs)
                            is_valid_pair = is_strict or is_tasri or is_ext

                            total_cost = sd.total_zihaf_cost + ad.total_zihaf_cost
                            total_feet = len(sd.feet) + len(ad.feet)
                            salim_ratio = (sd.salim_count + ad.salim_count) / max(total_feet, 1)
                            score = _compute_exact_score(
                                total_cost,
                                salim_ratio,
                                is_valid_pair=is_valid_pair,
                                is_tasri=is_tasri,
                                is_extended_pair=is_ext,
                            )
                            em = ExactVerseMatch(
                                grammar=g,
                                sadr_deriv=sd,
                                ajuz_deriv=ad,
                                sadr_candidate=s_cand,
                                ajuz_candidate=a_cand,
                                score=score,
                                is_valid_pair=is_valid_pair,
                                is_tasri=is_tasri,
                                is_extended_pair=is_ext,
                                total_zihaf_cost=total_cost,
                                salim_ratio=salim_ratio,
                                sadr_cand_idx=s_idx,
                                ajuz_cand_idx=a_idx,
                            )
                            if best_pair is None or _single_grammar_better(em, best_pair):
                                best_pair = em

            if best_pair is not None:
                matches.append(best_pair)

        eff_prefer_custom = self.prefer_custom if prefer_custom is None else prefer_custom
        return self.disambiguate_detailed(matches, prefer_custom=eff_prefer_custom)

    def disambiguate_detailed(
        self,
        matches: Sequence[ExactVerseMatch],
        *,
        prefer_custom: bool = False,
    ) -> list[ExactVerseMatch]:
        """Rank and disambiguate exact matches using principled Farahidian foot-level theorems.

        Pairwise classical tie-breaks (Kamel vs Rajaz, Wafer vs Hazaj, Mashtoor/Manhook single-shatr)
        are strictly scoped to classical candidates and inspect parsed feet—never raw cross-boundary
        substrings and never hijacking custom or Muhmal meters.
        """
        if len(matches) <= 1:
            return list(matches)

        def _tier_rank(tier: str) -> int:
            if prefer_custom:
                return {"custom": 3, "muhmal": 2, "classical": 1}.get(tier, 0)
            return {"classical": 2, "muhmal": 1, "custom": 0}.get(tier, 0)

        def _variation_rank(bahr_type: str) -> int:
            return {
                "tam": 3,
                "mukhalla": 2,
                "majzoo": 1,
                "mashtoor": 1,
                "manhook": 1,
                "muhmal": 1,
                "tafeela": 0,
                "custom": 0,
            }.get(bahr_type, 0)

        def _base_key(m: ExactVerseMatch) -> tuple[int, int, int, int, int, int, int, float, int, int, int]:
            return (
                1 if m.is_valid_pair else 0,
                1 if m.ajuz_cand_idx == 0 else 0,
                1 if m.sadr_cand_idx == 0 else 0,
                -(m.sadr_cand_idx + m.ajuz_cand_idx),
                0 if m.is_extended_pair else 1,
                0 if m.is_tasri else 1,
                -m.total_zihaf_cost,
                m.salim_ratio,
                _tier_rank(m.grammar.tier),
                _variation_rank(m.grammar.bahr_type),
                m.grammar.priority,
            )

        ranked = sorted(matches, key=_base_key, reverse=True)

        # Pairwise classical disambiguation adjustments (strictly among valid classical candidates)
        valid_pool = [m for m in ranked if m.is_valid_pair]
        if len(valid_pool) <= 1:
            return ranked

        def _has_parsed_foot(m: ExactVerseMatch, target_pat: str) -> bool:
            if any(f.pattern == target_pat for f in m.sadr_deriv.feet):
                return True
            if m.ajuz_deriv and any(f.pattern == target_pat for f in m.ajuz_deriv.feet):
                return True
            return False

        # Single-shatr classical preference: when input has no Ajuz, prefer single-shatr classical forms
        # (RajazMashtoor, RajazManhook, SareeMashtoor, MunsarehManhook) over 2-shatr forms of the SAME key
        has_ajuz = any(m.ajuz_deriv is not None for m in valid_pool)
        if not has_ajuz:
            single_classical = [
                m for m in valid_pool if m.grammar.tier == "classical" and m.grammar.only_one_shatr
            ]
            if single_classical and ranked[0].grammar.tier == "classical" and not ranked[0].grammar.only_one_shatr:
                # Only promote a single-shatr meter if it is no worse in zihaf cost than the top 2-shatr classical match
                top_single = single_classical[0]
                if top_single.total_zihaf_cost <= ranked[0].total_zihaf_cost:
                    ranked.remove(top_single)
                    ranked.insert(0, top_single)

        # Refresh valid_pool after single-shatr promotion so pairwise rules preserve it
        valid_pool = [m for m in ranked if m.is_valid_pair]

        # Pairwise Rule 1: Kamel vs Rajaz (both classical & valid; never demote custom tier overrides)
        kamel_valid = [m for m in valid_pool if m.grammar.tier == "classical" and m.grammar.meter_key == "kamel"]
        rajaz_valid = [m for m in valid_pool if m.grammar.tier == "classical" and m.grammar.meter_key == "rajaz"]
        if (
            kamel_valid
            and rajaz_valid
            and ranked[0].grammar.tier == "classical"
            and ranked[0].grammar.meter_key in ("kamel", "rajaz")
        ):
            best_kamel = kamel_valid[0]
            best_rajaz = rajaz_valid[0]
            if _has_parsed_foot(best_kamel, "1110110"):
                if ranked[0] is not best_kamel:
                    ranked.remove(best_kamel)
                    ranked.insert(0, best_kamel)
            else:
                if ranked[0] is not best_rajaz:
                    ranked.remove(best_rajaz)
                    ranked.insert(0, best_rajaz)

        # Pairwise Rule 2: Wafer vs Hazaj (both classical & valid; never demote custom tier overrides)
        wafer_valid = [m for m in valid_pool if m.grammar.tier == "classical" and m.grammar.meter_key == "wafer"]
        hazaj_valid = [m for m in valid_pool if m.grammar.tier == "classical" and m.grammar.meter_key == "hazaj"]
        if (
            wafer_valid
            and hazaj_valid
            and ranked[0].grammar.tier == "classical"
            and ranked[0].grammar.meter_key in ("wafer", "hazaj")
        ):
            best_wafer = wafer_valid[0]
            best_hazaj = hazaj_valid[0]
            if _has_parsed_foot(best_wafer, "1101110"):
                if ranked[0] is not best_wafer:
                    ranked.remove(best_wafer)
                    ranked.insert(0, best_wafer)
            else:
                if ranked[0] is not best_hazaj:
                    ranked.remove(best_hazaj)
                    ranked.insert(0, best_hazaj)

        return ranked

    # ------------------------------------------
    # Slot-Level Viterbi / Edit-Distance DP (Broken Verses)
    # ------------------------------------------

    def align_broken_shatr(
        self,
        pattern: str,
        grammar: MeterGrammar,
        *,
        is_ajuz: bool = False,
    ) -> BrokenShatrAlignment:
        """Align a possibly broken binary pattern against ``grammar`` slots via Levenshtein Viterbi DP.

        Works uniformly for all classical, Muhmal, free-verse, and custom meters.
        """
        slots = grammar.ajuz_foot_slots if (is_ajuz and not grammar.only_one_shatr) else grammar.sadr_foot_slots
        if not pattern or not slots:
            return BrokenShatrAlignment(
                grammar=grammar,
                pattern=pattern,
                feet=[],
                total_edit_distance=len(pattern),
                total_zihaf_cost=0,
                score=0.0,
                is_valid=False,
            )

        if grammar.repeat_range is not None and not is_ajuz:
            return self._align_broken_free_verse(pattern, grammar, slots, grammar.repeat_range)

        return self._align_fixed_slots_viterbi(pattern, grammar, slots)

    def _align_fixed_slots_viterbi(
        self,
        pattern: str,
        grammar: MeterGrammar,
        slots: list[list[FootVariation]],
    ) -> BrokenShatrAlignment:
        m = len(pattern)
        k = len(slots)
        inf = 10**9

        # dp[slot_idx][pos] = (edit_dist, zihaf_cost, prev_pos, chosen_fv)
        dp: list[dict[int, tuple[int, int, int, FootVariation | None]]] = [{} for _ in range(k + 1)]
        dp[0][0] = (0, 0, -1, None)

        for s_idx in range(k):
            slot = slots[s_idx]
            if not slot:
                continue
            min_f = min(len(fv.pattern) for fv in slot)
            max_f = max(len(fv.pattern) for fv in slot)
            # Pick shortest-cost representative for missing foot transitions
            missing_fv = min(slot, key=lambda fv: (len(fv.pattern), fv.zihaf_cost))
            next_layer = dp[s_idx + 1]

            for pos, (cur_ed, cur_zc, _pp, _pfv) in dp[s_idx].items():
                # 1. Missing foot transition (zero bits consumed)
                miss_ed = cur_ed + len(missing_fv.pattern)
                miss_zc = cur_zc + missing_fv.zihaf_cost
                prev_best = next_layer.get(pos)
                if prev_best is None or (miss_ed, miss_zc) < (prev_best[0], prev_best[1]):
                    next_layer[pos] = (miss_ed, miss_zc, pos, missing_fv)

                # 2. Consume slice pattern[pos:pos2]
                min_span = max(1, min_f - 3)
                max_span = min(m - pos, max_f + 3)
                for span_len in range(min_span, max_span + 1):
                    pos2 = pos + span_len
                    seg = pattern[pos:pos2]
                    best_ed = inf
                    best_zc = inf
                    best_fv: FootVariation | None = None
                    for fv in slot:
                        if abs(span_len - len(fv.pattern)) > 4:
                            continue
                        ed = _levenshtein(seg, fv.pattern)
                        if ed < best_ed or (ed == best_ed and fv.zihaf_cost < best_zc):
                            best_ed = ed
                            best_zc = fv.zihaf_cost
                            best_fv = fv
                    if best_fv is None:
                        continue
                    cand_ed = cur_ed + best_ed
                    cand_zc = cur_zc + best_zc
                    prev_best = next_layer.get(pos2)
                    if prev_best is None or (cand_ed, cand_zc) < (prev_best[0], prev_best[1]):
                        next_layer[pos2] = (cand_ed, cand_zc, pos, best_fv)

        # Pick best ending pos accounting for any unconsumed trailing extra bits
        best_end_pos = 0
        best_total_ed = inf
        best_total_zc = inf
        for pos, (ed, zc, _pp, _pfv) in dp[k].items():
            extra = m - pos
            total_ed = ed + extra
            if total_ed < best_total_ed or (total_ed == best_total_ed and zc < best_total_zc):
                best_total_ed = total_ed
                best_total_zc = zc
                best_end_pos = pos

        if best_total_ed >= inf:
            return BrokenShatrAlignment(
                grammar=grammar,
                pattern=pattern,
                feet=[],
                total_edit_distance=m,
                total_zihaf_cost=0,
                score=0.0,
                is_valid=False,
            )

        # Backtrack slot alignments
        rev_feet: list[BrokenFootAlignment] = []
        pos = best_end_pos
        for s_idx in range(k, 0, -1):
            _ed, _zc, prev_pos, chosen_fv = dp[s_idx][pos]
            seg = pattern[prev_pos:pos]
            exp = chosen_fv.pattern if chosen_fv else ""
            if not seg:
                f_ed = len(exp)
                status = FootStatus.MISSING
                f_score = 0.0
            else:
                f_ed = _levenshtein(seg, exp)
                status = FootStatus.OK if f_ed == 0 else FootStatus.BROKEN
                f_denom = max(len(seg), len(exp), 1)
                f_score = round(max(0.0, 1.0 - f_ed / f_denom), 4)
            rev_feet.append(
                BrokenFootAlignment(
                    foot_index=s_idx - 1,
                    variation=chosen_fv,
                    expected_pattern=exp,
                    actual_segment=seg,
                    span=(prev_pos, pos),
                    edit_distance=f_ed,
                    score=f_score,
                    status=status,
                )
            )
            pos = prev_pos

        feet = list(reversed(rev_feet))
        if best_end_pos < m:
            extra_seg = pattern[best_end_pos:]
            feet.append(
                BrokenFootAlignment(
                    foot_index=k,
                    variation=None,
                    expected_pattern="",
                    actual_segment=extra_seg,
                    span=(best_end_pos, m),
                    edit_distance=len(extra_seg),
                    score=0.0,
                    status=FootStatus.EXTRA_BITS,
                )
            )

        expected_total = sum(len(f.expected_pattern) for f in feet if f.status != FootStatus.EXTRA_BITS)
        denom = max(m, expected_total, 1)
        raw_ratio = max(0.0, 1.0 - best_total_ed / denom)
        score = round(raw_ratio * raw_ratio, 4)
        last_var = feet[k - 1].variation if k > 0 else None
        arud_key = last_var.rule_key if last_var is not None else "NoZehafNorEllah"
        return BrokenShatrAlignment(
            grammar=grammar,
            pattern=pattern,
            feet=feet,
            total_edit_distance=best_total_ed,
            total_zihaf_cost=best_total_zc,
            score=score,
            is_valid=(best_total_ed == 0),
            arudh_or_dharb_key=arud_key,
        )

    def _align_broken_free_verse(
        self,
        pattern: str,
        grammar: MeterGrammar,
        slots: list[list[FootVariation]],
        repeat_range: tuple[int, int],
    ) -> BrokenShatrAlignment:
        """Pick best foot count ``n`` in ``repeat_range`` via Viterbi alignment."""
        lo, hi = repeat_range
        hashw_slot = slots[0]
        ending_slot = slots[-1]
        avg_len = max(1, round(sum(len(fv.pattern) for fv in hashw_slot) / max(len(hashw_slot), 1)))
        est = max(lo, min(hi, round(len(pattern) / avg_len)))
        cand_counts = sorted({n for n in range(max(lo, est - 2), min(hi, est + 2) + 1)})

        best: BrokenShatrAlignment | None = None
        for n in cand_counts:
            expanded = [hashw_slot] * (n - 1) + [ending_slot]
            aln = self._align_fixed_slots_viterbi(pattern, grammar, expanded)
            if best is None or (aln.total_edit_distance, aln.total_zihaf_cost) < (
                best.total_edit_distance,
                best.total_zihaf_cost,
            ):
                best = aln
        assert best is not None
        return best

    def match_broken_verse(
        self,
        sadr_candidates: Sequence[tuple[str, str]],
        ajuz_candidates: Sequence[tuple[str, str]],
        *,
        target_meter: str | None = None,
        prefer_custom: bool | None = None,
    ) -> list[BrokenVerseMatch]:
        """Rank all grammars against a broken/irregular verse using slot-level Viterbi DP."""
        has_ajuz = any(c[1] for c in ajuz_candidates)
        grammars_to_check = (
            [g for g in self.grammars if g.meter_key == target_meter]
            if target_meter
            else self.grammars
        )
        eff_prefer_custom = self.prefer_custom if prefer_custom is None else prefer_custom

        results: list[BrokenVerseMatch] = []
        for g in grammars_to_check:
            if g.only_one_shatr and has_ajuz:
                continue

            best_s_aln: BrokenShatrAlignment | None = None
            best_s_cand: tuple[str, str] = sadr_candidates[0] if sadr_candidates else ("", "")
            best_s_idx = 0
            for s_idx, cand in enumerate(sadr_candidates):
                if not cand[1]:
                    continue
                aln = self.align_broken_shatr(cand[1], g, is_ajuz=False)
                if best_s_aln is None or (
                    aln.score,
                    1 if s_idx == 0 else 0,
                    -s_idx,
                    -aln.total_zihaf_cost,
                ) > (
                    best_s_aln.score,
                    1 if best_s_idx == 0 else 0,
                    -best_s_idx,
                    -best_s_aln.total_zihaf_cost,
                ):
                    best_s_aln = aln
                    best_s_cand = cand
                    best_s_idx = s_idx

            if best_s_aln is None:
                continue

            if g.only_one_shatr or not has_ajuz:
                results.append(
                    BrokenVerseMatch(
                        grammar=g,
                        sadr_alignment=best_s_aln,
                        ajuz_alignment=None,
                        sadr_candidate=best_s_cand,
                        ajuz_candidate=None,
                        score=best_s_aln.score,
                        is_valid_pair=True,
                        is_tasri=False,
                        sadr_cand_idx=best_s_idx,
                        ajuz_cand_idx=0,
                    )
                )
                continue

            best_a_aln: BrokenShatrAlignment | None = None
            best_a_cand: tuple[str, str] = ajuz_candidates[0]
            best_a_idx = 0
            for a_idx, cand in enumerate(ajuz_candidates):
                if not cand[1]:
                    continue
                aln = self.align_broken_shatr(cand[1], g, is_ajuz=True)
                if best_a_aln is None or (
                    aln.score,
                    1 if a_idx == 0 else 0,
                    -a_idx,
                    -aln.total_zihaf_cost,
                ) > (
                    best_a_aln.score,
                    1 if best_a_idx == 0 else 0,
                    -best_a_idx,
                    -best_a_aln.total_zihaf_cost,
                ):
                    best_a_aln = aln
                    best_a_cand = cand
                    best_a_idx = a_idx

            if best_a_aln is None:
                continue

            pkey = (best_s_aln.arudh_or_dharb_key, best_a_aln.arudh_or_dharb_key)
            has_pair_rules = bool(
                g.valid_arudh_dharb_pairs or g.tasri_arudh_dharb_pairs or g.extended_arudh_dharb_pairs
            )
            is_strict = (not has_pair_rules) or (pkey in g.valid_arudh_dharb_pairs)
            is_tasri = (not is_strict) and (pkey in g.tasri_arudh_dharb_pairs)
            is_ext = (not is_strict) and (not is_tasri) and (pkey in g.extended_arudh_dharb_pairs)
            combined_score = round((best_s_aln.score + best_a_aln.score) / 2.0, 4)

            results.append(
                BrokenVerseMatch(
                    grammar=g,
                    sadr_alignment=best_s_aln,
                    ajuz_alignment=best_a_aln,
                    sadr_candidate=best_s_cand,
                    ajuz_candidate=best_a_cand,
                    score=combined_score,
                    is_valid_pair=(is_strict or is_tasri or is_ext),
                    is_tasri=is_tasri,
                    sadr_cand_idx=best_s_idx,
                    ajuz_cand_idx=best_a_idx,
                )
            )

        def _tier_rank(tier: str) -> int:
            if eff_prefer_custom:
                return {"custom": 3, "muhmal": 2, "classical": 1}.get(tier, 0)
            return {"classical": 2, "muhmal": 1, "custom": 0}.get(tier, 0)

        results.sort(
            key=lambda m: (
                round(m.score, 3),
                1 if m.is_valid_pair else 0,
                1 if m.ajuz_cand_idx == 0 else 0,
                1 if m.sadr_cand_idx == 0 else 0,
                _tier_rank(m.grammar.tier),
                1 if m.grammar.bahr_type == "tam" else 0,
                m.grammar.priority,
            ),
            reverse=True,
        )
        return results

    # ------------------------------------------
    # Backward-Compatible Legacy Tuple Methods
    # ------------------------------------------

    def match_verse(
        self,
        sadr_candidates: list[tuple[str, str]],
        ajuz_candidates: list[tuple[str, str]],
        target_meter: str | None = None,
    ) -> list[tuple[MeterGrammar, ShatrDerivation | None, ShatrDerivation | None, float, bool]]:
        """Backward-compatible wrapper returning 5-tuples sorted by best match first."""
        detailed = self.match_verse_detailed(
            sadr_candidates,
            ajuz_candidates,
            target_meter=target_meter,
        )
        return [
            (m.grammar, m.sadr_deriv, m.ajuz_deriv, m.score, m.is_valid_pair)
            for m in detailed
        ]

    def disambiguate_exact_matches(
        self,
        candidates: list[
            tuple[MeterGrammar, ShatrDerivation | None, ShatrDerivation | None, float, bool]
        ],
        sadr_pat: str,
        ajuz_pat: str,
    ) -> tuple[MeterGrammar, ShatrDerivation | None, ShatrDerivation | None, float, bool] | None:
        """Backward-compatible wrapper; ``match_verse`` already returns disambiguated order."""
        if not candidates:
            return None
        # Respect already-disambiguated order from match_verse, preferring valid_pair=True
        valid = [c for c in candidates if c[4]]
        return valid[0] if valid else candidates[0]


def _single_grammar_better(a: ExactVerseMatch, b: ExactVerseMatch) -> bool:
    key_a = (
        1 if a.is_valid_pair else 0,
        1 if a.ajuz_cand_idx == 0 else 0,
        1 if a.sadr_cand_idx == 0 else 0,
        -(a.sadr_cand_idx + a.ajuz_cand_idx),
        0 if a.is_extended_pair else 1,
        0 if a.is_tasri else 1,
        -a.total_zihaf_cost,
        a.salim_ratio,
    )
    key_b = (
        1 if b.is_valid_pair else 0,
        1 if b.ajuz_cand_idx == 0 else 0,
        1 if b.sadr_cand_idx == 0 else 0,
        -(b.sadr_cand_idx + b.ajuz_cand_idx),
        0 if b.is_extended_pair else 1,
        0 if b.is_tasri else 1,
        -b.total_zihaf_cost,
        b.salim_ratio,
    )
    return key_a > key_b


_GLOBAL_ENGINE: DeterministicProsodyEngine | None = None


def get_deterministic_engine() -> DeterministicProsodyEngine:
    """Singleton getter for the default classical Deterministic Prosody Engine."""
    global _GLOBAL_ENGINE
    if _GLOBAL_ENGINE is None:
        _GLOBAL_ENGINE = DeterministicProsodyEngine()
    return _GLOBAL_ENGINE

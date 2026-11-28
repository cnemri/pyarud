"""
Declarative, Immutable Specifications for Classical, Muhmal, Free-Verse, and Custom Meters.

Provides frozen, validated value objects for building, serializing, and loading
user-defined poetic meters (البحور المهملة، شعر التفعيلة، الموشحات، والبحور الخاصة)
with zero external dependencies and full backward compatibility with legacy ``Bahr`` classes.
"""

from __future__ import annotations

import json
import re
import tomllib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Any, Literal

from ..core.constants import METER_PRIORITY
from ..exceptions import InvalidMeterSpecError
from .bahr import AdjacentFootConstraint, Bahr
from .tafeela import (
    TAFEELA_FORM_NAMES_AR,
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
from .zihaf import (
    Akal,
    Asab,
    BaseEllahZehaf,
    Batr,
    Edmaar,
    Hadhf,
    HadhfAndKhaban,
    Hathath,
    HathathAndEdmaar,
    Kaff,
    Kasf,
    Khabal,
    KhabalAndKasf,
    Khaban,
    KhabanAndQasar,
    KhabanAndQataa,
    Khazal,
    Nakas,
    NoZehafNorEllah,
    Qabadh,
    Qasar,
    Qataa,
    QataaAndEdmaar,
    Qataf,
    Salam,
    Shakal,
    Tarfeel,
    TarfeelAndEdmaar,
    TarfeelAndKhaban,
    Tasbeegh,
    TasbeeghAndKhaban,
    Tasheeth,
    Tatheel,
    TatheelAndEdmaar,
    TatheelAndKhaban,
    TatheelAndTay,
    Tay,
    TayAndKasf,
    Thalm,
    Tharm,
    Waqas,
    Waqf,
    WaqfAndTay,
)

RuleKind = Literal["salim", "zihaf", "illah", "compound"]
MeterTierLiteral = Literal["classical", "muhmal", "custom"]
EndingUnitLiteral = Literal["watad_majmu", "sabab_khafif", "watad_mafruq", "other"]

_RE_BINARY_PATTERN = re.compile(r"^[01]+$")
_RE_TAFEELA_PATTERN = re.compile(r"^[01]{2,}$")
_VALID_TIERS: frozenset[str] = frozenset({"classical", "muhmal", "custom"})
_VALID_RULE_KINDS: frozenset[str] = frozenset({"salim", "zihaf", "illah", "compound"})
_VALID_ENDING_UNITS: frozenset[str] = frozenset(
    {"watad_majmu", "sabab_khafif", "watad_mafruq", "other"}
)


def _identity_transform(pattern: str) -> str:
    return pattern


def _freeze_mapping(mapping: Mapping[str, Any] | None) -> Mapping[str, Any]:
    if not mapping:
        return MappingProxyType({})
    return MappingProxyType(dict(mapping))


def _freeze_str_mapping(mapping: Mapping[str, str] | None) -> Mapping[str, str]:
    if not mapping:
        return MappingProxyType({})
    return MappingProxyType(dict(mapping))


# ==========================================
# 1. ProsodicRule
# ==========================================


@dataclass(frozen=True, slots=True, eq=False)
class ProsodicRule:
    """Immutable, hashable prosodic modification rule (Zihaf, 'Ilah, or custom transformation).

    Transforms a binary pattern string (``'1'`` = Haraka, ``'0'`` = Sukun) into a new
    binary pattern string or ``None`` if the rule is not applicable to the input foot.
    """

    key: str
    name_ar: str
    name_en: str
    kind: RuleKind = "zihaf"
    cost: int = 1
    transform: Callable[[str], str | None] = _identity_transform
    form_names_ar: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}))
    description_ar: str = ""
    is_illah: bool = False
    legacy_cls: type[BaseEllahZehaf] | None = None
    rule_spec: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    sub_rules: tuple[ProsodicRule, ...] = ()

    def __post_init__(self) -> None:
        if not self.key or not self.key.strip():
            raise InvalidMeterSpecError("ProsodicRule.key must be a non-empty string.")
        if self.kind not in _VALID_RULE_KINDS:
            raise InvalidMeterSpecError(
                f"Invalid ProsodicRule.kind '{self.kind}'; expected one of {sorted(_VALID_RULE_KINDS)}."
            )
        if self.cost < 0:
            raise InvalidMeterSpecError(f"ProsodicRule.cost must be >= 0, got {self.cost}.")
        object.__setattr__(self, "form_names_ar", _freeze_str_mapping(self.form_names_ar))
        object.__setattr__(self, "rule_spec", _freeze_mapping(self.rule_spec))
        object.__setattr__(self, "sub_rules", tuple(self.sub_rules))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, ProsodicRule):
            return (
                self.key == other.key
                and self.kind == other.kind
                and self.cost == other.cost
                and self.is_illah == other.is_illah
            )
        return False

    def __hash__(self) -> int:
        return hash((self.key, self.kind, self.cost, self.is_illah))

    def apply(self, pattern: str) -> str | None:
        """Apply this rule to a binary pattern string; returns ``None`` if inapplicable."""
        if not pattern or not _RE_BINARY_PATTERN.match(pattern):
            return None
        result = self.transform(pattern)
        if result is None or not result or not _RE_BINARY_PATTERN.match(result):
            return None
        return result

    @classmethod
    def delete_at(
        cls,
        key: str,
        index: int,
        *,
        expected: str | None = None,
        name_ar: str = "",
        name_en: str = "",
        kind: RuleKind = "zihaf",
        cost: int = 1,
        is_illah: bool = False,
        description_ar: str = "",
        form_names_ar: Mapping[str, str] | None = None,
    ) -> ProsodicRule:
        """Create a rule that deletes the bit at ``index`` (optionally checking ``expected`` bit)."""
        if index < 0:
            raise InvalidMeterSpecError(f"delete_at index must be >= 0, got {index}.")
        if expected is not None and expected not in ("0", "1"):
            raise InvalidMeterSpecError(f"expected bit must be '0', '1', or None, got {expected!r}.")

        def _tx(pat: str) -> str | None:
            if index >= len(pat):
                return None
            if expected is not None and pat[index] != expected:
                return None
            res = pat[:index] + pat[index + 1 :]
            return res if res else None

        spec: dict[str, Any] = {"op": "delete_at", "index": index}
        if expected is not None:
            spec["expected"] = expected
        return cls(
            key=key,
            name_ar=name_ar or key,
            name_en=name_en or key,
            kind=kind,
            cost=cost,
            transform=_tx,
            form_names_ar=form_names_ar or {},
            description_ar=description_ar,
            is_illah=is_illah,
            rule_spec=spec,
        )

    @classmethod
    def quiesce_at(
        cls,
        key: str,
        index: int,
        *,
        name_ar: str = "",
        name_en: str = "",
        kind: RuleKind = "zihaf",
        cost: int = 1,
        is_illah: bool = False,
        description_ar: str = "",
        form_names_ar: Mapping[str, str] | None = None,
    ) -> ProsodicRule:
        """Create a rule that turns a Mutaharrik (``'1'``) at ``index`` into a Sakin (``'0'``)."""
        if index < 0:
            raise InvalidMeterSpecError(f"quiesce_at index must be >= 0, got {index}.")

        def _tx(pat: str) -> str | None:
            if index >= len(pat) or pat[index] != "1":
                return None
            return pat[:index] + "0" + pat[index + 1 :]

        return cls(
            key=key,
            name_ar=name_ar or key,
            name_en=name_en or key,
            kind=kind,
            cost=cost,
            transform=_tx,
            form_names_ar=form_names_ar or {},
            description_ar=description_ar,
            is_illah=is_illah,
            rule_spec={"op": "quiesce_at", "index": index},
        )

    @classmethod
    def append_pattern(
        cls,
        key: str,
        suffix: str,
        *,
        require_suffix: str | None = None,
        name_ar: str = "",
        name_en: str = "",
        kind: RuleKind = "illah",
        cost: int = 0,
        is_illah: bool = True,
        description_ar: str = "",
        form_names_ar: Mapping[str, str] | None = None,
    ) -> ProsodicRule:
        """Create an addition rule that appends ``suffix`` (e.g. ``'10'`` or ``'0'``)."""
        if not suffix or not _RE_BINARY_PATTERN.match(suffix):
            raise InvalidMeterSpecError(f"append_pattern suffix must be binary [01]+, got {suffix!r}.")
        if require_suffix is not None and not _RE_BINARY_PATTERN.match(require_suffix):
            raise InvalidMeterSpecError(
                f"append_pattern require_suffix must be binary [01]+, got {require_suffix!r}."
            )

        def _tx(pat: str) -> str | None:
            if require_suffix is not None and not pat.endswith(require_suffix):
                return None
            return pat + suffix

        spec: dict[str, Any] = {"op": "append_pattern", "suffix": suffix}
        if require_suffix is not None:
            spec["require_suffix"] = require_suffix
        return cls(
            key=key,
            name_ar=name_ar or key,
            name_en=name_en or key,
            kind=kind,
            cost=cost,
            transform=_tx,
            form_names_ar=form_names_ar or {},
            description_ar=description_ar,
            is_illah=is_illah,
            rule_spec=spec,
        )

    @classmethod
    def strip_suffix(
        cls,
        key: str,
        suffix: str,
        *,
        replace_with: str = "",
        name_ar: str = "",
        name_en: str = "",
        kind: RuleKind = "illah",
        cost: int = 0,
        is_illah: bool = True,
        description_ar: str = "",
        form_names_ar: Mapping[str, str] | None = None,
    ) -> ProsodicRule:
        """Create a deletion/cadence rule stripping ``suffix`` and optionally appending ``replace_with``."""
        if not suffix or not _RE_BINARY_PATTERN.match(suffix):
            raise InvalidMeterSpecError(f"strip_suffix suffix must be binary [01]+, got {suffix!r}.")
        if replace_with and not _RE_BINARY_PATTERN.match(replace_with):
            raise InvalidMeterSpecError(
                f"strip_suffix replace_with must be binary [01]*, got {replace_with!r}."
            )

        def _tx(pat: str) -> str | None:
            if not pat.endswith(suffix):
                return None
            res = pat[: -len(suffix)] + replace_with
            return res if res else None

        return cls(
            key=key,
            name_ar=name_ar or key,
            name_en=name_en or key,
            kind=kind,
            cost=cost,
            transform=_tx,
            form_names_ar=form_names_ar or {},
            description_ar=description_ar,
            is_illah=is_illah,
            rule_spec={"op": "strip_suffix", "suffix": suffix, "replace_with": replace_with},
        )

    @classmethod
    def explicit(
        cls,
        key: str,
        mapping: Mapping[str, str],
        *,
        name_ar: str = "",
        name_en: str = "",
        kind: RuleKind = "zihaf",
        cost: int = 1,
        is_illah: bool = False,
        description_ar: str = "",
        form_names_ar: Mapping[str, str] | None = None,
    ) -> ProsodicRule:
        """Create a rule defined by an explicit ``input_pattern -> output_pattern`` map."""
        if not mapping:
            raise InvalidMeterSpecError("explicit mapping must not be empty.")
        clean_map: dict[str, str] = {}
        for src, dst in mapping.items():
            if not _RE_BINARY_PATTERN.match(src) or not _RE_BINARY_PATTERN.match(dst):
                raise InvalidMeterSpecError(
                    f"explicit mapping entries must be binary [01]+, got {src!r} -> {dst!r}."
                )
            clean_map[src] = dst

        frozen_map = MappingProxyType(clean_map)

        def _tx(pat: str) -> str | None:
            return frozen_map.get(pat)

        return cls(
            key=key,
            name_ar=name_ar or key,
            name_en=name_en or key,
            kind=kind,
            cost=cost,
            transform=_tx,
            form_names_ar=form_names_ar or {},
            description_ar=description_ar,
            is_illah=is_illah,
            rule_spec={"op": "explicit", "mapping": dict(clean_map)},
        )

    @classmethod
    def compose(
        cls,
        key: str,
        *rules: ProsodicRule,
        name_ar: str = "",
        name_en: str = "",
        kind: RuleKind = "compound",
        cost: int | None = None,
        is_illah: bool | None = None,
        description_ar: str = "",
        form_names_ar: Mapping[str, str] | None = None,
    ) -> ProsodicRule:
        """Compose multiple ``ProsodicRule`` transformations left-to-right."""
        if not rules:
            raise InvalidMeterSpecError("ProsodicRule.compose requires at least one rule.")
        rule_tuple = tuple(rules)

        def _tx(pat: str) -> str | None:
            cur: str | None = pat
            for r in rule_tuple:
                if cur is None:
                    return None
                cur = r.apply(cur)
            return cur

        total_cost = sum(r.cost for r in rule_tuple) if cost is None else cost
        any_illah = any(r.is_illah for r in rule_tuple) if is_illah is None else is_illah
        return cls(
            key=key,
            name_ar=name_ar or " + ".join(r.name_ar for r in rule_tuple),
            name_en=name_en or " + ".join(r.name_en for r in rule_tuple),
            kind=kind,
            cost=total_cost,
            transform=_tx,
            form_names_ar=form_names_ar or {},
            description_ar=description_ar,
            is_illah=any_illah,
            rule_spec={"op": "compose", "rules": [r.key for r in rule_tuple]},
            sub_rules=rule_tuple,
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize rule metadata and declarative spec to a plain dictionary."""
        out: dict[str, Any] = {
            "key": self.key,
            "name_ar": self.name_ar,
            "name_en": self.name_en,
            "kind": self.kind,
            "cost": self.cost,
            "is_illah": self.is_illah,
        }
        if self.description_ar:
            out["description_ar"] = self.description_ar
        if self.form_names_ar:
            out["form_names_ar"] = dict(self.form_names_ar)
        if self.rule_spec:
            out["spec"] = dict(self.rule_spec)
        return out

    @classmethod
    def from_dict(
        cls,
        data: Mapping[str, Any],
        *,
        known_rules: Mapping[str, ProsodicRule] | None = None,
    ) -> ProsodicRule:
        """Deserialize a ``ProsodicRule`` from a JSON/TOML dictionary."""
        key = str(data.get("key", "")).strip()
        if not key:
            raise InvalidMeterSpecError("Rule dictionary is missing required field 'key'.")

        lookup = {**CLASSICAL_RULES, **(known_rules or {})}
        spec = data.get("spec")
        if spec is None and key in lookup:
            return lookup[key]
        if not isinstance(spec, Mapping):
            raise InvalidMeterSpecError(
                f"Custom rule '{key}' must provide a 'spec' object or match a built-in rule key."
            )

        op = spec.get("op")
        name_ar = str(data.get("name_ar", key))
        name_en = str(data.get("name_en", key))
        kind_raw = str(data.get("kind", "zihaf"))
        if kind_raw not in _VALID_RULE_KINDS:
            raise InvalidMeterSpecError(f"Invalid rule kind '{kind_raw}' for rule '{key}'.")
        kind: RuleKind = kind_raw  # type: ignore[assignment]
        cost = int(data.get("cost", 1))
        is_illah = bool(data.get("is_illah", kind == "illah"))
        desc = str(data.get("description_ar", ""))
        form_names = data.get("form_names_ar")
        fnames_map: Mapping[str, str] | None = (
            {str(k): str(v) for k, v in form_names.items()}
            if isinstance(form_names, Mapping)
            else None
        )

        if op == "delete_at":
            return cls.delete_at(
                key,
                int(spec["index"]),
                expected=str(spec["expected"]) if "expected" in spec and spec["expected"] is not None else None,
                name_ar=name_ar,
                name_en=name_en,
                kind=kind,
                cost=cost,
                is_illah=is_illah,
                description_ar=desc,
                form_names_ar=fnames_map,
            )
        if op == "quiesce_at":
            return cls.quiesce_at(
                key,
                int(spec["index"]),
                name_ar=name_ar,
                name_en=name_en,
                kind=kind,
                cost=cost,
                is_illah=is_illah,
                description_ar=desc,
                form_names_ar=fnames_map,
            )
        if op == "append_pattern":
            return cls.append_pattern(
                key,
                str(spec["suffix"]),
                require_suffix=str(spec["require_suffix"]) if spec.get("require_suffix") else None,
                name_ar=name_ar,
                name_en=name_en,
                kind=kind,
                cost=cost,
                is_illah=is_illah,
                description_ar=desc,
                form_names_ar=fnames_map,
            )
        if op == "strip_suffix":
            return cls.strip_suffix(
                key,
                str(spec["suffix"]),
                replace_with=str(spec.get("replace_with", "")),
                name_ar=name_ar,
                name_en=name_en,
                kind=kind,
                cost=cost,
                is_illah=is_illah,
                description_ar=desc,
                form_names_ar=fnames_map,
            )
        if op == "explicit":
            raw_map = spec.get("mapping")
            if not isinstance(raw_map, Mapping):
                raise InvalidMeterSpecError(f"Rule '{key}' with op='explicit' requires a 'mapping' dict.")
            return cls.explicit(
                key,
                {str(k): str(v) for k, v in raw_map.items()},
                name_ar=name_ar,
                name_en=name_en,
                kind=kind,
                cost=cost,
                is_illah=is_illah,
                description_ar=desc,
                form_names_ar=fnames_map,
            )
        if op == "compose":
            sub_keys = spec.get("rules")
            if not isinstance(sub_keys, Sequence) or isinstance(sub_keys, (str, bytes)):
                raise InvalidMeterSpecError(f"Rule '{key}' with op='compose' requires a 'rules' list.")
            resolved_subs: list[ProsodicRule] = []
            for sk in sub_keys:
                sk_str = str(sk)
                if sk_str not in lookup:
                    raise InvalidMeterSpecError(f"Unknown rule '{sk_str}' in compose rule '{key}'.")
                resolved_subs.append(lookup[sk_str])
            return cls.compose(
                key,
                *resolved_subs,
                name_ar=name_ar,
                name_en=name_en,
                kind=kind,
                cost=cost,
                is_illah=is_illah,
                description_ar=desc,
                form_names_ar=fnames_map,
            )

        raise InvalidMeterSpecError(f"Unsupported rule spec op '{op}' for rule '{key}'.")


# ==========================================
# 2. Pre-Built Classical Rules & Legacy Bridge
# ==========================================


def _legacy_kind_to_rule_kind(zihaf_cls: type[BaseEllahZehaf]) -> RuleKind:
    k = zihaf_cls.kind
    if k == "salim":
        return "salim"
    if k in ("zihaf", "kharm"):
        return "zihaf"
    if k in ("illah_ziyada", "illah_naqs", "ma_yajri_majra_al_illah"):
        return "illah"
    return "compound"


def _make_legacy_rule(
    zihaf_cls: type[BaseEllahZehaf],
    transform: Callable[[str], str | None],
    *,
    rule_spec: Mapping[str, Any] | None = None,
) -> ProsodicRule:
    return ProsodicRule(
        key=zihaf_cls.__name__,
        name_ar=zihaf_cls.name_ar,
        name_en=zihaf_cls.name_en,
        kind=_legacy_kind_to_rule_kind(zihaf_cls),
        cost=zihaf_cls.cost,
        transform=transform,
        description_ar=zihaf_cls.description_ar,
        is_illah=zihaf_cls.is_illah,
        legacy_cls=zihaf_cls,
        rule_spec=rule_spec or {},
    )


SALIM = _make_legacy_rule(NoZehafNorEllah, _identity_transform, rule_spec={"op": "salim"})
KHABAN = _make_legacy_rule(
    Khaban,
    lambda p: p[:1] + p[2:] if len(p) > 1 and p[1] == "0" else None,
    rule_spec={"op": "delete_at", "index": 1, "expected": "0"},
)
TAY = _make_legacy_rule(
    Tay,
    lambda p: p[:3] + p[4:] if len(p) > 3 and p[3] == "0" else None,
    rule_spec={"op": "delete_at", "index": 3, "expected": "0"},
)
WAQAS = _make_legacy_rule(
    Waqas,
    lambda p: p[:1] + p[2:] if len(p) > 1 and p[1] == "1" else None,
    rule_spec={"op": "delete_at", "index": 1, "expected": "1"},
)
QABADH = _make_legacy_rule(
    Qabadh,
    lambda p: p[:4] + p[5:] if len(p) > 4 and p[4] == "0" else None,
    rule_spec={"op": "delete_at", "index": 4, "expected": "0"},
)
KAFF = _make_legacy_rule(
    Kaff,
    lambda p: p[:6] + p[7:] if len(p) > 6 and p[6] == "0" else None,
    rule_spec={"op": "delete_at", "index": 6, "expected": "0"},
)
AKAL = _make_legacy_rule(
    Akal,
    lambda p: p[:4] + p[5:] if len(p) > 4 and p[4] == "1" else None,
    rule_spec={"op": "delete_at", "index": 4, "expected": "1"},
)
EDMAAR = _make_legacy_rule(
    Edmaar,
    lambda p: p[:1] + "0" + p[2:] if len(p) > 1 and p[1] == "1" else None,
    rule_spec={"op": "quiesce_at", "index": 1},
)
ASAB = _make_legacy_rule(
    Asab,
    lambda p: p[:4] + "0" + p[5:] if len(p) > 4 and p[4] == "1" else None,
    rule_spec={"op": "quiesce_at", "index": 4},
)
KHABAL = _make_legacy_rule(
    Khabal,
    lambda p: p[0] + p[2] + p[4:] if len(p) > 3 and p[1] == "0" and p[3] == "0" else None,
    rule_spec={"op": "compose", "rules": ["Tay", "Khaban"]},
)
KHAZAL = _make_legacy_rule(
    Khazal,
    lambda p: p[0] + "0" + p[2] + p[4:] if len(p) > 3 and p[1] == "1" and p[3] == "0" else None,
    rule_spec={"op": "compose", "rules": ["Edmaar", "Tay"]},
)
SHAKAL = _make_legacy_rule(
    Shakal,
    lambda p: p[0] + p[2:6] + p[7:] if len(p) > 6 and p[1] == "0" and p[6] == "0" else None,
    rule_spec={"op": "compose", "rules": ["Kaff", "Khaban"]},
)
NAKAS = _make_legacy_rule(
    Nakas,
    lambda p: p[:4] + "0" + p[5:6] + p[7:] if len(p) > 6 and p[4] == "1" and p[6] == "0" else None,
    rule_spec={"op": "compose", "rules": ["Asab", "Kaff"]},
)
TASHEETH = _make_legacy_rule(
    Tasheeth,
    lambda p: p[:2] + p[3:] if len(p) > 2 and p[2] == "1" else None,
    rule_spec={"op": "delete_at", "index": 2, "expected": "1"},
)
THALM = _make_legacy_rule(
    Thalm,
    lambda p: p[1:] if len(p) > 1 and p[0] == "1" else None,
    rule_spec={"op": "delete_at", "index": 0, "expected": "1"},
)
THARM = _make_legacy_rule(
    Tharm,
    lambda p: p[1:4] + p[5:] if len(p) > 4 and p[0] == "1" and p[4] == "0" else None,
    rule_spec={"op": "compose", "rules": ["Qabadh", "Thalm"]},
)
TARFEEL = _make_legacy_rule(
    Tarfeel,
    lambda p: p + "10" if p.endswith("110") else None,
    rule_spec={"op": "append_pattern", "suffix": "10", "require_suffix": "110"},
)
TATHEEL = _make_legacy_rule(
    Tatheel,
    lambda p: p + "0" if p.endswith("110") else None,
    rule_spec={"op": "append_pattern", "suffix": "0", "require_suffix": "110"},
)
TASBEEGH = _make_legacy_rule(
    Tasbeegh,
    lambda p: p + "0" if p.endswith("10") else None,
    rule_spec={"op": "append_pattern", "suffix": "0", "require_suffix": "10"},
)
TATHEEL_AND_EDMAAR = _make_legacy_rule(
    TatheelAndEdmaar,
    lambda p: p[:1] + "0" + p[2:] + "0" if len(p) > 3 and p[1] == "1" and p.endswith("110") else None,
    rule_spec={"op": "compose", "rules": ["Edmaar", "Tatheel"]},
)
TATHEEL_AND_KHABAN = _make_legacy_rule(
    TatheelAndKhaban,
    lambda p: p[:1] + p[2:] + "0" if len(p) > 3 and p[1] == "0" and p.endswith("110") else None,
    rule_spec={"op": "compose", "rules": ["Khaban", "Tatheel"]},
)
TATHEEL_AND_TAY = _make_legacy_rule(
    TatheelAndTay,
    lambda p: p[:3] + p[4:] + "0" if len(p) > 4 and p[3] == "0" and p.endswith("110") else None,
    rule_spec={"op": "compose", "rules": ["Tay", "Tatheel"]},
)
TARFEEL_AND_EDMAAR = _make_legacy_rule(
    TarfeelAndEdmaar,
    lambda p: p[:1] + "0" + p[2:] + "10" if len(p) > 3 and p[1] == "1" and p.endswith("110") else None,
    rule_spec={"op": "compose", "rules": ["Edmaar", "Tarfeel"]},
)
TARFEEL_AND_KHABAN = _make_legacy_rule(
    TarfeelAndKhaban,
    lambda p: p[:1] + p[2:] + "10" if len(p) > 3 and p[1] == "0" and p.endswith("110") else None,
    rule_spec={"op": "compose", "rules": ["Khaban", "Tarfeel"]},
)
TASBEEGH_AND_KHABAN = _make_legacy_rule(
    TasbeeghAndKhaban,
    lambda p: p[:1] + p[2:] + "0" if len(p) > 3 and p[1] == "0" and p.endswith("10") else None,
    rule_spec={"op": "compose", "rules": ["Khaban", "Tasbeegh"]},
)
HADHF = _make_legacy_rule(
    Hadhf,
    lambda p: p[:-2] if len(p) > 2 and p.endswith("10") else None,
    rule_spec={"op": "strip_suffix", "suffix": "10", "replace_with": ""},
)
HADHF_AND_KHABAN = _make_legacy_rule(
    HadhfAndKhaban,
    lambda p: p[:1] + p[2:-2] if len(p) > 4 and p[1] == "0" and p.endswith("10") else None,
    rule_spec={"op": "compose", "rules": ["Hadhf", "Khaban"]},
)
QATAF = _make_legacy_rule(
    Qataf,
    lambda p: p[:4] + "0" if len(p) == 7 and p[4] == "1" and p.endswith("10") else None,
    rule_spec={"op": "compose", "rules": ["Hadhf", "Asab"]},
)
QATAA = _make_legacy_rule(
    Qataa,
    lambda p: p[:-2] + "0" if len(p) >= 3 and p.endswith("110") else None,
    rule_spec={"op": "strip_suffix", "suffix": "10", "replace_with": "0"},
)
KHABAN_AND_QATAA = _make_legacy_rule(
    KhabanAndQataa,
    lambda p: p[:1] + p[2:-2] + "0" if len(p) > 4 and p[1] == "0" and p.endswith("110") else None,
    rule_spec={"op": "compose", "rules": ["Qataa", "Khaban"]},
)
QATAA_AND_EDMAAR = _make_legacy_rule(
    QataaAndEdmaar,
    lambda p: p[:1] + "0" + p[2:-2] + "0" if len(p) > 4 and p[1] == "1" and p.endswith("110") else None,
    rule_spec={"op": "compose", "rules": ["Qataa", "Edmaar"]},
)
QASAR = _make_legacy_rule(
    Qasar,
    lambda p: p[:-2] + "0" if len(p) >= 2 and p.endswith("10") else None,
    rule_spec={"op": "strip_suffix", "suffix": "10", "replace_with": "0"},
)
KHABAN_AND_QASAR = _make_legacy_rule(
    KhabanAndQasar,
    lambda p: p[:1] + p[2:-2] + "0" if len(p) > 3 and p[1] == "0" and p.endswith("10") else None,
    rule_spec={"op": "compose", "rules": ["Qasar", "Khaban"]},
)
BATR = _make_legacy_rule(
    Batr,
    lambda p: p[:-4] + "0" if len(p) >= 5 and p.endswith("11010") else None,
    rule_spec={"op": "compose", "rules": ["Hadhf", "Qataa"]},
)
HATHATH = _make_legacy_rule(
    Hathath,
    lambda p: p[:-3] if len(p) > 3 and p.endswith("110") else None,
    rule_spec={"op": "strip_suffix", "suffix": "110", "replace_with": ""},
)
HATHATH_AND_EDMAAR = _make_legacy_rule(
    HathathAndEdmaar,
    lambda p: p[:1] + "0" + p[2:-3] if len(p) > 4 and p[1] == "1" and p.endswith("110") else None,
    rule_spec={"op": "compose", "rules": ["Hathath", "Edmaar"]},
)
SALAM = _make_legacy_rule(
    Salam,
    lambda p: p[:-3] if len(p) > 3 and p.endswith("101") else None,
    rule_spec={"op": "strip_suffix", "suffix": "101", "replace_with": ""},
)
KASF = _make_legacy_rule(
    Kasf,
    lambda p: p[:-1] if len(p) >= 3 and p.endswith("101") else None,
    rule_spec={"op": "strip_suffix", "suffix": "1", "replace_with": ""},
)
WAQF = _make_legacy_rule(
    Waqf,
    lambda p: p[:-1] + "0" if len(p) >= 3 and p.endswith("101") else None,
    rule_spec={"op": "strip_suffix", "suffix": "1", "replace_with": "0"},
)
WAQF_AND_TAY = _make_legacy_rule(
    WaqfAndTay,
    lambda p: p[:3] + p[4:-1] + "0" if len(p) >= 6 and p[3] == "0" and p.endswith("101") else None,
    rule_spec={"op": "compose", "rules": ["Tay", "Waqf"]},
)
TAY_AND_KASF = _make_legacy_rule(
    TayAndKasf,
    lambda p: p[:3] + p[4:-1] if len(p) >= 6 and p[3] == "0" and p.endswith("101") else None,
    rule_spec={"op": "compose", "rules": ["Tay", "Kasf"]},
)
KHABAL_AND_KASF = _make_legacy_rule(
    KhabalAndKasf,
    lambda p: p[0] + p[2] + p[4:-1] if len(p) >= 6 and p[1] == "0" and p[3] == "0" and p.endswith("101") else None,
    rule_spec={"op": "compose", "rules": ["Khabal", "Kasf"]},
)

_ALL_CLASSICAL_RULES_LIST: tuple[ProsodicRule, ...] = (
    SALIM,
    KHABAN,
    TAY,
    WAQAS,
    QABADH,
    KAFF,
    AKAL,
    EDMAAR,
    ASAB,
    KHABAL,
    KHAZAL,
    SHAKAL,
    NAKAS,
    TASHEETH,
    THALM,
    THARM,
    TARFEEL,
    TATHEEL,
    TASBEEGH,
    TATHEEL_AND_EDMAAR,
    TATHEEL_AND_KHABAN,
    TATHEEL_AND_TAY,
    TARFEEL_AND_EDMAAR,
    TARFEEL_AND_KHABAN,
    TASBEEGH_AND_KHABAN,
    HADHF,
    HADHF_AND_KHABAN,
    QATAF,
    QATAA,
    KHABAN_AND_QATAA,
    QATAA_AND_EDMAAR,
    QASAR,
    KHABAN_AND_QASAR,
    BATR,
    HATHATH,
    HATHATH_AND_EDMAAR,
    SALAM,
    KASF,
    WAQF,
    WAQF_AND_TAY,
    TAY_AND_KASF,
    KHABAL_AND_KASF,
)

_LEGACY_CLASS_TO_RULE: dict[type[BaseEllahZehaf], ProsodicRule] = {
    r.legacy_cls: r for r in _ALL_CLASSICAL_RULES_LIST if r.legacy_cls is not None
}

# Lookup by exact class name, lowercase name, and ergonomic aliases (e.g. "salim")
_RULES_LOOKUP: dict[str, ProsodicRule] = {}
for _r in _ALL_CLASSICAL_RULES_LIST:
    _RULES_LOOKUP[_r.key] = _r
    _RULES_LOOKUP[_r.key.lower()] = _r
    _RULES_LOOKUP[_r.name_en.lower()] = _r
_RULES_LOOKUP["salim"] = SALIM
_RULES_LOOKUP["sahih"] = SALIM
_RULES_LOOKUP["aql"] = AKAL
_RULES_LOOKUP["idmar"] = EDMAAR
_RULES_LOOKUP["qabdh"] = QABADH
_RULES_LOOKUP["qasr"] = QASAR
_RULES_LOOKUP["qat"] = QATAA
_RULES_LOOKUP["naqs"] = NAKAS
_RULES_LOOKUP["khabn"] = KHABAN
_RULES_LOOKUP["tayy"] = TAY
_RULES_LOOKUP["waqs"] = WAQAS
_RULES_LOOKUP["khazl"] = KHAZAL

CLASSICAL_RULES: Mapping[str, ProsodicRule] = MappingProxyType(_RULES_LOOKUP)


def rule_from_legacy(zihaf_cls: type[BaseEllahZehaf]) -> ProsodicRule:
    """Convert any classical or custom ``BaseEllahZehaf`` subclass into a ``ProsodicRule``."""
    cached = _LEGACY_CLASS_TO_RULE.get(zihaf_cls)
    if cached is not None:
        return cached

    def _custom_legacy_tx(pat: str) -> str | None:
        class _AdHocTafeela(Tafeela):
            name = pat
            name_en = pat
            base_pattern = pat
            ending_unit_default = "watad_majmu" if pat.endswith("110") else (
                "watad_mafruq" if pat.endswith("101") else (
                    "sabab_khafif" if pat.endswith("10") else "other"
                )
            )

        try:
            return zihaf_cls(_AdHocTafeela()).modified_tafeela.pattern_str
        except AssertionError:
            return None

    return ProsodicRule(
        key=zihaf_cls.__name__,
        name_ar=zihaf_cls.name_ar,
        name_en=zihaf_cls.name_en,
        kind=_legacy_kind_to_rule_kind(zihaf_cls),
        cost=zihaf_cls.cost,
        transform=_custom_legacy_tx,
        description_ar=zihaf_cls.description_ar,
        is_illah=zihaf_cls.is_illah,
        legacy_cls=zihaf_cls,
    )


def _resolve_rule(
    rule: ProsodicRule | type[BaseEllahZehaf] | str,
    *,
    extra_rules: Mapping[str, ProsodicRule] | None = None,
) -> ProsodicRule:
    if isinstance(rule, ProsodicRule):
        return rule
    if isinstance(rule, type) and issubclass(rule, BaseEllahZehaf):
        return rule_from_legacy(rule)
    if isinstance(rule, str):
        key = rule.strip()
        if extra_rules and key in extra_rules:
            return extra_rules[key]
        if key in CLASSICAL_RULES:
            return CLASSICAL_RULES[key]
        if key.lower() in CLASSICAL_RULES:
            return CLASSICAL_RULES[key.lower()]
        raise InvalidMeterSpecError(f"Unknown prosodic rule '{rule}'.")
    raise InvalidMeterSpecError(f"Unsupported rule reference: {rule!r}.")


# ==========================================
# 3. TafeelaSpec
# ==========================================


@dataclass(frozen=True, slots=True, eq=False)
class TafeelaSpec:
    """Immutable, validated specification of a prosodic foot (تفعيلة)."""

    key: str
    name_ar: str
    name_en: str
    pattern: str
    allowed_zihafs: tuple[ProsodicRule, ...] = ()
    ending_unit: EndingUnitLiteral = "other"
    form_names_ar: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}))
    legacy_cls: type[Tafeela] | None = None

    def __post_init__(self) -> None:
        if not self.key or not self.key.strip():
            raise InvalidMeterSpecError("TafeelaSpec.key must be a non-empty string.")
        if not _RE_TAFEELA_PATTERN.match(self.pattern):
            raise InvalidMeterSpecError(
                f"TafeelaSpec '{self.key}' pattern must match ^[01]{{2,}}$, got {self.pattern!r}."
            )
        if self.ending_unit not in _VALID_ENDING_UNITS:
            raise InvalidMeterSpecError(
                f"Invalid ending_unit '{self.ending_unit}' on TafeelaSpec '{self.key}'."
            )
        object.__setattr__(self, "allowed_zihafs", tuple(self.allowed_zihafs))
        object.__setattr__(self, "form_names_ar", _freeze_str_mapping(self.form_names_ar))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, TafeelaSpec):
            return (
                self.key == other.key
                and self.pattern == other.pattern
                and self.ending_unit == other.ending_unit
                and self.allowed_zihafs == other.allowed_zihafs
            )
        return False

    def __hash__(self) -> int:
        return hash((self.key, self.pattern, self.ending_unit, self.allowed_zihafs))

    def apply_rule(self, rule: ProsodicRule) -> str | None:
        """Apply ``rule`` to this foot, enforcing exact classical structural preconditions."""
        if rule is SALIM or rule.kind == "salim":
            return self.pattern
        if self.legacy_cls is not None and rule.legacy_cls is not None:
            try:
                return rule.legacy_cls(self.legacy_cls()).modified_tafeela.pattern_str
            except AssertionError:
                return None
        return rule.apply(self.pattern)

    def resolve_form_name(self, rule: ProsodicRule) -> str:
        """Return the surface Arabic foot name after applying ``rule``."""
        if rule.key in self.form_names_ar:
            return self.form_names_ar[rule.key]
        if self.key in rule.form_names_ar:
            return rule.form_names_ar[self.key]
        if self.name_en in rule.form_names_ar:
            return rule.form_names_ar[self.name_en]
        lookup = TAFEELA_FORM_NAMES_AR.get((self.name_en, rule.key))
        if lookup is not None:
            return lookup
        return self.name_ar

    @classmethod
    def from_arabic(
        cls,
        key: str,
        vocalized: str,
        *,
        name_ar: str | None = None,
        name_en: str | None = None,
        allowed_zihafs: Sequence[ProsodicRule] = (),
        ending_unit: EndingUnitLiteral | None = None,
        form_names_ar: Mapping[str, str] | None = None,
        converter: Any = None,
    ) -> TafeelaSpec:
        """Construct a ``TafeelaSpec`` directly from a vocalized Arabic foot string."""
        if not vocalized or not vocalized.strip():
            raise InvalidMeterSpecError("TafeelaSpec.from_arabic requires non-empty vocalized Arabic text.")
        if converter is None:
            from ..core.phonetics import ArudiConverter

            converter = ArudiConverter()
        _arudi, pat = converter.prepare_text(vocalized.strip(), saturate=False)
        if not _RE_TAFEELA_PATTERN.match(pat):
            raise InvalidMeterSpecError(
                f"Vocalized foot {vocalized!r} produced invalid binary pattern {pat!r}."
            )
        inferred_unit: EndingUnitLiteral
        if ending_unit is not None:
            inferred_unit = ending_unit
        elif pat.endswith("110"):
            inferred_unit = "watad_majmu"
        elif pat.endswith("101"):
            inferred_unit = "watad_mafruq"
        elif pat.endswith("10"):
            inferred_unit = "sabab_khafif"
        else:
            inferred_unit = "other"

        return cls(
            key=key,
            name_ar=name_ar or vocalized.strip(),
            name_en=name_en or key,
            pattern=pat,
            allowed_zihafs=tuple(allowed_zihafs),
            ending_unit=inferred_unit,
            form_names_ar=form_names_ar or {},
        )

    @classmethod
    def from_tafeela_class(cls, tafeela_cls: type[Tafeela]) -> TafeelaSpec:
        """Convert a classical or custom ``Tafeela`` subclass into a ``TafeelaSpec``."""
        cached = _LEGACY_TAFEELA_TO_SPEC.get(tafeela_cls)
        if cached is not None:
            return cached
        fnames = {
            r_name: ar_name
            for (t_en, r_name), ar_name in TAFEELA_FORM_NAMES_AR.items()
            if t_en == tafeela_cls.name_en
        }
        unit_raw = tafeela_cls.ending_unit_default
        unit: EndingUnitLiteral = (
            unit_raw if unit_raw in _VALID_ENDING_UNITS else "other"  # type: ignore[assignment]
        )
        return cls(
            key=tafeela_cls.name_en.lower() or tafeela_cls.__name__.lower(),
            name_ar=tafeela_cls.name,
            name_en=tafeela_cls.name_en or tafeela_cls.__name__,
            pattern=tafeela_cls.base_pattern,
            allowed_zihafs=tuple(rule_from_legacy(z) for z in tafeela_cls.allowed_zehafs),
            ending_unit=unit,
            form_names_ar=fnames,
            legacy_cls=tafeela_cls,
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "key": self.key,
            "name_ar": self.name_ar,
            "name_en": self.name_en,
            "pattern": self.pattern,
            "ending_unit": self.ending_unit,
            "allowed_zihafs": [z.key for z in self.allowed_zihafs],
        }
        if self.form_names_ar:
            out["form_names_ar"] = dict(self.form_names_ar)
        return out

    @classmethod
    def from_dict(
        cls,
        data: Mapping[str, Any],
        *,
        known_rules: Mapping[str, ProsodicRule] | None = None,
    ) -> TafeelaSpec:
        key = str(data.get("key", "")).strip()
        if not key:
            raise InvalidMeterSpecError("Tafeela dictionary missing required field 'key'.")
        pattern = str(data.get("pattern", "")).strip()
        name_ar = str(data.get("name_ar", key))
        name_en = str(data.get("name_en", key))
        unit_raw = str(data.get("ending_unit", "other"))
        if unit_raw not in _VALID_ENDING_UNITS:
            raise InvalidMeterSpecError(f"Invalid ending_unit '{unit_raw}' for tafeela '{key}'.")
        unit: EndingUnitLiteral = unit_raw  # type: ignore[assignment]
        raw_zihafs = data.get("allowed_zihafs", ())
        zihafs = tuple(_resolve_rule(z, extra_rules=known_rules) for z in raw_zihafs)
        fnames_raw = data.get("form_names_ar")
        fnames: Mapping[str, str] = (
            {str(k): str(v) for k, v in fnames_raw.items()}
            if isinstance(fnames_raw, Mapping)
            else {}
        )
        return cls(
            key=key,
            name_ar=name_ar,
            name_en=name_en,
            pattern=pattern,
            allowed_zihafs=zihafs,
            ending_unit=unit,
            form_names_ar=fnames,
        )


def _build_classical_tafeela_spec(tafeela_cls: type[Tafeela]) -> TafeelaSpec:
    fnames = {
        r_name: ar_name
        for (t_en, r_name), ar_name in TAFEELA_FORM_NAMES_AR.items()
        if t_en == tafeela_cls.name_en
    }
    unit_raw = tafeela_cls.ending_unit_default
    unit: EndingUnitLiteral = unit_raw  # type: ignore[assignment]
    return TafeelaSpec(
        key=tafeela_cls.name_en.lower(),
        name_ar=tafeela_cls.name,
        name_en=tafeela_cls.name_en,
        pattern=tafeela_cls.base_pattern,
        allowed_zihafs=tuple(rule_from_legacy(z) for z in tafeela_cls.allowed_zehafs),
        ending_unit=unit,
        form_names_ar=fnames,
        legacy_cls=tafeela_cls,
    )


FAWLON = _build_classical_tafeela_spec(Fawlon)
FAELON = _build_classical_tafeela_spec(Faelon)
MAFAEELON = _build_classical_tafeela_spec(Mafaeelon)
MUSTAFELON = _build_classical_tafeela_spec(Mustafelon)
MUTAFAELON = _build_classical_tafeela_spec(Mutafaelon)
MAFAELATON = _build_classical_tafeela_spec(Mafaelaton)
MAFOOLATO = _build_classical_tafeela_spec(Mafoolato)
FAE_LATON = _build_classical_tafeela_spec(Fae_laton)
MUSTAFE_LON = _build_classical_tafeela_spec(Mustafe_lon)
FAELATON = _build_classical_tafeela_spec(Faelaton)

_CLASSICAL_TAFEELA_LIST: tuple[TafeelaSpec, ...] = (
    FAWLON,
    FAELON,
    MAFAEELON,
    MUSTAFELON,
    MUTAFAELON,
    MAFAELATON,
    MAFOOLATO,
    FAE_LATON,
    MUSTAFE_LON,
    FAELATON,
)

_LEGACY_TAFEELA_TO_SPEC: dict[type[Tafeela], TafeelaSpec] = {
    t.legacy_cls: t for t in _CLASSICAL_TAFEELA_LIST if t.legacy_cls is not None
}

_TAFEELAT_LOOKUP: dict[str, TafeelaSpec] = {}
for _t in _CLASSICAL_TAFEELA_LIST:
    _TAFEELAT_LOOKUP[_t.key] = _t
    _TAFEELAT_LOOKUP[_t.name_en] = _t
    _TAFEELAT_LOOKUP[_t.name_ar] = _t
_TAFEELAT_LOOKUP["مفعولاتُ"] = MAFOOLATO
_TAFEELAT_LOOKUP["فاعِ لاتن"] = FAE_LATON
_TAFEELAT_LOOKUP["مستفعِ لن"] = MUSTAFE_LON
_TAFEELAT_LOOKUP["فَعُولُنْ"] = FAWLON
_TAFEELAT_LOOKUP["فَاعِلُنْ"] = FAELON
_TAFEELAT_LOOKUP["مَفَاعِيلُنْ"] = MAFAEELON
_TAFEELAT_LOOKUP["مُسْتَفْعِلُنْ"] = MUSTAFELON
_TAFEELAT_LOOKUP["مُتَفَاعِلُنْ"] = MUTAFAELON
_TAFEELAT_LOOKUP["مُفَاعَلَتُنْ"] = MAFAELATON
_TAFEELAT_LOOKUP["مَفْعُولَاتُ"] = MAFOOLATO
_TAFEELAT_LOOKUP["فَاعِلَاتُنْ"] = FAELATON

CLASSICAL_TAFEELAT: Mapping[str, TafeelaSpec] = MappingProxyType(_TAFEELAT_LOOKUP)


def _resolve_tafeela(
    item: TafeelaSpec | type[Tafeela] | str,
    *,
    extra_tafeelat: Mapping[str, TafeelaSpec] | None = None,
) -> TafeelaSpec:
    if isinstance(item, TafeelaSpec):
        return item
    if isinstance(item, type) and issubclass(item, Tafeela):
        return TafeelaSpec.from_tafeela_class(item)
    if isinstance(item, str):
        s = item.strip()
        if extra_tafeelat and s in extra_tafeelat:
            return extra_tafeelat[s]
        if s in CLASSICAL_TAFEELAT:
            return CLASSICAL_TAFEELAT[s]
        if s.lower() in CLASSICAL_TAFEELAT:
            return CLASSICAL_TAFEELAT[s.lower()]
        raise InvalidMeterSpecError(f"Unknown tafeela '{item}'.")
    raise InvalidMeterSpecError(f"Unsupported tafeela reference: {item!r}.")


# ==========================================
# 4. FootSlotSpec
# ==========================================


@dataclass(frozen=True, slots=True)
class FootSlotSpec:
    """Specification of a single metric foot position within a hemistich."""

    tafeela: TafeelaSpec
    allowed_rules: tuple[ProsodicRule, ...] | None = None  # None => (SALIM, *tafeela.allowed_zihafs)
    disallowed_rules: tuple[ProsodicRule, ...] = ()
    extra_patterns: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.allowed_rules is not None:
            object.__setattr__(self, "allowed_rules", tuple(self.allowed_rules))
        object.__setattr__(self, "disallowed_rules", tuple(self.disallowed_rules))
        object.__setattr__(self, "extra_patterns", tuple(self.extra_patterns))
        for pat in self.extra_patterns:
            if not _RE_BINARY_PATTERN.match(pat):
                raise InvalidMeterSpecError(
                    f"FootSlotSpec extra_pattern must be binary [01]+, got {pat!r}."
                )

    def effective_rules(self) -> tuple[ProsodicRule, ...]:
        """Return ordered tuple of permissible rules for this slot."""
        base = (
            self.allowed_rules
            if self.allowed_rules is not None
            else (SALIM, *self.tafeela.allowed_zihafs)
        )
        banned_keys = {r.key for r in self.disallowed_rules}
        seen: set[str] = set()
        out: list[ProsodicRule] = []
        for r in base:
            if r.key in banned_keys or r.key in seen:
                continue
            seen.add(r.key)
            out.append(r)
        return tuple(out)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {"tafeela": self.tafeela.key}
        if self.allowed_rules is not None:
            out["allowed_rules"] = [r.key for r in self.allowed_rules]
        if self.disallowed_rules:
            out["disallowed_rules"] = [r.key for r in self.disallowed_rules]
        if self.extra_patterns:
            out["extra_patterns"] = list(self.extra_patterns)
        return out


def _coerce_slot(
    item: FootSlotSpec | TafeelaSpec | type[Tafeela] | str,
    *,
    extra_tafeelat: Mapping[str, TafeelaSpec] | None = None,
) -> FootSlotSpec:
    if isinstance(item, FootSlotSpec):
        return item
    return FootSlotSpec(tafeela=_resolve_tafeela(item, extra_tafeelat=extra_tafeelat))


# ==========================================
# 5. MeterSpec
# ==========================================


@dataclass(frozen=True, slots=True, eq=False)
class MeterSpec:
    """Immutable, validated formal specification of any poetic meter (classical, muhmal, free-verse, or custom)."""

    key: str
    name_ar: str
    name_en: str
    variation: str = "tam"
    sadr_feet: tuple[FootSlotSpec, ...] = ()
    ajuz_feet: tuple[FootSlotSpec, ...] | None = None
    single_shatr: bool = False
    arud_darb_rules: Mapping[ProsodicRule, tuple[ProsodicRule, ...]] | tuple[ProsodicRule, ...] = field(
        default_factory=lambda: MappingProxyType({SALIM: (SALIM,)})
    )
    tasri_pairs: tuple[tuple[ProsodicRule, ProsodicRule], ...] = ()
    extended_pairs: tuple[tuple[ProsodicRule, ProsodicRule], ...] = ()
    adjacent_constraints: tuple[AdjacentFootConstraint, ...] = ()
    repeat_range: tuple[int, int] | None = None
    tier: MeterTierLiteral = "custom"
    priority: int = 5
    allow_tasri: bool = True
    metadata: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    legacy_bahr_cls: type[Bahr] | None = None

    def __post_init__(self) -> None:
        if not self.key or not self.key.strip():
            raise InvalidMeterSpecError("MeterSpec.key must be a non-empty string.")
        if self.tier not in _VALID_TIERS:
            raise InvalidMeterSpecError(
                f"Invalid MeterSpec.tier '{self.tier}'; expected one of {sorted(_VALID_TIERS)}."
            )
        if not self.sadr_feet:
            raise InvalidMeterSpecError(f"MeterSpec '{self.key}' must define at least one foot in sadr_feet.")

        coerced_sadr = tuple(_coerce_slot(f) for f in self.sadr_feet)
        object.__setattr__(self, "sadr_feet", coerced_sadr)

        if self.ajuz_feet is not None:
            if self.single_shatr:
                raise InvalidMeterSpecError(
                    f"MeterSpec '{self.key}' has single_shatr=True and cannot also specify ajuz_feet."
                )
            if not self.ajuz_feet:
                raise InvalidMeterSpecError(f"MeterSpec '{self.key}' ajuz_feet cannot be empty.")
            object.__setattr__(self, "ajuz_feet", tuple(_coerce_slot(f) for f in self.ajuz_feet))

        if self.repeat_range is not None:
            lo, hi = self.repeat_range
            if lo < 1 or hi < lo:
                raise InvalidMeterSpecError(
                    f"MeterSpec '{self.key}' repeat_range must satisfy 1 <= min <= max, got {self.repeat_range}."
                )
            if len(coerced_sadr) not in (1, 2):
                raise InvalidMeterSpecError(
                    f"MeterSpec '{self.key}' with repeat_range must have 1 (or 2 with ending) foot template."
                )

        # Normalize arud_darb_rules into immutable form
        if isinstance(self.arud_darb_rules, Mapping):
            frozen_ad: dict[ProsodicRule, tuple[ProsodicRule, ...]] = {
                k: tuple(v) for k, v in self.arud_darb_rules.items()
            }
            if not frozen_ad:
                raise InvalidMeterSpecError(f"MeterSpec '{self.key}' arud_darb_rules cannot be empty.")
            object.__setattr__(self, "arud_darb_rules", MappingProxyType(frozen_ad))
        else:
            rule_seq = tuple(self.arud_darb_rules)
            if not rule_seq:
                raise InvalidMeterSpecError(f"MeterSpec '{self.key}' arud_darb_rules cannot be empty.")
            object.__setattr__(self, "arud_darb_rules", rule_seq)

        object.__setattr__(self, "tasri_pairs", tuple(self.tasri_pairs))
        object.__setattr__(self, "extended_pairs", tuple(self.extended_pairs))
        object.__setattr__(self, "adjacent_constraints", tuple(self.adjacent_constraints))
        object.__setattr__(self, "metadata", _freeze_mapping(self.metadata))

        # Validate reachability: every Hashw slot and Arud/Darb slot must produce >= 1 pattern
        last_sadr_tafeela = coerced_sadr[-1].tafeela
        for idx, slot in enumerate(coerced_sadr[:-1]):
            if not slot.extra_patterns and not any(
                slot.tafeela.apply_rule(r) is not None for r in slot.effective_rules()
            ):
                raise InvalidMeterSpecError(
                    f"MeterSpec '{self.key}' Sadr Hashw slot {idx} ({slot.tafeela.key}) produces zero valid patterns."
                )

        arud_rules = (
            tuple(self.arud_darb_rules.keys())
            if isinstance(self.arud_darb_rules, Mapping)
            else self.arud_darb_rules
        )
        if not any(last_sadr_tafeela.apply_rule(r) is not None for r in arud_rules):
            raise InvalidMeterSpecError(
                f"MeterSpec '{self.key}' Arud rules produce zero valid patterns on '{last_sadr_tafeela.key}'."
            )

        if not self.single_shatr:
            eff_ajuz = self.effective_ajuz_feet
            last_ajuz_tafeela = eff_ajuz[-1].tafeela
            if isinstance(self.arud_darb_rules, Mapping):
                darb_rules = tuple(d for ds in self.arud_darb_rules.values() for d in ds)
            else:
                darb_rules = self.arud_darb_rules
            if not any(last_ajuz_tafeela.apply_rule(r) is not None for r in darb_rules):
                raise InvalidMeterSpecError(
                    f"MeterSpec '{self.key}' Darb rules produce zero valid patterns on '{last_ajuz_tafeela.key}'."
                )

    def __eq__(self, other: object) -> bool:
        if isinstance(other, MeterSpec):
            return (
                self.key == other.key
                and self.variation == other.variation
                and self.tier == other.tier
                and self.sadr_feet == other.sadr_feet
                and self.ajuz_feet == other.ajuz_feet
                and self.single_shatr == other.single_shatr
                and self.repeat_range == other.repeat_range
            )
        return False

    def __hash__(self) -> int:
        return hash((self.key, self.variation, self.tier, self.sadr_feet, self.ajuz_feet, self.repeat_range))

    @property
    def effective_ajuz_feet(self) -> tuple[FootSlotSpec, ...]:
        """Ajuz foot slots (mirrors ``sadr_feet`` when ``ajuz_feet`` is ``None``)."""
        return self.sadr_feet if self.ajuz_feet is None else self.ajuz_feet

    @classmethod
    def from_tafeelat(
        cls,
        key: str,
        name_ar: str,
        name_en: str,
        feet: Sequence[FootSlotSpec | TafeelaSpec | type[Tafeela] | str],
        *,
        ajuz_feet: Sequence[FootSlotSpec | TafeelaSpec | type[Tafeela] | str] | None = None,
        arud_darb: Mapping[ProsodicRule | str, Sequence[ProsodicRule | str]]
        | Sequence[ProsodicRule | str]
        | None = None,
        tasri_pairs: Sequence[tuple[ProsodicRule | str, ProsodicRule | str]] = (),
        extended_pairs: Sequence[tuple[ProsodicRule | str, ProsodicRule | str]] = (),
        adjacent_constraints: Sequence[AdjacentFootConstraint] = (),
        single_shatr: bool = False,
        variation: str = "custom",
        tier: MeterTierLiteral = "custom",
        priority: int = 5,
        allow_tasri: bool = True,
        metadata: Mapping[str, Any] | None = None,
    ) -> MeterSpec:
        """Declarative constructor accepting Arabic names, keys, ``TafeelaSpec``, or legacy ``Tafeela`` classes."""
        sadr_slots = tuple(_coerce_slot(f) for f in feet)
        ajuz_slots = tuple(_coerce_slot(f) for f in ajuz_feet) if ajuz_feet is not None else None

        if arud_darb is None:
            resolved_ad: Mapping[ProsodicRule, tuple[ProsodicRule, ...]] | tuple[ProsodicRule, ...] = (
                (SALIM,) if single_shatr else {SALIM: (SALIM,)}
            )
        elif isinstance(arud_darb, Mapping):
            resolved_ad = {
                _resolve_rule(a): tuple(_resolve_rule(d) for d in ds)
                for a, ds in arud_darb.items()
            }
        else:
            resolved_ad = tuple(_resolve_rule(r) for r in arud_darb)

        resolved_tasri = tuple((_resolve_rule(a), _resolve_rule(d)) for a, d in tasri_pairs)
        resolved_ext = tuple((_resolve_rule(a), _resolve_rule(d)) for a, d in extended_pairs)

        return cls(
            key=key,
            name_ar=name_ar,
            name_en=name_en,
            variation=variation,
            sadr_feet=sadr_slots,
            ajuz_feet=ajuz_slots,
            single_shatr=single_shatr,
            arud_darb_rules=resolved_ad,
            tasri_pairs=resolved_tasri,
            extended_pairs=resolved_ext,
            adjacent_constraints=tuple(adjacent_constraints),
            tier=tier,
            priority=priority,
            allow_tasri=allow_tasri,
            metadata=metadata or {},
        )

    @classmethod
    def from_patterns(
        cls,
        key: str,
        name_ar: str,
        name_en: str,
        sadr: Sequence[str],
        *,
        ajuz: Sequence[str] | None = None,
        single_shatr: bool = False,
        variation: str = "custom",
        tier: MeterTierLiteral = "custom",
        priority: int = 5,
        metadata: Mapping[str, Any] | None = None,
    ) -> MeterSpec:
        """Create a meter directly from literal binary pattern sequences (great for Muwashshah / custom rhythms)."""
        if not sadr:
            raise InvalidMeterSpecError(f"MeterSpec.from_patterns '{key}' requires non-empty sadr patterns.")

        def _pat_to_slot(idx: int, pat: str, side: str) -> FootSlotSpec:
            t_spec = TafeelaSpec(
                key=f"{key}_{side}_{idx}",
                name_ar=pat,
                name_en=f"Foot{idx + 1}",
                pattern=pat,
            )
            return FootSlotSpec(tafeela=t_spec, allowed_rules=(SALIM,))

        sadr_slots = tuple(_pat_to_slot(i, p, "sadr") for i, p in enumerate(sadr))
        ajuz_slots = (
            tuple(_pat_to_slot(i, p, "ajuz") for i, p in enumerate(ajuz))
            if ajuz is not None
            else None
        )
        ad: Mapping[ProsodicRule, tuple[ProsodicRule, ...]] | tuple[ProsodicRule, ...] = (
            (SALIM,) if single_shatr else {SALIM: (SALIM,)}
        )
        return cls(
            key=key,
            name_ar=name_ar,
            name_en=name_en,
            variation=variation,
            sadr_feet=sadr_slots,
            ajuz_feet=ajuz_slots,
            single_shatr=single_shatr,
            arud_darb_rules=ad,
            tier=tier,
            priority=priority,
            allow_tasri=False,
            metadata=metadata or {},
        )

    @classmethod
    def free_verse(
        cls,
        key: str,
        name_ar: str,
        name_en: str,
        foot: FootSlotSpec | TafeelaSpec | type[Tafeela] | str,
        *,
        min_feet: int = 1,
        max_feet: int = 10,
        hashw_rules: Sequence[ProsodicRule | str] | None = None,
        ending_rules: Sequence[ProsodicRule | str] | None = None,
        variation: str = "tafeela",
        tier: MeterTierLiteral = "custom",
        priority: int = 5,
        metadata: Mapping[str, Any] | None = None,
    ) -> MeterSpec:
        """Create a modern Arabic free-verse (شعر التفعيلة) meter repeating ``foot`` ``min_feet..max_feet`` times."""
        base_slot = _coerce_slot(foot)
        base_tafeela = base_slot.tafeela
        h_rules = (
            tuple(_resolve_rule(r) for r in hashw_rules)
            if hashw_rules is not None
            else base_slot.allowed_rules
        )
        e_rules = (
            tuple(_resolve_rule(r) for r in ending_rules)
            if ending_rules is not None
            else (SALIM, *base_tafeela.allowed_zihafs)
        )
        repeat_slot = FootSlotSpec(
            tafeela=base_tafeela,
            allowed_rules=h_rules,
            disallowed_rules=base_slot.disallowed_rules,
            extra_patterns=base_slot.extra_patterns,
        )
        return cls(
            key=key,
            name_ar=name_ar,
            name_en=name_en,
            variation=variation,
            sadr_feet=(repeat_slot,),
            ajuz_feet=None,
            single_shatr=True,
            arud_darb_rules=e_rules,
            repeat_range=(min_feet, max_feet),
            tier=tier,
            priority=priority,
            allow_tasri=False,
            metadata=metadata or {},
        )

    @classmethod
    def from_bahr_class(
        cls,
        bahr_cls: type[Bahr],
        *,
        tier: MeterTierLiteral = "classical",
        priority: int | None = None,
    ) -> MeterSpec:
        """Losslessly convert any legacy or classical ``Bahr`` subclass into a ``MeterSpec``."""
        if not bahr_cls.tafeelat:
            raise InvalidMeterSpecError(f"Bahr class '{bahr_cls.__name__}' defines no tafeelat.")

        def _build_side_slots(shatr_idx: int) -> tuple[FootSlotSpec, ...]:
            slots: list[FootSlotSpec] = []
            for i, t_cls in enumerate(bahr_cls.tafeelat):
                t_spec = TafeelaSpec.from_tafeela_class(t_cls)
                if i < len(bahr_cls.tafeelat) - 1:
                    extra_cls_list: list[type[BaseEllahZehaf]] = []
                    if shatr_idx in bahr_cls.extra_hashw_zehafs:
                        et = bahr_cls.extra_hashw_zehafs[shatr_idx]
                        if i < len(et):
                            extra_cls_list = et[i]
                    disallowed_cls_list: list[type[BaseEllahZehaf]] = []
                    if shatr_idx in bahr_cls.disallowed_zehafs_for_hashw:
                        dt = bahr_cls.disallowed_zehafs_for_hashw[shatr_idx]
                        if i < len(dt):
                            disallowed_cls_list = dt[i]

                    allowed = (
                        SALIM,
                        *t_spec.allowed_zihafs,
                        *(rule_from_legacy(z) for z in extra_cls_list),
                    )
                    disallowed = tuple(rule_from_legacy(z) for z in disallowed_cls_list)
                    slots.append(
                        FootSlotSpec(
                            tafeela=t_spec,
                            allowed_rules=allowed,
                            disallowed_rules=disallowed,
                        )
                    )
                else:
                    slots.append(FootSlotSpec(tafeela=t_spec))
            return tuple(slots)

        sadr_slots = _build_side_slots(0)
        ajuz_slots = None if bahr_cls.only_one_shatr else _build_side_slots(1)

        if bahr_cls.only_one_shatr:
            # Preserve deterministic order even when legacy map is a set
            raw_endings = sorted(bahr_cls.arod_dharbs_map, key=lambda c: c.__name__)
            arud_darb: Mapping[ProsodicRule, tuple[ProsodicRule, ...]] | tuple[ProsodicRule, ...] = tuple(
                rule_from_legacy(z) for z in raw_endings
            )
        elif isinstance(bahr_cls.arod_dharbs_map, dict):
            arud_darb = {
                rule_from_legacy(a_cls): tuple(rule_from_legacy(d_cls) for d_cls in d_tuple)
                for a_cls, d_tuple in bahr_cls.arod_dharbs_map.items()
            }
        else:
            raw_endings = sorted(bahr_cls.arod_dharbs_map, key=lambda c: c.__name__)
            arud_darb = tuple(rule_from_legacy(z) for z in raw_endings)

        tasri = tuple((rule_from_legacy(a), rule_from_legacy(d)) for a, d in bahr_cls.tasri_pairs)
        extended = tuple((rule_from_legacy(a), rule_from_legacy(d)) for a, d in bahr_cls.extended_pairs)
        eff_priority = METER_PRIORITY.get(bahr_cls.key, 5) if priority is None else priority

        return cls(
            key=bahr_cls.key,
            name_ar=bahr_cls.name_ar,
            name_en=bahr_cls.name_en,
            variation=bahr_cls.bahr_type,
            sadr_feet=sadr_slots,
            ajuz_feet=ajuz_slots,
            single_shatr=bahr_cls.only_one_shatr,
            arud_darb_rules=arud_darb,
            tasri_pairs=tasri,
            extended_pairs=extended,
            adjacent_constraints=bahr_cls.adjacent_constraints,
            tier=tier,
            priority=eff_priority,
            allow_tasri=bool(tasri),
            legacy_bahr_cls=bahr_cls,
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize this ``MeterSpec`` to a JSON/TOML-compatible dictionary."""
        custom_tafeelat: dict[str, dict[str, Any]] = {}
        custom_rules: dict[str, dict[str, Any]] = {}

        def _collect_rule(r: ProsodicRule) -> None:
            if r.key in CLASSICAL_RULES or r.key in custom_rules:
                return
            for sub in r.sub_rules:
                _collect_rule(sub)
            custom_rules[r.key] = r.to_dict()

        def _collect_slot(slot: FootSlotSpec) -> None:
            t = slot.tafeela
            if t.key not in CLASSICAL_TAFEELAT and t.key not in custom_tafeelat:
                custom_tafeelat[t.key] = t.to_dict()
                for z in t.allowed_zihafs:
                    _collect_rule(z)
            if slot.allowed_rules is not None:
                for r in slot.allowed_rules:
                    _collect_rule(r)
            for r in slot.disallowed_rules:
                _collect_rule(r)

        for slot in self.sadr_feet:
            _collect_slot(slot)
        if self.ajuz_feet is not None:
            for slot in self.ajuz_feet:
                _collect_slot(slot)

        arud_darb_out: dict[str, list[str]] | list[str]
        if isinstance(self.arud_darb_rules, Mapping):
            arud_darb_out = {}
            for a_rule, d_rules in self.arud_darb_rules.items():
                _collect_rule(a_rule)
                for dr in d_rules:
                    _collect_rule(dr)
                arud_darb_out[a_rule.key] = [dr.key for dr in d_rules]
        else:
            for r in self.arud_darb_rules:
                _collect_rule(r)
            arud_darb_out = [r.key for r in self.arud_darb_rules]

        for a_r, d_r in (*self.tasri_pairs, *self.extended_pairs):
            _collect_rule(a_r)
            _collect_rule(d_r)

        out: dict[str, Any] = {
            "key": self.key,
            "name_ar": self.name_ar,
            "name_en": self.name_en,
            "variation": self.variation,
            "tier": self.tier,
            "priority": self.priority,
            "single_shatr": self.single_shatr,
            "allow_tasri": self.allow_tasri,
            "sadr_feet": [s.to_dict() for s in self.sadr_feet],
            "arud_darb_rules": arud_darb_out,
        }
        if self.ajuz_feet is not None:
            out["ajuz_feet"] = [s.to_dict() for s in self.ajuz_feet]
        if self.repeat_range is not None:
            out["repeat_range"] = [self.repeat_range[0], self.repeat_range[1]]
        if self.tasri_pairs:
            out["tasri_pairs"] = [[a.key, d.key] for a, d in self.tasri_pairs]
        if self.extended_pairs:
            out["extended_pairs"] = [[a.key, d.key] for a, d in self.extended_pairs]
        if self.adjacent_constraints:
            out["adjacent_constraints"] = [
                {
                    "left_rule": c.left_rule,
                    "right_rule": c.right_rule,
                    "slot_index": c.slot_index,
                    "penalty": c.penalty,
                    "forbidden": c.forbidden,
                    "name_ar": c.name_ar,
                }
                for c in self.adjacent_constraints
            ]
        if custom_rules:
            out["custom_rules"] = list(custom_rules.values())
        if custom_tafeelat:
            out["custom_tafeelat"] = list(custom_tafeelat.values())
        if self.metadata:
            out["metadata"] = dict(self.metadata)
        return out

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeterSpec:
        """Deserialize a ``MeterSpec`` from a plain dictionary (JSON or TOML)."""
        if not isinstance(data, Mapping):
            raise InvalidMeterSpecError("MeterSpec.from_dict expects a mapping.")
        key = str(data.get("key", "")).strip()
        if not key:
            raise InvalidMeterSpecError("MeterSpec dictionary missing required field 'key'.")

        # Multi-pass topological resolution so composed custom rules work in any JSON/TOML order
        extra_rules: dict[str, ProsodicRule] = {}
        pending_rules: list[Any] = list(data.get("custom_rules", ()))
        while pending_rules:
            next_pending: list[Any] = []
            progressed = False
            last_error: InvalidMeterSpecError | None = None
            for r_raw in pending_rules:
                try:
                    rule_obj = ProsodicRule.from_dict(r_raw, known_rules=extra_rules)
                except InvalidMeterSpecError as exc:
                    next_pending.append(r_raw)
                    last_error = exc
                else:
                    extra_rules[rule_obj.key] = rule_obj
                    progressed = True
            if not progressed:
                assert last_error is not None
                raise last_error
            pending_rules = next_pending

        extra_tafeelat: dict[str, TafeelaSpec] = {}
        for t_raw in data.get("custom_tafeelat", ()):
            t_obj = TafeelaSpec.from_dict(t_raw, known_rules=extra_rules)
            extra_tafeelat[t_obj.key] = t_obj
            extra_tafeelat[t_obj.name_ar] = t_obj

        def _parse_slot(item: Any) -> FootSlotSpec:
            if isinstance(item, str):
                return FootSlotSpec(tafeela=_resolve_tafeela(item, extra_tafeelat=extra_tafeelat))
            if isinstance(item, Mapping):
                t_ref = item.get("tafeela")
                if not isinstance(t_ref, str):
                    raise InvalidMeterSpecError(f"Foot slot in '{key}' must specify 'tafeela' string.")
                t_spec = _resolve_tafeela(t_ref, extra_tafeelat=extra_tafeelat)
                allowed_raw = item.get("allowed_rules")
                allowed = (
                    tuple(_resolve_rule(r, extra_rules=extra_rules) for r in allowed_raw)
                    if allowed_raw is not None
                    else None
                )
                disallowed = tuple(
                    _resolve_rule(r, extra_rules=extra_rules)
                    for r in item.get("disallowed_rules", ())
                )
                extras = tuple(str(p) for p in item.get("extra_patterns", ()))
                return FootSlotSpec(
                    tafeela=t_spec,
                    allowed_rules=allowed,
                    disallowed_rules=disallowed,
                    extra_patterns=extras,
                )
            raise InvalidMeterSpecError(f"Unsupported foot slot entry in '{key}': {item!r}.")

        # Support shorthand `feet` or explicit `sadr_feet`
        raw_sadr = data.get("sadr_feet", data.get("feet"))
        if not raw_sadr or not isinstance(raw_sadr, Sequence) or isinstance(raw_sadr, (str, bytes)):
            raise InvalidMeterSpecError(f"MeterSpec '{key}' requires non-empty 'sadr_feet' (or 'feet').")
        sadr_slots = tuple(_parse_slot(s) for s in raw_sadr)

        raw_ajuz = data.get("ajuz_feet")
        ajuz_slots: tuple[FootSlotSpec, ...] | None = None
        if raw_ajuz is not None:
            if not isinstance(raw_ajuz, Sequence) or isinstance(raw_ajuz, (str, bytes)):
                raise InvalidMeterSpecError(f"MeterSpec '{key}' ajuz_feet must be a list.")
            ajuz_slots = tuple(_parse_slot(s) for s in raw_ajuz)

        single_shatr = bool(data.get("single_shatr", False))
        raw_ad = data.get("arud_darb_rules", data.get("arud_darb"))
        ad_rules: Mapping[ProsodicRule, tuple[ProsodicRule, ...]] | tuple[ProsodicRule, ...]
        if raw_ad is None:
            ad_rules = (SALIM,) if single_shatr else {SALIM: (SALIM,)}
        elif isinstance(raw_ad, Mapping):
            ad_rules = {
                _resolve_rule(a, extra_rules=extra_rules): tuple(
                    _resolve_rule(d, extra_rules=extra_rules) for d in ds
                )
                for a, ds in raw_ad.items()
            }
        elif isinstance(raw_ad, Sequence) and not isinstance(raw_ad, (str, bytes)):
            ad_rules = tuple(_resolve_rule(r, extra_rules=extra_rules) for r in raw_ad)
        else:
            raise InvalidMeterSpecError(f"Invalid arud_darb_rules in '{key}': {raw_ad!r}.")

        tasri_pairs = tuple(
            (_resolve_rule(pair[0], extra_rules=extra_rules), _resolve_rule(pair[1], extra_rules=extra_rules))
            for pair in data.get("tasri_pairs", ())
        )
        extended_pairs = tuple(
            (_resolve_rule(pair[0], extra_rules=extra_rules), _resolve_rule(pair[1], extra_rules=extra_rules))
            for pair in data.get("extended_pairs", ())
        )

        constraints: list[AdjacentFootConstraint] = []
        for c_raw in data.get("adjacent_constraints", ()):
            constraints.append(
                AdjacentFootConstraint(
                    left_rule=str(c_raw["left_rule"]),
                    right_rule=str(c_raw["right_rule"]),
                    slot_index=int(c_raw["slot_index"]) if c_raw.get("slot_index") is not None else None,
                    penalty=int(c_raw.get("penalty", 4)),
                    forbidden=bool(c_raw.get("forbidden", False)),
                    name_ar=str(c_raw.get("name_ar", "")),
                )
            )

        raw_rr = data.get("repeat_range")
        repeat_range: tuple[int, int] | None = None
        if raw_rr is not None:
            if not isinstance(raw_rr, Sequence) or len(raw_rr) != 2:
                raise InvalidMeterSpecError(f"repeat_range in '{key}' must be a 2-element list [min, max].")
            repeat_range = (int(raw_rr[0]), int(raw_rr[1]))

        tier_raw = str(data.get("tier", "custom"))
        if tier_raw not in _VALID_TIERS:
            raise InvalidMeterSpecError(f"Invalid tier '{tier_raw}' in '{key}'.")
        tier: MeterTierLiteral = tier_raw  # type: ignore[assignment]

        meta = data.get("metadata")
        return cls(
            key=key,
            name_ar=str(data.get("name_ar", key)),
            name_en=str(data.get("name_en", key)),
            variation=str(data.get("variation", "custom")),
            sadr_feet=sadr_slots,
            ajuz_feet=ajuz_slots,
            single_shatr=single_shatr,
            arud_darb_rules=ad_rules,
            tasri_pairs=tasri_pairs,
            extended_pairs=extended_pairs,
            adjacent_constraints=tuple(constraints),
            repeat_range=repeat_range,
            tier=tier,
            priority=int(data.get("priority", 5)),
            allow_tasri=bool(data.get("allow_tasri", True)),
            metadata=meta if isinstance(meta, Mapping) else {},
        )

    @classmethod
    def from_json(cls, source: str | Path) -> MeterSpec:
        """Load a single ``MeterSpec`` from a JSON file path or raw JSON string."""
        raw = source.read_text(encoding="utf-8") if isinstance(source, Path) else source
        if isinstance(source, str) and not source.lstrip().startswith("{"):
            path = Path(source)
            if path.is_file():
                raw = path.read_text(encoding="utf-8")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise InvalidMeterSpecError(f"Invalid JSON for MeterSpec: {exc}") from exc
        if not isinstance(data, Mapping):
            raise InvalidMeterSpecError("MeterSpec JSON root must be an object.")
        return cls.from_dict(data)

    @classmethod
    def from_toml(cls, source: str | Path) -> MeterSpec:
        """Load a single ``MeterSpec`` from a TOML file path or raw TOML string."""
        raw = source.read_text(encoding="utf-8") if isinstance(source, Path) else source
        if isinstance(source, str) and "\n" not in source and "=" not in source:
            path = Path(source)
            if path.is_file():
                raw = path.read_text(encoding="utf-8")
        try:
            data = tomllib.loads(raw)
        except tomllib.TOMLDecodeError as exc:
            raise InvalidMeterSpecError(f"Invalid TOML for MeterSpec: {exc}") from exc
        return cls.from_dict(data)


# ==========================================
# 6. Fluent MeterBuilder
# ==========================================


class MeterBuilder:
    """Fluent, validated builder for constructing custom ``MeterSpec`` instances step by step."""

    def __init__(self, key: str, name_ar: str, name_en: str = "") -> None:
        self._key = key
        self._name_ar = name_ar
        self._name_en = name_en or key
        self._variation: str = "custom"
        self._tier: MeterTierLiteral = "custom"
        self._priority: int = 5
        self._single_shatr: bool = False
        self._allow_tasri: bool = True
        self._sadr_feet: list[FootSlotSpec] = []
        self._ajuz_feet: list[FootSlotSpec] = []
        self._arud_darb: dict[ProsodicRule, list[ProsodicRule]] = {}
        self._single_endings: list[ProsodicRule] = []
        self._tasri_pairs: list[tuple[ProsodicRule, ProsodicRule]] = []
        self._extended_pairs: list[tuple[ProsodicRule, ProsodicRule]] = []
        self._constraints: list[AdjacentFootConstraint] = []
        self._repeat_range: tuple[int, int] | None = None
        self._metadata: dict[str, Any] = {}

    def variation(self, variation: str) -> MeterBuilder:
        self._variation = variation
        return self

    def tier(self, tier: MeterTierLiteral) -> MeterBuilder:
        self._tier = tier
        return self

    def priority(self, priority: int) -> MeterBuilder:
        self._priority = priority
        return self

    def single_shatr(self, value: bool = True) -> MeterBuilder:
        self._single_shatr = value
        return self

    def allow_tasri(self, value: bool = True) -> MeterBuilder:
        self._allow_tasri = value
        return self

    def add_foot(
        self,
        foot: FootSlotSpec | TafeelaSpec | type[Tafeela] | str,
        *,
        allowed: Sequence[ProsodicRule | type[BaseEllahZehaf] | str] | None = None,
        disallowed: Sequence[ProsodicRule | type[BaseEllahZehaf] | str] = (),
        extra_patterns: Sequence[str] = (),
    ) -> MeterBuilder:
        """Append a foot slot to Sadr (and mirrored to Ajuz unless ``add_ajuz_foot`` is used)."""
        base = _coerce_slot(foot)
        slot = FootSlotSpec(
            tafeela=base.tafeela,
            allowed_rules=tuple(_resolve_rule(r) for r in allowed) if allowed is not None else base.allowed_rules,
            disallowed_rules=tuple(_resolve_rule(r) for r in disallowed) or base.disallowed_rules,
            extra_patterns=tuple(extra_patterns) or base.extra_patterns,
        )
        self._sadr_feet.append(slot)
        return self

    def add_ajuz_foot(
        self,
        foot: FootSlotSpec | TafeelaSpec | type[Tafeela] | str,
        *,
        allowed: Sequence[ProsodicRule | type[BaseEllahZehaf] | str] | None = None,
        disallowed: Sequence[ProsodicRule | type[BaseEllahZehaf] | str] = (),
        extra_patterns: Sequence[str] = (),
    ) -> MeterBuilder:
        """Append an explicit foot slot to Ajuz for asymmetric meters (e.g. Muwashshah)."""
        base = _coerce_slot(foot)
        slot = FootSlotSpec(
            tafeela=base.tafeela,
            allowed_rules=tuple(_resolve_rule(r) for r in allowed) if allowed is not None else base.allowed_rules,
            disallowed_rules=tuple(_resolve_rule(r) for r in disallowed) or base.disallowed_rules,
            extra_patterns=tuple(extra_patterns) or base.extra_patterns,
        )
        self._ajuz_feet.append(slot)
        return self

    def arud_darb(
        self,
        arud: ProsodicRule | type[BaseEllahZehaf] | str,
        darbs: Sequence[ProsodicRule | type[BaseEllahZehaf] | str],
    ) -> MeterBuilder:
        """Register a valid Arud -> Darbs pairing."""
        a_rule = _resolve_rule(arud)
        d_list = self._arud_darb.setdefault(a_rule, [])
        for d in darbs:
            d_rule = _resolve_rule(d)
            if d_rule not in d_list:
                d_list.append(d_rule)
        return self

    def ending_rules(
        self,
        *rules: ProsodicRule | type[BaseEllahZehaf] | str,
    ) -> MeterBuilder:
        """Register valid ending rules for a ``single_shatr`` or free-verse meter."""
        for r in rules:
            resolved = _resolve_rule(r)
            if resolved not in self._single_endings:
                self._single_endings.append(resolved)
        return self

    def tasri(
        self,
        arud: ProsodicRule | type[BaseEllahZehaf] | str,
        darb: ProsodicRule | type[BaseEllahZehaf] | str,
    ) -> MeterBuilder:
        """Register a valid Tasri' (التصريع) pairing."""
        self._tasri_pairs.append((_resolve_rule(arud), _resolve_rule(darb)))
        return self

    def extended_pair(
        self,
        arud: ProsodicRule | type[BaseEllahZehaf] | str,
        darb: ProsodicRule | type[BaseEllahZehaf] | str,
    ) -> MeterBuilder:
        """Register an extended (lower-preference) Arud-Darb pairing."""
        self._extended_pairs.append((_resolve_rule(arud), _resolve_rule(darb)))
        return self

    def constraint(self, constraint: AdjacentFootConstraint) -> MeterBuilder:
        """Add an adjacent-foot prosodic constraint (e.g. Mu'aqabah or I'timad)."""
        self._constraints.append(constraint)
        return self

    def repeat(self, min_feet: int, max_feet: int) -> MeterBuilder:
        """Configure variable-length repetition (شعر التفعيلة)."""
        self._repeat_range = (min_feet, max_feet)
        self._single_shatr = True
        if self._variation == "custom":
            self._variation = "tafeela"
        return self

    def metadata(self, **kwargs: Any) -> MeterBuilder:
        self._metadata.update(kwargs)
        return self

    def build(self) -> MeterSpec:
        """Validate and return the immutable ``MeterSpec``."""
        ad: Mapping[ProsodicRule, tuple[ProsodicRule, ...]] | tuple[ProsodicRule, ...]
        if self._single_shatr:
            ad = tuple(self._single_endings) if self._single_endings else (SALIM,)
        elif self._arud_darb:
            ad = {a: tuple(ds) for a, ds in self._arud_darb.items()}
        else:
            ad = {SALIM: (SALIM,)}

        return MeterSpec(
            key=self._key,
            name_ar=self._name_ar,
            name_en=self._name_en,
            variation=self._variation,
            sadr_feet=tuple(self._sadr_feet),
            ajuz_feet=tuple(self._ajuz_feet) if self._ajuz_feet else None,
            single_shatr=self._single_shatr,
            arud_darb_rules=ad,
            tasri_pairs=tuple(self._tasri_pairs),
            extended_pairs=tuple(self._extended_pairs),
            adjacent_constraints=tuple(self._constraints),
            repeat_range=self._repeat_range,
            tier=self._tier,
            priority=self._priority,
            allow_tasri=self._allow_tasri,
            metadata=self._metadata,
        )

"""
Immutable, Persistent Meter Registry for PyArud.

Provides scoped meter management with lazy compilation and zero global mutation:
- ``MeterRegistry.classical()``: All 16 classical Farahidian meters (29 sub-meters).
- ``MeterRegistry.classical_with_muhmal()``: Classical + all 6 Muhmal circle meters.
- ``MeterRegistry.empty()`` / ``MeterRegistry.from_specs(...)``: Custom-only registries.
- ``MeterRegistry.from_json(...)`` / ``MeterRegistry.from_toml(...)``: File/string loading.
- ``registry.with_meters(...)`` / ``registry.without_meters(...)``: Persistent copy-on-write
  updates that share compiled grammars for untouched meters.
"""

from __future__ import annotations

import json
import tomllib
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

from ..exceptions import InvalidMeterSpecError, MeterNotFoundError
from .bahr import Bahr
from .engine import (
    _CLASSICAL_BAHR_CLASSES,
    DeterministicProsodyEngine,
    MeterGrammar,
    build_grammar_from_spec,
)
from .muhmal import MUHMAL_METERS
from .specs import MeterSpec


def _coerce_spec(item: MeterSpec | type[Bahr]) -> MeterSpec:
    if isinstance(item, MeterSpec):
        return item
    if isinstance(item, type) and issubclass(item, Bahr):
        return MeterSpec.from_bahr_class(item, tier="custom")
    raise InvalidMeterSpecError(
        f"Expected MeterSpec or Bahr subclass, got {type(item).__name__}."
    )


class MeterRegistry:
    """Immutable, lazily compiled collection of ``MeterSpec`` definitions."""

    __slots__ = ("_specs", "_compiled_cache", "_keys_tuple")

    def __init__(
        self,
        specs: Sequence[MeterSpec] = (),
        *,
        _compiled_cache: dict[tuple[str, str, str], MeterGrammar] | None = None,
    ) -> None:
        self._specs: tuple[MeterSpec, ...] = tuple(specs)
        # Share already-compiled grammars across derived registries (cache is strictly pure/derived)
        self._compiled_cache: dict[tuple[str, str, str], MeterGrammar] = (
            dict(_compiled_cache) if _compiled_cache else {}
        )
        seen: set[str] = set()
        ordered_keys: list[str] = []
        for s in self._specs:
            if s.key not in seen:
                seen.add(s.key)
                ordered_keys.append(s.key)
        self._keys_tuple: tuple[str, ...] = tuple(ordered_keys)

    @staticmethod
    def _cache_key(spec: MeterSpec) -> tuple[str, str, str]:
        return (spec.key, spec.variation, spec.tier)

    def _compile_spec(self, spec: MeterSpec) -> MeterGrammar:
        ck = self._cache_key(spec)
        grammar = self._compiled_cache.get(ck)
        if grammar is None or grammar.spec is not spec:
            grammar = build_grammar_from_spec(spec)
            self._compiled_cache[ck] = grammar
        return grammar

    @classmethod
    def classical(cls) -> MeterRegistry:
        """Return the lazily cached registry of all 16 classical Farahidian meters (29 grammars)."""
        global _CLASSICAL_REGISTRY_CACHE
        if _CLASSICAL_REGISTRY_CACHE is None:
            specs = tuple(
                MeterSpec.from_bahr_class(bahr_cls, tier="classical")
                for bahr_cls in _CLASSICAL_BAHR_CLASSES
            )
            _CLASSICAL_REGISTRY_CACHE = cls(specs)
        return _CLASSICAL_REGISTRY_CACHE

    @classmethod
    def classical_with_muhmal(cls) -> MeterRegistry:
        """Return a registry containing all 16 classical meters plus the 6 Muhmal meters."""
        return cls.classical().with_meters(*MUHMAL_METERS)

    @classmethod
    def empty(cls) -> MeterRegistry:
        """Return an empty registry for building custom-only meter sets."""
        return cls(())

    @classmethod
    def from_specs(cls, specs: Sequence[MeterSpec | type[Bahr]]) -> MeterRegistry:
        """Construct a registry from an explicit sequence of ``MeterSpec`` or ``Bahr`` classes."""
        return cls(tuple(_coerce_spec(s) for s in specs))

    @classmethod
    def from_json(cls, source: str | Path) -> MeterRegistry:
        """Load one or more meters from a JSON file path or raw JSON string.

        Accepts a single meter JSON object, a JSON array of meter objects, or
        ``{"meters": [...]}``.
        """
        raw = source.read_text(encoding="utf-8") if isinstance(source, Path) else source
        if isinstance(source, str) and not source.lstrip().startswith(("{", "[")):
            path = Path(source)
            if path.is_file():
                raw = path.read_text(encoding="utf-8")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise InvalidMeterSpecError(f"Invalid JSON for MeterRegistry: {exc}") from exc
        return cls._from_parsed_payload(data)

    @classmethod
    def from_toml(cls, source: str | Path) -> MeterRegistry:
        """Load one or more meters from a TOML file path or raw TOML string.

        Accepts a single meter table or a ``[[meters]]`` array of tables.
        """
        raw = source.read_text(encoding="utf-8") if isinstance(source, Path) else source
        if isinstance(source, str) and "\n" not in source and "=" not in source:
            path = Path(source)
            if path.is_file():
                raw = path.read_text(encoding="utf-8")
        try:
            data = tomllib.loads(raw)
        except tomllib.TOMLDecodeError as exc:
            raise InvalidMeterSpecError(f"Invalid TOML for MeterRegistry: {exc}") from exc
        return cls._from_parsed_payload(data)

    @classmethod
    def _from_parsed_payload(cls, data: Any) -> MeterRegistry:
        if isinstance(data, list):
            return cls(tuple(MeterSpec.from_dict(item) for item in data))
        if isinstance(data, Mapping):
            if "meters" in data:
                meters_val = data["meters"]
                if not isinstance(meters_val, list):
                    raise InvalidMeterSpecError("'meters' entry must be a list of meter definitions.")
                return cls(tuple(MeterSpec.from_dict(item) for item in meters_val))
            return cls((MeterSpec.from_dict(data),))
        raise InvalidMeterSpecError("Meter file root must be an object or a list of meter objects.")

    def with_meters(self, *meters: MeterSpec | type[Bahr]) -> MeterRegistry:
        """Return a new registry with ``meters`` added (replacing matching ``(key, variation)`` entries)."""
        if not meters:
            return self
        new_specs = [_coerce_spec(m) for m in meters]
        replace_ids = {(s.key, s.variation) for s in new_specs}
        kept = [s for s in self._specs if (s.key, s.variation) not in replace_ids]
        shared_cache = {
            ck: g
            for ck, g in self._compiled_cache.items()
            if (ck[0], ck[1]) not in replace_ids
        }
        return MeterRegistry((*kept, *new_specs), _compiled_cache=shared_cache)

    def without_meters(self, *keys: str) -> MeterRegistry:
        """Return a new registry excluding all meters whose ``key`` is in ``keys``."""
        if not keys:
            return self
        drop = set(keys)
        kept = tuple(s for s in self._specs if s.key not in drop)
        shared_cache = {ck: g for ck, g in self._compiled_cache.items() if ck[0] not in drop}
        return MeterRegistry(kept, _compiled_cache=shared_cache)

    def get(self, key: str) -> MeterSpec:
        """Return the primary ``MeterSpec`` for ``key``, or raise ``MeterNotFoundError``."""
        for s in self._specs:
            if s.key == key:
                return s
        raise MeterNotFoundError(f"Meter '{key}' is not registered in this MeterRegistry.")

    def get_variants(self, key: str) -> tuple[MeterSpec, ...]:
        """Return all registered ``MeterSpec`` variants for ``key``, or raise ``MeterNotFoundError``."""
        found = tuple(s for s in self._specs if s.key == key)
        if not found:
            raise MeterNotFoundError(f"Meter '{key}' is not registered in this MeterRegistry.")
        return found

    def has(self, key: str) -> bool:
        """Return ``True`` if ``key`` is registered."""
        return key in self._keys_tuple

    def list_meters(self) -> list[MeterSpec]:
        """Return all registered ``MeterSpec`` objects in registration order."""
        return list(self._specs)

    def keys(self) -> tuple[str, ...]:
        """Return unique registered meter keys in registration order."""
        return self._keys_tuple

    @property
    def grammars(self) -> tuple[MeterGrammar, ...]:
        """Lazily compiled tuple of all ``MeterGrammar`` objects in this registry."""
        return tuple(self._compile_spec(s) for s in self._specs)

    def grammars_for(self, key: str | None = None) -> tuple[MeterGrammar, ...]:
        """Return compiled grammars for ``key`` (raising ``MeterNotFoundError`` if unknown), or all."""
        if key is None:
            return self.grammars
        variants = self.get_variants(key)
        return tuple(self._compile_spec(s) for s in variants)

    def create_engine(self, *, prefer_custom: bool = False) -> DeterministicProsodyEngine:
        """Create a ``DeterministicProsodyEngine`` backed by this registry."""
        return DeterministicProsodyEngine.from_registry(self, prefer_custom=prefer_custom)

    def __contains__(self, key: object) -> bool:
        return isinstance(key, str) and key in self._keys_tuple

    def __len__(self) -> int:
        return len(self._specs)

    def __iter__(self) -> Iterator[MeterSpec]:
        return iter(self._specs)

    def __repr__(self) -> str:
        return f"MeterRegistry({len(self._specs)} specs, keys={self._keys_tuple!r})"


_CLASSICAL_REGISTRY_CACHE: MeterRegistry | None = None

__all__ = ["MeterRegistry"]

"""
Backward-compatibility shim for pyarud.engine -> pyarud.meters.engine.
"""

from .meters.engine import (
    ALL_GRAMMARS,
    ZIHAF_COST_MAP,
    BrokenFootAlignment,
    BrokenShatrAlignment,
    BrokenVerseMatch,
    DeterministicProsodyEngine,
    ExactVerseMatch,
    FootVariation,
    MeterGrammar,
    ShatrDerivation,
    build_grammar_from_spec,
    build_meter_grammar,
    get_classical_grammars,
    get_deterministic_engine,
)

__all__ = [
    "ALL_GRAMMARS",
    "BrokenFootAlignment",
    "BrokenShatrAlignment",
    "BrokenVerseMatch",
    "DeterministicProsodyEngine",
    "ExactVerseMatch",
    "FootVariation",
    "MeterGrammar",
    "ShatrDerivation",
    "ZIHAF_COST_MAP",
    "build_grammar_from_spec",
    "build_meter_grammar",
    "get_classical_grammars",
    "get_deterministic_engine",
]

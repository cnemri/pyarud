"""
Backward-compatibility shim for pyarud.tafeela -> pyarud.meters.tafeela.
"""

from .meters.tafeela import (
    SUKUN_CHAR,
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
    resolve_actual_tafeela_name,
)

__all__ = [
    "Fae_laton",
    "Faelaton",
    "Faelon",
    "Fawlon",
    "Mafaeelon",
    "Mafaelaton",
    "Mafoolato",
    "Mustafe_lon",
    "Mustafelon",
    "Mutafaelon",
    "SUKUN_CHAR",
    "TAFEELA_FORM_NAMES_AR",
    "Tafeela",
    "resolve_actual_tafeela_name",
]

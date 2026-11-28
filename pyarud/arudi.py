"""
Backward-compatibility shim for pyarud.arudi -> pyarud.core.phonetics.
"""

from .core.phonetics import DEFAULT_ARUDI_REPLACEMENTS, ArudiAlignment, ArudiConverter

__all__ = [
    "ArudiAlignment",
    "ArudiConverter",
    "DEFAULT_ARUDI_REPLACEMENTS",
]

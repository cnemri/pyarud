"""
Allow running PyArud CLI via ``python -m pyarud``.
"""

from __future__ import annotations

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())

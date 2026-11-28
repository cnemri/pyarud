"""
Zero-Dependency Command-Line Interface for PyArud (پَايْعَرُوضْ).

Provides UNIX-composable Arabic prosody (Arud) and rhyme (Qafiyah) commands:
- ``pyarud scan``    — scan a hemistich, verse, or poem (with ``--strict``, JSON, Markdown, custom meters)
- ``pyarud arudi``   — phonetic Kitabah 'Arudiyyah & binary / classical ``/0`` notation
- ``pyarud qafiyah`` — single-verse or poem-level Qafiyah, Tasri', & rhyme-fault analysis
- ``pyarud meters``  — inspect classical, opt-in Muhmal, and custom meter definitions
- ``pyarud zihafs``  — inspect classical Zihafat & 'Ilal and per-tafeela transformations
- ``pyarud explain`` — step-by-step pedagogical scansion walkthrough

Exit codes:
- ``0``: success (and metrically valid / error-free under ``--strict``)
- ``1``: metrically broken or error-severity rhyme faults under ``--strict``
- ``2``: CLI usage error, missing file, or ``PyArudError``
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any, cast

from . import __version__
from .core.arabic import strip_tashkeel, tashkeel_ratio
from .core.phonetics import ArudiConverter
from .exceptions import InvalidMeterSpecError, PyArudError
from .formatters.console import Lang, Style, format_poem_report, format_verse_report
from .meters.registry import MeterRegistry
from .meters.specs import CLASSICAL_RULES, CLASSICAL_TAFEELAT, MeterSpec, ProsodicRule, TafeelaSpec
from .models.analysis import PoemAnalysis, QafiyahAnalysis, VerseAnalysis
from .processor import ArudhProcessor, split_verse_string
from .qafiyah.analyzer import QafiyahAnalyzer

EXIT_OK = 0
EXIT_BROKEN = 1
EXIT_ERROR = 2


def _to_classical_pattern(pattern: str) -> str:
    """Convert binary ``1``/``0`` scansion notation to classical ``/`` and ``0``."""
    return pattern.replace("1", "/")


def _dump_json(payload: Any) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False)


def _print_error(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)


def _load_custom_meters(paths: Sequence[str]) -> list[MeterSpec]:
    specs: list[MeterSpec] = []
    for raw_path in paths:
        path = Path(raw_path)
        if not path.is_file():
            raise FileNotFoundError(f"Custom meters file not found: {raw_path}")
        suffix = path.suffix.lower()
        if suffix == ".json":
            reg = MeterRegistry.from_json(path)
        elif suffix == ".toml":
            reg = MeterRegistry.from_toml(path)
        else:
            content = path.read_text(encoding="utf-8")
            stripped = content.lstrip()
            if stripped.startswith(("{", "[")):
                reg = MeterRegistry.from_json(content)
            else:
                reg = MeterRegistry.from_toml(content)
        specs.extend(reg.list_meters())
    return specs


def _build_registry(
    *,
    custom_paths: Sequence[str] = (),
    include_muhmal: bool = False,
) -> MeterRegistry:
    reg = MeterRegistry.classical_with_muhmal() if include_muhmal else MeterRegistry.classical()
    if custom_paths:
        extra = _load_custom_meters(custom_paths)
        reg = reg.with_meters(*extra)
    return reg


def _build_processor(
    *,
    custom_paths: Sequence[str] = (),
    include_muhmal: bool = False,
    prefer_custom: bool = False,
) -> ArudhProcessor:
    reg = _build_registry(custom_paths=custom_paths, include_muhmal=include_muhmal)
    return ArudhProcessor(registry=reg, prefer_custom=prefer_custom)


def _filter_non_comment_lines(raw_text: str) -> list[str]:
    lines: list[str] = []
    for raw_line in raw_text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        lines.append(stripped)
    return lines


def _read_text_source(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    path = Path(source)
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")
    return path.read_text(encoding="utf-8")


def _unique_classical_rules() -> list[ProsodicRule]:
    seen: set[str] = set()
    rules: list[ProsodicRule] = []
    for rule in CLASSICAL_RULES.values():
        if rule.key not in seen:
            seen.add(rule.key)
            rules.append(rule)
    return rules


def _resolve_tafeela(name: str) -> TafeelaSpec:
    cleaned = name.strip()
    candidates = [
        cleaned,
        cleaned.lower(),
        strip_tashkeel(cleaned),
        strip_tashkeel(cleaned).lower(),
    ]
    for cand in candidates:
        spec = CLASSICAL_TAFEELAT.get(cand)
        if spec is not None:
            return spec
    known = sorted({t.key for t in CLASSICAL_TAFEELAT.values()})
    raise InvalidMeterSpecError(
        f"Unknown tafeela '{name}'. Known classical taf'ilat: {', '.join(known)}."
    )


def _add_color_flags(parser: argparse.ArgumentParser) -> None:
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--color",
        dest="color",
        action="store_true",
        default=None,
        help="Force ANSI color output.",
    )
    group.add_argument(
        "--no-color",
        dest="color",
        action="store_false",
        help="Disable ANSI color output.",
    )


def _add_meter_registry_flags(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--custom-meters",
        action="append",
        default=[],
        metavar="PATH",
        help="Path to a custom meter definition file (.toml or .json). May be repeated.",
    )
    parser.add_argument(
        "--include-muhmal",
        action="store_true",
        help="Include the 6 neglected Farahidian circle meters (البحور المهملة).",
    )


def build_parser() -> argparse.ArgumentParser:
    """Construct the top-level ``pyarud`` / ``arud`` argument parser."""
    parser = argparse.ArgumentParser(
        prog="pyarud",
        description="PyArud (پَايْعَرُوضْ) — Deterministic Arabic Prosody (Arud) & Rhyme (Qafiyah) CLI.",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"pyarud {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. scan
    p_scan = subparsers.add_parser(
        "scan",
        help="Scan a hemistich, verse, or multi-verse poem for meter, feet, Zihafat/'Ilal, and Qafiyah.",
    )
    p_scan.add_argument(
        "text",
        nargs="?",
        help="Verse text (e.g. 'Sadr ... Ajuz'), hemistich, or '-' to read lines from stdin.",
    )
    p_scan.add_argument("--sadr", help="Explicit first hemistich (الصدر).")
    p_scan.add_argument("--ajuz", help="Explicit second hemistich (العجز).")
    p_scan.add_argument(
        "-f",
        "--file",
        metavar="PATH",
        help="Read verses from a UTF-8 file (or '-' for stdin); blank lines and '#' comments are ignored.",
    )
    p_scan.add_argument(
        "--poem",
        action="store_true",
        help="Force poem-level analysis even when only a single verse is provided.",
    )
    p_scan.add_argument(
        "-m",
        "--meter",
        metavar="KEY",
        help="Force analysis against a specific meter key (e.g. taweel, kamel, mustateel).",
    )
    _add_meter_registry_flags(p_scan)
    p_scan.add_argument(
        "--prefer-custom",
        action="store_true",
        help="Prefer custom/Muhmal meters over classical meters on exact tie-breaks.",
    )
    p_scan.add_argument(
        "--validate-tashkeel",
        action="store_true",
        help="Require sufficient diacritization before scansion (exits 2 on TashkeelError).",
    )
    p_scan.add_argument(
        "--format",
        choices=("pretty", "json", "compact", "markdown"),
        default="pretty",
        help="Output format (default: pretty).",
    )
    p_scan.add_argument(
        "--lang",
        choices=("ar", "en"),
        default="ar",
        help="Report language for text output (default: ar).",
    )
    _add_color_flags(p_scan)
    p_scan.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any verse is metrically broken or poem has error-level rhyme faults.",
    )

    # 2. arudi
    p_arudi = subparsers.add_parser(
        "arudi",
        help="Convert Arabic text to Kitabah 'Arudiyyah and binary / classical '/0' notation.",
    )
    p_arudi.add_argument(
        "text",
        nargs="?",
        help="Arabic text to transcribe, or '-' to read from stdin.",
    )
    p_arudi.add_argument(
        "--no-saturate",
        action="store_true",
        help="Disable end-of-hemistich vowel saturation (إشباع).",
    )
    p_arudi.add_argument(
        "--muqayyad",
        action="store_true",
        help="Treat the final consonant as quiescent (قافية مقيدة).",
    )
    p_arudi.add_argument(
        "--notation",
        choices=("binary", "classical"),
        default="binary",
        help="Pattern notation in pretty output: 'binary' (1/0) or 'classical' (//0).",
    )
    p_arudi.add_argument(
        "--format",
        choices=("pretty", "json"),
        default="pretty",
        help="Output format (default: pretty).",
    )

    # 3. qafiyah
    p_qaf = subparsers.add_parser(
        "qafiyah",
        help="Analyze Qafiyah (Rawi, Wasl, Khuruj, Ridf, Ta'sees, 6 movements, Tasri', & rhyme faults).",
    )
    p_qaf.add_argument(
        "text",
        nargs="?",
        help="Full verse, hemistich ending, or '-' to read lines from stdin.",
    )
    p_qaf.add_argument(
        "-f",
        "--file",
        metavar="PATH",
        help="Read poem lines from a UTF-8 file (or '-' for stdin) for poem-level rhyme-fault analysis.",
    )
    p_qaf.add_argument(
        "--muqayyad",
        action="store_true",
        help="Treat the rhyme as quiescent (مقيدة).",
    )
    p_qaf.add_argument(
        "--format",
        choices=("pretty", "json"),
        default="pretty",
        help="Output format (default: pretty).",
    )
    p_qaf.add_argument(
        "--lang",
        choices=("ar", "en"),
        default="ar",
        help="Report language for text output (default: ar).",
    )

    # 4. meters
    p_meters = subparsers.add_parser(
        "meters",
        help="List registered meters or inspect a specific meter's feet and Arudh/Dharb rules.",
    )
    p_meters.add_argument(
        "--list",
        action="store_true",
        help="List all registered meters (default when --show is omitted).",
    )
    p_meters.add_argument(
        "--show",
        metavar="KEY",
        help="Show detailed feet, variations, and Arudh/Dharb rules for a specific meter key.",
    )
    _add_meter_registry_flags(p_meters)
    p_meters.add_argument(
        "--format",
        choices=("pretty", "json"),
        default="pretty",
        help="Output format (default: pretty).",
    )
    p_meters.add_argument(
        "--lang",
        choices=("ar", "en"),
        default="ar",
        help="Output language (default: ar).",
    )

    # 5. zihafs
    p_zihafs = subparsers.add_parser(
        "zihafs",
        help="List classical Zihafat & 'Ilal or show all transformations for a specific Tafeela.",
    )
    p_zihafs.add_argument(
        "--list",
        action="store_true",
        help="List all classical Zihafat and 'Ilal (default when --tafeela is omitted).",
    )
    p_zihafs.add_argument(
        "--tafeela",
        metavar="NAME",
        help="Show valid Hashw Zihafs and cadence 'Ilal for a Tafeela (Arabic or English name).",
    )
    p_zihafs.add_argument(
        "--format",
        choices=("pretty", "json"),
        default="pretty",
        help="Output format (default: pretty).",
    )
    p_zihafs.add_argument(
        "--lang",
        choices=("ar", "en"),
        default="ar",
        help="Output language (default: ar).",
    )

    # 6. explain
    p_exp = subparsers.add_parser(
        "explain",
        help="Step-by-step pedagogical prosodic walkthrough of a verse or hemistich.",
    )
    p_exp.add_argument(
        "text",
        nargs="?",
        help="Verse text (e.g. 'Sadr ... Ajuz'), hemistich, or '-' to read from stdin.",
    )
    p_exp.add_argument("--sadr", help="Explicit first hemistich (الصدر).")
    p_exp.add_argument("--ajuz", help="Explicit second hemistich (العجز).")
    p_exp.add_argument("-m", "--meter", metavar="KEY", help="Force analysis against a specific meter key.")
    _add_meter_registry_flags(p_exp)
    p_exp.add_argument(
        "--prefer-custom",
        action="store_true",
        help="Prefer custom/Muhmal meters over classical meters on exact tie-breaks.",
    )
    p_exp.add_argument(
        "--format",
        choices=("pretty", "json", "markdown"),
        default="pretty",
        help="Output format (default: pretty).",
    )
    p_exp.add_argument(
        "--lang",
        choices=("ar", "en"),
        default="ar",
        help="Output language (default: ar).",
    )
    _add_color_flags(p_exp)

    return parser


def _resolve_single_verse_args(
    text: str | None,
    sadr: str | None,
    ajuz: str | None,
) -> tuple[str, str]:
    if sadr is not None:
        return sadr.strip(), (ajuz or "").strip()
    if text is None:
        raise ValueError("Provide verse text, '-' for stdin, or --sadr/--ajuz.")
    raw = sys.stdin.read().strip() if text == "-" else text.strip()
    if not raw:
        raise ValueError("Input verse text is empty.")
    lines = _filter_non_comment_lines(raw)
    if not lines:
        raise ValueError("Input verse text contains no non-comment lines.")
    return split_verse_string(lines[0])


def _cmd_scan(args: argparse.Namespace) -> int:
    processor = _build_processor(
        custom_paths=args.custom_meters,
        include_muhmal=args.include_muhmal,
        prefer_custom=args.prefer_custom,
    )

    verses_to_analyze: list[tuple[str, str]] = []
    poem_mode = bool(args.poem)

    if args.sadr is not None:
        verses_to_analyze.append((args.sadr.strip(), (args.ajuz or "").strip()))
    elif args.file is not None or args.text == "-":
        source = args.file if args.file is not None else "-"
        raw_content = _read_text_source(source)
        lines = _filter_non_comment_lines(raw_content)
        if not lines:
            raise ValueError("No verses found in input source.")
        verses_to_analyze = [split_verse_string(line) for line in lines]
        if len(verses_to_analyze) > 1:
            poem_mode = True
    elif args.text is not None:
        lines = _filter_non_comment_lines(args.text)
        if not lines:
            raise ValueError("Input verse text is empty.")
        verses_to_analyze = [split_verse_string(line) for line in lines]
        if len(verses_to_analyze) > 1:
            poem_mode = True
    else:
        raise ValueError("Provide verse text, --sadr/--ajuz, or --file PATH (use '-' for stdin).")

    if args.validate_tashkeel:
        for s_txt, a_txt in verses_to_analyze:
            combined = f"{s_txt} {a_txt}".strip()
            processor.validate_tashkeel(combined, raise_on_error=True)

    result: VerseAnalysis | PoemAnalysis
    if poem_mode:
        result = processor.analyze_poem(verses_to_analyze, forced_meter=args.meter)
    else:
        s_txt, a_txt = verses_to_analyze[0]
        result = processor.analyze_verse(s_txt, a_txt, forced_meter=args.meter)

    lang = cast(Lang, args.lang)
    fmt = args.format
    if fmt == "json":
        print(result.to_json(indent=2, ensure_ascii=False))
    else:
        style = cast(Style, fmt)
        if isinstance(result, PoemAnalysis):
            print(format_poem_report(result, lang=lang, style=style, color=args.color))
        else:
            print(format_verse_report(result, lang=lang, style=style, color=args.color))

    if args.strict:
        if isinstance(result, PoemAnalysis):
            has_error_fault = any(f.severity == "error" for f in result.rhyme_faults)
            if result.total_verses == 0 or result.valid_verses_count < result.total_verses or has_error_fault:
                return EXIT_BROKEN
        else:
            if not result.is_valid:
                return EXIT_BROKEN
    return EXIT_OK


def _cmd_arudi(args: argparse.Namespace) -> int:
    if args.text is None:
        raise ValueError("Provide Arabic text or '-' to read from stdin.")
    raw_text = sys.stdin.read().strip() if args.text == "-" else args.text.strip()
    if not raw_text:
        raise ValueError("Input text is empty.")

    converter = ArudiConverter()
    saturate = (not args.no_saturate) and (not args.muqayyad)
    alignment = converter.align_pattern(raw_text, saturate=saturate, muqayyad=args.muqayyad)
    ratio = round(tashkeel_ratio(raw_text), 4)
    classical_pat = _to_classical_pattern(alignment.pattern)

    payload = {
        "original_text": alignment.original_text,
        "arudi_text": alignment.arudi_text,
        "pattern": alignment.pattern,
        "classical_pattern": classical_pat,
        "tashkeel_ratio": ratio,
        "is_muqayyad": alignment.is_muqayyad,
        "words": list(alignment.normalized_words),
    }

    if args.format == "json":
        print(_dump_json(payload))
    else:
        shown_pat = classical_pat if args.notation == "classical" else alignment.pattern
        print(f"Original: {alignment.original_text}")
        print(f"Arudi:    {alignment.arudi_text}")
        print(f"Pattern:  {shown_pat} ({args.notation}, {len(alignment.pattern)} bits)")
        print(f"Tashkeel: {ratio * 100:.1f}% | Muqayyad: {alignment.is_muqayyad}")
    return EXIT_OK


def _format_single_qafiyah_pretty(
    q: QafiyahAnalysis,
    *,
    is_tasri: bool,
    has_sadr: bool,
    lang: Lang,
) -> str:
    lines: list[str] = []
    if lang == "ar":
        lines.append(f"• الروي: {q.rawi} ({q.rawi_haraka or 'ساكن'})")
        if q.wasl:
            lines.append(f"• الوصل: {q.wasl}")
        if q.khuruj:
            lines.append(f"• الخروج: {q.khuruj}")
        if q.ridf:
            lines.append(f"• الردف: {q.ridf}")
        if q.tasees:
            lines.append(f"• التأسيس: {q.tasees} (الدخيل: {q.dakhil or '-'})")
        lines.append(f"• نوع القافية: {q.qafiyah_type_ar} ({q.rhyme_classification})")
        if q.structural_type_ar:
            lines.append(f"• البنية: {q.structural_type_ar}")
        lines.append(f"• مقطع القافية: {q.qafiyah_text} | عروضياً: {q.qafiyah_arudi} [{q.qafiyah_pattern}]")
        movements = [
            f"{lbl}: {val}"
            for lbl, val in (
                ("المجرى", q.majra),
                ("النفاذ", q.nafadh),
                ("الحذو", q.hadhw),
                ("الإشباع", q.ishba),
                ("الرس", q.rass),
                ("التوجيه", q.tawjih),
            )
            if val
        ]
        if movements:
            lines.append(f"• الحركات: {' | '.join(movements)}")
        if has_sadr:
            lines.append(f"• التصريع: {'نعم' if is_tasri else 'لا'}")
    else:
        lines.append(f"• Rawi: {q.rawi} ({q.rawi_haraka or 'sukun'})")
        if q.wasl:
            lines.append(f"• Wasl: {q.wasl}")
        if q.khuruj:
            lines.append(f"• Khuruj: {q.khuruj}")
        if q.ridf:
            lines.append(f"• Ridf: {q.ridf}")
        if q.tasees:
            lines.append(f"• Ta'sees: {q.tasees} (Dakhil: {q.dakhil or '-'})")
        lines.append(f"• Rhyme Type: {q.qafiyah_type_en} ({q.rhyme_classification})")
        if q.structural_type_en:
            lines.append(f"• Structure: {q.structural_type_en}")
        lines.append(f"• Qafiyah Span: {q.qafiyah_text} | arudi: {q.qafiyah_arudi} [{q.qafiyah_pattern}]")
        movements = [
            f"{lbl}: {val}"
            for lbl, val in (
                ("Majra", q.majra),
                ("Nafadh", q.nafadh),
                ("Hadhw", q.hadhw),
                ("Ishba'", q.ishba),
                ("Rass", q.rass),
                ("Tawjih", q.tawjih),
            )
            if val
        ]
        if movements:
            lines.append(f"• Movements: {' | '.join(movements)}")
        if has_sadr:
            lines.append(f"• Tasri': {'Yes' if is_tasri else 'No'}")
    return "\n".join(lines)


def _cmd_qafiyah(args: argparse.Namespace) -> int:
    analyzer = QafiyahAnalyzer()
    lang = cast(Lang, args.lang)

    is_multi = args.file is not None
    lines: list[str]
    if args.file is not None or args.text == "-":
        source = args.file if args.file is not None else "-"
        raw_content = _read_text_source(source)
        lines = _filter_non_comment_lines(raw_content)
        if not lines:
            raise ValueError("No verses found in input source.")
        if len(lines) > 1:
            is_multi = True
    elif args.text is not None:
        lines = _filter_non_comment_lines(args.text)
        if not lines:
            raise ValueError("Input text is empty.")
        if len(lines) > 1:
            is_multi = True
    else:
        raise ValueError("Provide text, '-' for stdin, or --file PATH.")

    if not is_multi:
        sadr, ajuz = split_verse_string(lines[0])
        has_sadr = bool(ajuz)
        target = ajuz if ajuz else sadr
        q = analyzer.analyze(target, is_muqayyad=args.muqayyad)
        is_tasri = (
            analyzer.is_tasri_rhyme(sadr, ajuz, ajuz_qafiyah=q, is_muqayyad=args.muqayyad)
            if has_sadr
            else False
        )
        if args.format == "json":
            data = q.to_dict()
            data["is_tasri"] = is_tasri
            print(_dump_json(data))
        else:
            print(_format_single_qafiyah_pretty(q, is_tasri=is_tasri, has_sadr=has_sadr, lang=lang))
        return EXIT_OK

    # Multi-line poem mode
    parsed_pairs = [split_verse_string(line) for line in lines]
    qafiyahs: list[QafiyahAnalysis] = []
    rawi_counter: Counter[str] = Counter()
    verse_items: list[dict[str, Any]] = []
    for idx, (sadr, ajuz) in enumerate(parsed_pairs):
        target = ajuz if ajuz else sadr
        q = analyzer.analyze(target, is_muqayyad=args.muqayyad)
        qafiyahs.append(q)
        if q.rawi:
            rawi_counter[q.rawi] += 1
        verse_items.append(
            {
                "verse_index": idx,
                "sadr_text": sadr,
                "ajuz_text": ajuz,
                "qafiyah": q.to_dict(),
            }
        )

    dominant_rawi = rawi_counter.most_common(1)[0][0] if rawi_counter else None
    has_tasri = (
        analyzer.is_tasri_rhyme(
            parsed_pairs[0][0],
            parsed_pairs[0][1],
            ajuz_qafiyah=qafiyahs[0],
            is_muqayyad=args.muqayyad,
        )
        if parsed_pairs and parsed_pairs[0][1]
        else False
    )
    faults = analyzer.detect_rhyme_faults(qafiyahs)

    if args.format == "json":
        payload = {
            "dominant_rawi": dominant_rawi,
            "has_tasri": has_tasri,
            "rhyme_faults": [f.to_dict() for f in faults],
            "verses": verse_items,
        }
        print(_dump_json(payload))
    else:
        if lang == "ar":
            print(f"• الروي السائد: {dominant_rawi or 'غير محدد'} | الأبيات: {len(qafiyahs)}")
            print(f"• التصريع في المطلع: {'نعم' if has_tasri else 'لا'}")
            if faults:
                print("• عيوب القافية:")
                for f in faults:
                    v_nums = ", ".join(str(i + 1) for i in f.verse_indices)
                    print(f"  - [{f.severity.upper()}] {f.name_ar} (أبيات: {v_nums}) — {f.description_ar}")
            else:
                print("• عيوب القافية: لا توجد")
        else:
            print(f"• Dominant Rawi: {dominant_rawi or 'None'} | Verses: {len(qafiyahs)}")
            print(f"• Opening Tasri': {'Yes' if has_tasri else 'No'}")
            if faults:
                print("• Rhyme Faults:")
                for f in faults:
                    v_nums = ", ".join(str(i + 1) for i in f.verse_indices)
                    print(f"  - [{f.severity.upper()}] {f.name_en} (verses: {v_nums}) — {f.description_en}")
            else:
                print("• Rhyme Faults: None")
    return EXIT_OK


def _meter_summary_dict(key: str, variants: tuple[MeterSpec, ...]) -> dict[str, Any]:
    primary = variants[0]
    feet_ar = [slot.tafeela.name_ar for slot in primary.sadr_feet]
    feet_pat = [slot.tafeela.pattern for slot in primary.sadr_feet]
    return {
        "key": key,
        "name_ar": primary.name_ar,
        "name_en": primary.name_en,
        "tier": primary.tier,
        "variations": [v.variation for v in variants],
        "base_feet_ar": feet_ar,
        "base_pattern": " ".join(feet_pat),
        "single_shatr": primary.single_shatr,
        "repeat_range": list(primary.repeat_range) if primary.repeat_range is not None else None,
    }


def _cmd_meters(args: argparse.Namespace) -> int:
    registry = _build_registry(
        custom_paths=args.custom_meters,
        include_muhmal=args.include_muhmal,
    )
    lang = cast(Lang, args.lang)

    if args.show:
        variants = registry.get_variants(args.show)
        grammars = registry.grammars_for(args.show)
        variant_dicts: list[dict[str, Any]] = []
        for spec, g in zip(variants, grammars, strict=True):
            sadr_feet = [
                {"name_ar": s.tafeela.name_ar, "name_en": s.tafeela.name_en, "pattern": s.tafeela.pattern}
                for s in spec.sadr_feet
            ]
            ajuz_feet = (
                None
                if spec.single_shatr
                else [
                    {"name_ar": s.tafeela.name_ar, "name_en": s.tafeela.name_en, "pattern": s.tafeela.pattern}
                    for s in spec.effective_ajuz_feet
                ]
            )
            variant_dicts.append(
                {
                    "key": spec.key,
                    "name_ar": spec.name_ar,
                    "name_en": spec.name_en,
                    "variation": spec.variation,
                    "tier": spec.tier,
                    "priority": spec.priority,
                    "single_shatr": spec.single_shatr,
                    "repeat_range": list(spec.repeat_range) if spec.repeat_range is not None else None,
                    "sadr_feet": sadr_feet,
                    "ajuz_feet": ajuz_feet,
                    "valid_arud_darb_pairs": sorted([list(p) for p in g.valid_arudh_dharb_pairs]),
                    "tasri_pairs": sorted([list(p) for p in g.tasri_arudh_dharb_pairs]),
                    "extended_pairs": sorted([list(p) for p in g.extended_arudh_dharb_pairs]),
                }
            )

        if args.format == "json":
            print(_dump_json({"meter_key": args.show, "variants": variant_dicts}))
        else:
            for vd in variant_dicts:
                title = f"{vd['name_ar']} ({vd['name_en']})" if lang == "ar" else f"{vd['name_en']} ({vd['name_ar']})"
                print(f"=== {title} [{vd['key']} / {vd['variation']} / {vd['tier']}] ===")
                s_str = " ".join(f"{f['name_ar']}({f['pattern']})" for f in vd["sadr_feet"])
                print(f"  Sadr: {s_str}")
                if vd["ajuz_feet"] is not None:
                    a_str = " ".join(f"{f['name_ar']}({f['pattern']})" for f in vd["ajuz_feet"])
                    print(f"  Ajuz: {a_str}")
                else:
                    print("  Form: single-shatr")
                if vd["repeat_range"] is not None:
                    lo, hi = vd["repeat_range"]
                    print(f"  Repeat range: {lo}..{hi} feet")
                if vd["valid_arud_darb_pairs"]:
                    pairs_txt = ", ".join(f"{a}->{d}" for a, d in vd["valid_arud_darb_pairs"])
                    print(f"  Arudh/Dharb: {pairs_txt}")
                if vd["tasri_pairs"]:
                    t_txt = ", ".join(f"{a}->{d}" for a, d in vd["tasri_pairs"])
                    print(f"  Tasri': {t_txt}")
        return EXIT_OK

    # List mode (default)
    summaries = [_meter_summary_dict(key, registry.get_variants(key)) for key in registry.keys()]
    if args.format == "json":
        print(_dump_json({"count": len(summaries), "meters": summaries}))
    else:
        for item in summaries:
            vars_str = ", ".join(item["variations"])
            feet_str = " ".join(item["base_feet_ar"])
            if lang == "ar":
                print(f"• {item['key']:<12} | {item['name_ar']} ({item['tier']}: {vars_str}) — {feet_str}")
            else:
                print(f"• {item['key']:<12} | {item['name_en']} ({item['tier']}: {vars_str}) — {feet_str}")
    return EXIT_OK


def _cmd_zihafs(args: argparse.Namespace) -> int:
    lang = cast(Lang, args.lang)
    all_rules = _unique_classical_rules()

    if args.tafeela:
        tafeela = _resolve_tafeela(args.tafeela)
        allowed_keys = {r.key for r in tafeela.allowed_zihafs}
        hashw_entries: list[dict[str, Any]] = []
        cadence_entries: list[dict[str, Any]] = []

        for rule in all_rules:
            if rule.kind == "salim":
                continue
            res_pat = tafeela.apply_rule(rule)
            if res_pat is None:
                continue
            entry = {
                "key": rule.key,
                "name_ar": rule.name_ar,
                "name_en": rule.name_en,
                "kind": rule.kind,
                "is_illah": rule.is_illah,
                "cost": rule.cost,
                "resulting_pattern": res_pat,
                "classical_pattern": _to_classical_pattern(res_pat),
                "actual_tafeela_ar": tafeela.resolve_form_name(rule),
            }
            if rule.key in allowed_keys:
                hashw_entries.append(entry)
            elif rule.is_illah or rule.kind in ("illah", "compound"):
                cadence_entries.append(entry)

        payload = {
            "tafeela": {
                "key": tafeela.key,
                "name_ar": tafeela.name_ar,
                "name_en": tafeela.name_en,
                "pattern": tafeela.pattern,
                "classical_pattern": _to_classical_pattern(tafeela.pattern),
                "ending_unit": tafeela.ending_unit,
            },
            "hashw_zihafs": hashw_entries,
            "cadence_ilal": cadence_entries,
        }

        if args.format == "json":
            print(_dump_json(payload))
        else:
            print(
                f"=== {tafeela.name_ar} ({tafeela.name_en}) — {tafeela.pattern} "
                f"[{_to_classical_pattern(tafeela.pattern)}] ==="
            )
            print("  Hashw Zihafs:" if lang == "en" else "  زحافات الحشو:")
            for e in hashw_entries:
                lbl = e["name_ar"] if lang == "ar" else e["name_en"]
                print(f"    • {e['key']:<18} {e['actual_tafeela_ar']} ({e['resulting_pattern']}) — {lbl}")
            if cadence_entries:
                print("  Cadence 'Ilal:" if lang == "en" else "  علل العروض والضرب:")
                for e in cadence_entries:
                    lbl = e["name_ar"] if lang == "ar" else e["name_en"]
                    print(f"    • {e['key']:<18} {e['actual_tafeela_ar']} ({e['resulting_pattern']}) — {lbl}")
        return EXIT_OK

    # List mode (default)
    rule_dicts = [
        {
            "key": r.key,
            "name_ar": r.name_ar,
            "name_en": r.name_en,
            "kind": r.kind,
            "is_illah": r.is_illah,
            "cost": r.cost,
            "description_ar": r.description_ar,
        }
        for r in all_rules
    ]
    if args.format == "json":
        print(_dump_json({"count": len(rule_dicts), "rules": rule_dicts}))
    else:
        for rd in rule_dicts:
            if lang == "ar":
                print(f"• {rd['key']:<20} [{rd['kind']}] {rd['name_ar']} — {rd['description_ar']}")
            else:
                print(f"• {rd['key']:<20} [{rd['kind']}] {rd['name_en']} ({rd['name_ar']})")
    return EXIT_OK


def _cmd_explain(args: argparse.Namespace) -> int:
    sadr_text, ajuz_text = _resolve_single_verse_args(args.text, args.sadr, args.ajuz)
    processor = _build_processor(
        custom_paths=args.custom_meters,
        include_muhmal=args.include_muhmal,
        prefer_custom=args.prefer_custom,
    )
    analysis = processor.analyze_verse(sadr_text, ajuz_text, forced_meter=args.meter)
    s_ratio = round(tashkeel_ratio(sadr_text), 4)
    a_ratio = round(tashkeel_ratio(ajuz_text), 4) if ajuz_text else None

    sadr_arudi_obj = (
        {
            "arudi_text": analysis.sadr.arudi_text,
            "pattern": analysis.sadr.pattern,
            "classical_pattern": _to_classical_pattern(analysis.sadr.pattern),
        }
        if analysis.sadr is not None
        else None
    )
    ajuz_arudi_obj = (
        {
            "arudi_text": analysis.ajuz.arudi_text,
            "pattern": analysis.ajuz.pattern,
            "classical_pattern": _to_classical_pattern(analysis.ajuz.pattern),
        }
        if analysis.ajuz is not None
        else None
    )

    if args.format == "json":
        payload = {
            "input": {
                "sadr_text": sadr_text,
                "ajuz_text": ajuz_text,
                "sadr_tashkeel_ratio": s_ratio,
                "ajuz_tashkeel_ratio": a_ratio,
            },
            "arudi": {
                "sadr": sadr_arudi_obj,
                "ajuz": ajuz_arudi_obj,
            },
            "analysis": analysis.to_dict(),
        }
        print(_dump_json(payload))
        return EXIT_OK

    lang = cast(Lang, args.lang)
    is_md = args.format == "markdown"
    lines: list[str] = []

    if is_md:
        title = "## شرح التقطيع العروضي خطوة بخطوة" if lang == "ar" else "## Step-by-Step Prosodic Explanation"
        lines.append(title + "\n")
        s1 = "### 1. النص ونسبة التشكيل" if lang == "ar" else "### 1. Input & Diacritization"
        lines.append(s1 + "\n")
        lines.append(f"- **{'الصدر' if lang == 'ar' else 'Sadr'}:** {sadr_text} (`{s_ratio * 100:.1f}%`)")
        if ajuz_text and a_ratio is not None:
            lines.append(f"- **{'العجز' if lang == 'ar' else 'Ajuz'}:** {ajuz_text} (`{a_ratio * 100:.1f}%`)")
        if s_ratio < 0.4 or (a_ratio is not None and a_ratio < 0.4):
            warn = (
                "تحذير: نسبة التشكيل منخفضة (<40%)؛ يُنصح بضبط التشكيل الكامل لدقة التقطيع."
                if lang == "ar"
                else "Warning: Low diacritization ratio (<40%); full tashkeel is recommended."
            )
            lines.append(f"- **{warn}**")

        s2 = "### 2. الكتابة العروضية والتقطيع" if lang == "ar" else "### 2. Arudi Transcription & Notation"
        lines.append("\n" + s2 + "\n")
        if sadr_arudi_obj:
            lines.append(
                f"- **{'الصدر' if lang == 'ar' else 'Sadr'}:** `{sadr_arudi_obj['arudi_text']}` "
                f"| `{sadr_arudi_obj['pattern']}` | `{sadr_arudi_obj['classical_pattern']}`"
            )
        if ajuz_arudi_obj:
            lines.append(
                f"- **{'العجز' if lang == 'ar' else 'Ajuz'}:** `{ajuz_arudi_obj['arudi_text']}` "
                f"| `{ajuz_arudi_obj['pattern']}` | `{ajuz_arudi_obj['classical_pattern']}`"
            )

        s3 = "### 3. البحر والتفاعيل والقافية" if lang == "ar" else "### 3. Meter, Feet, Alternatives & Qafiyah"
        lines.append("\n" + s3 + "\n")
        lines.append(format_verse_report(analysis, lang=lang, style="markdown", color=False))
    else:
        hdr = "═══ شرح التقطيع العروضي خطوة بخطوة ═══" if lang == "ar" else "=== Step-by-Step Prosodic Explanation ==="
        lines.append(hdr)
        lines.append("1) " + ("النص ونسبة التشكيل:" if lang == "ar" else "Input & Diacritization:"))
        lines.append(f"   • {'الصدر' if lang == 'ar' else 'Sadr'}: {sadr_text} ({s_ratio * 100:.1f}%)")
        if ajuz_text and a_ratio is not None:
            lines.append(f"   • {'العجز' if lang == 'ar' else 'Ajuz'}: {ajuz_text} ({a_ratio * 100:.1f}%)")
        if s_ratio < 0.4 or (a_ratio is not None and a_ratio < 0.4):
            lines.append(
                "   ! تحذير: نسبة التشكيل منخفضة (<40%)."
                if lang == "ar"
                else "   ! Warning: Low diacritization ratio (<40%)."
            )

        lines.append("\n2) " + ("الكتابة العروضية والترميز:" if lang == "ar" else "Arudi Transcription & Notation:"))
        if sadr_arudi_obj:
            lines.append(
                f"   • {'الصدر' if lang == 'ar' else 'Sadr'}: {sadr_arudi_obj['arudi_text']}\n"
                f"     binary: {sadr_arudi_obj['pattern']} | classical: {sadr_arudi_obj['classical_pattern']}"
            )
        if ajuz_arudi_obj:
            lines.append(
                f"   • {'العجز' if lang == 'ar' else 'Ajuz'}: {ajuz_arudi_obj['arudi_text']}\n"
                f"     binary: {ajuz_arudi_obj['pattern']} | classical: {ajuz_arudi_obj['classical_pattern']}"
            )

        lines.append("\n3) " + ("التحليل العروضي والقافية:" if lang == "ar" else "Meter, Feet & Qafiyah:"))
        lines.append(format_verse_report(analysis, lang=lang, style="pretty", color=args.color))

    print("\n".join(lines))
    return EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning a process exit code (0=ok, 1=broken/--strict, 2=error)."""
    parser = build_parser()
    try:
        args = parser.parse_args(list(argv) if argv is not None else None)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else EXIT_ERROR

    dispatch: dict[str, Any] = {
        "scan": _cmd_scan,
        "arudi": _cmd_arudi,
        "qafiyah": _cmd_qafiyah,
        "meters": _cmd_meters,
        "zihafs": _cmd_zihafs,
        "explain": _cmd_explain,
    }

    try:
        handler = dispatch[args.command]
        return int(handler(args))
    except (PyArudError, FileNotFoundError, ValueError, OSError) as exc:
        _print_error(str(exc))
        return EXIT_ERROR


__all__ = [
    "EXIT_BROKEN",
    "EXIT_ERROR",
    "EXIT_OK",
    "build_parser",
    "main",
]

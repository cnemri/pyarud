"""
Console, Compact, and Markdown formatting utilities for Arabic prosodic analysis.
"""

from __future__ import annotations

import os
import sys
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from ..models.analysis import (
        FootAnalysis,
        MeterMatchCandidate,
        PoemAnalysis,
        QafiyahAnalysis,
        RhymeFault,
        ShatrAnalysis,
        VerseAnalysis,
    )

Lang = Literal["ar", "en"]
Style = Literal["pretty", "compact", "markdown"]

# ANSI escape codes
_RESET = "\033[0m"
_BOLD = "\033[1m"
_DIM = "\033[2m"
_GREEN = "\033[32m"
_RED = "\033[31m"
_YELLOW = "\033[33m"
_CYAN = "\033[36m"
_MAGENTA = "\033[35m"

_BAHR_TYPE_AR: dict[str, str] = {
    "tam": "تام",
    "majzoo": "مجزوء",
    "mashtoor": "مشطور",
    "manhook": "منهوك",
    "mukhalla": "مخلّع",
    "muhmal": "مهمل",
    "tafeela": "تفعيلة",
    "custom": "مخصّص",
    "unknown": "غير محدد",
}

_BAHR_TYPE_EN: dict[str, str] = {
    "tam": "Tam",
    "majzoo": "Majzoo",
    "mashtoor": "Mashtoor",
    "manhook": "Manhook",
    "mukhalla": "Mukhalla'",
    "muhmal": "Muhmal",
    "tafeela": "Taf'ilah",
    "custom": "Custom",
    "unknown": "Unknown",
}

_HARAKA_AR: dict[str, str] = {
    "fatha": "فتحة",
    "damma": "ضمة",
    "kasra": "كسرة",
    "sukun": "ساكن",
    "": "ساكن",
}

_RHYME_CLASS_AR: dict[str, str] = {
    "mutlaqah": "مطلقة",
    "muqayyadah": "مقيدة",
}

_RHYME_CLASS_EN: dict[str, str] = {
    "mutlaqah": "Mutlaqah (vocalized)",
    "muqayyadah": "Muqayyadah (quiescent)",
}

_TIER_AR: dict[str, str] = {
    "classical": "كلاسيكي",
    "muhmal": "مهمل",
    "custom": "مخصّص",
}

_MOVEMENT_LABELS: tuple[tuple[str, str, str], ...] = (
    ("majra", "المجرى", "Majra"),
    ("nafadh", "النفاذ", "Nafadh"),
    ("hadhw", "الحذو", "Hadhw"),
    ("ishba", "الإشباع", "Ishba'"),
    ("rass", "الرس", "Rass"),
    ("tawjih", "التوجيه", "Tawjih"),
)


def _resolve_color(color: bool | None, style: Style) -> bool:
    """Determine whether ANSI escape sequences should be emitted."""
    if style == "markdown":
        return False
    if color is not None:
        return color
    if os.environ.get("NO_COLOR"):
        return False
    return bool(getattr(sys.stdout, "isatty", lambda: False)())


def _paint(text: str, code: str, enabled: bool) -> str:
    if not enabled or not code:
        return text
    return f"{code}{text}{_RESET}"


def _format_pct(score: float) -> str:
    """Format a [0, 1] confidence score clamped strictly within 0.0%..100.0%."""
    clamped = max(0.0, min(1.0, float(score)))
    return f"{clamped * 100:.1f}%"


def _label_bahr_type(bahr_type: str, lang: Lang) -> str:
    key = str(bahr_type).lower()
    if lang == "ar":
        return _BAHR_TYPE_AR.get(key, key)
    return _BAHR_TYPE_EN.get(key, key.title())


def _label_haraka(haraka: str, lang: Lang) -> str:
    if lang == "ar":
        return _HARAKA_AR.get(haraka.lower(), haraka or "ساكن")
    return haraka or "sukun"


def _label_rhyme_class(rhyme_class: str, lang: Lang) -> str:
    key = str(rhyme_class).lower()
    if lang == "ar":
        return _RHYME_CLASS_AR.get(key, key)
    return _RHYME_CLASS_EN.get(key, key)


def _foot_symbol(status: str, use_color: bool) -> str:
    s = str(status)
    if s == "ok":
        return _paint("✓", _GREEN, use_color)
    if s == "missing":
        return _paint("?", _YELLOW, use_color)
    if s == "extra_bits":
        return _paint("+", _MAGENTA, use_color)
    return _paint("✗", _RED, use_color)


def _foot_tafeela_label(foot: FootAnalysis, lang: Lang) -> str:
    actual = foot.actual_tafeela
    base = foot.base_tafeela
    if actual and base and actual != base:
        if lang == "ar":
            return f"{actual} [الأصل: {base}]"
        return f"{actual} [base: {base}]"
    return actual or base or ("تفعيلة" if lang == "ar" else "Foot")


def _foot_zihaf_label(foot: FootAnalysis, lang: Lang) -> str:
    return foot.zihaf_name_ar if lang == "ar" else (foot.zihaf_name_en or foot.zihaf_name_ar)


def _validate_options(lang: str, style: str) -> None:
    if lang not in ("ar", "en"):
        raise ValueError(f"Unsupported lang {lang!r}; expected 'ar' or 'en'.")
    if style not in ("pretty", "compact", "markdown"):
        raise ValueError(f"Unsupported style {style!r}; expected 'pretty', 'compact', or 'markdown'.")


def _format_shatr_pretty(
    shatr: ShatrAnalysis,
    title_ar: str,
    title_en: str,
    lang: Lang,
    use_color: bool,
) -> list[str]:
    lines: list[str] = []
    heading = title_ar if lang == "ar" else title_en
    lines.append(f"\n  {_paint(f'[{heading}]', _BOLD + _CYAN, use_color)}")
    if shatr.arudi_text:
        lbl = "الكتابة العروضية" if lang == "ar" else "Arudi"
        lines.append(f"    • {lbl}: {shatr.arudi_text}")
    if shatr.pattern:
        lbl = "التقطيع الثنائي" if lang == "ar" else "Pattern"
        lines.append(f"    • {lbl}: {shatr.pattern}")

    for foot in shatr.feet:
        sym = _foot_symbol(str(foot.status), use_color)
        tafeela_lbl = _foot_tafeela_label(foot, lang)
        zihaf_lbl = _foot_zihaf_label(foot, lang)
        arudi_chunk = f" «{foot.arudi_text}»" if foot.arudi_text else ""
        if str(foot.status) == "ok":
            pat_info = f"({foot.actual_segment})"
        elif foot.expected_pattern:
            exp_lbl = "المتوقع" if lang == "ar" else "expected"
            pat_info = f"({foot.actual_segment} | {exp_lbl}: {foot.expected_pattern})"
        else:
            pat_info = f"({foot.actual_segment})"

        foot_prefix = f"التفعيلة {foot.foot_index + 1}" if lang == "ar" else f"Foot {foot.foot_index + 1}"
        lines.append(f"    {sym} {foot_prefix}: {tafeela_lbl}{arudi_chunk} {pat_info} — {zihaf_lbl}")
    return lines


def _format_qafiyah_pretty(qafiyah: QafiyahAnalysis, lang: Lang, use_color: bool) -> list[str]:
    lines: list[str] = []
    heading = "علم القافية" if lang == "ar" else "Qafiyah (Rhyme)"
    lines.append(f"\n  {_paint(f'[{heading}]', _BOLD + _CYAN, use_color)}")

    haraka_lbl = _label_haraka(qafiyah.rawi_haraka, lang)
    if lang == "ar":
        lines.append(f"    • الروي: {qafiyah.rawi} ({haraka_lbl})")
        if qafiyah.wasl:
            lines.append(f"    • الوصل: {qafiyah.wasl}")
        if qafiyah.khuruj:
            lines.append(f"    • الخروج: {qafiyah.khuruj}")
        if qafiyah.ridf:
            lines.append(f"    • الردف: {qafiyah.ridf}")
        if qafiyah.tasees:
            dakhil_part = f" (الدخيل: {qafiyah.dakhil})" if qafiyah.dakhil else ""
            lines.append(f"    • التأسيس: {qafiyah.tasees}{dakhil_part}")
        elif qafiyah.dakhil:
            lines.append(f"    • الدخيل: {qafiyah.dakhil}")

        rhyme_cls = _label_rhyme_class(str(qafiyah.rhyme_classification), "ar")
        struct_part = f" — {qafiyah.structural_type_ar}" if qafiyah.structural_type_ar else ""
        lines.append(f"    • نوع القافية: {qafiyah.qafiyah_type_ar} ({rhyme_cls}){struct_part}")

        arudi_part = (
            f" / عروضياً: {qafiyah.qafiyah_arudi}"
            if qafiyah.qafiyah_arudi and qafiyah.qafiyah_arudi != qafiyah.qafiyah_text
            else ""
        )
        lines.append(f"    • مقطع القافية: {qafiyah.qafiyah_text}{arudi_part} [{qafiyah.qafiyah_pattern}]")
    else:
        lines.append(f"    • Rawi: {qafiyah.rawi} ({haraka_lbl})")
        if qafiyah.wasl:
            lines.append(f"    • Wasl: {qafiyah.wasl}")
        if qafiyah.khuruj:
            lines.append(f"    • Khuruj: {qafiyah.khuruj}")
        if qafiyah.ridf:
            lines.append(f"    • Ridf: {qafiyah.ridf}")
        if qafiyah.tasees:
            dakhil_part = f" (Dakhil: {qafiyah.dakhil})" if qafiyah.dakhil else ""
            lines.append(f"    • Ta'sees: {qafiyah.tasees}{dakhil_part}")
        elif qafiyah.dakhil:
            lines.append(f"    • Dakhil: {qafiyah.dakhil}")

        rhyme_cls = _label_rhyme_class(str(qafiyah.rhyme_classification), "en")
        struct_part = f" — {qafiyah.structural_type_en}" if qafiyah.structural_type_en else ""
        lines.append(f"    • Rhyme Type: {qafiyah.qafiyah_type_en} ({rhyme_cls}){struct_part}")

        arudi_part = (
            f" / arudi: {qafiyah.qafiyah_arudi}"
            if qafiyah.qafiyah_arudi and qafiyah.qafiyah_arudi != qafiyah.qafiyah_text
            else ""
        )
        lines.append(f"    • Qafiyah Span: {qafiyah.qafiyah_text}{arudi_part} [{qafiyah.qafiyah_pattern}]")

    # 6 classical movements (only print when populated)
    populated_movements: list[str] = []
    for attr, ar_lbl, en_lbl in _MOVEMENT_LABELS:
        val = getattr(qafiyah, attr, "")
        if val:
            lbl = ar_lbl if lang == "ar" else en_lbl
            populated_movements.append(f"{lbl}: {_label_haraka(val, lang)}")
    if populated_movements:
        mv_lbl = "الحركات" if lang == "ar" else "Movements"
        lines.append(f"    • {mv_lbl}: {' | '.join(populated_movements)}")

    return lines


def _format_alternatives_pretty(
    alternatives: list[MeterMatchCandidate], lang: Lang, use_color: bool
) -> list[str]:
    if not alternatives:
        return []
    lines: list[str] = []
    heading = "بدائل محتملة" if lang == "ar" else "Alternative Candidates"
    lines.append(f"\n  {_paint(f'[{heading}]', _DIM, use_color)}")
    for cand in alternatives:
        name = cand.meter_name_ar if lang == "ar" else (cand.meter_name_en or cand.meter_key)
        btype = _label_bahr_type(str(cand.bahr_type), lang)
        tier_str = _TIER_AR.get(str(cand.tier), str(cand.tier)) if lang == "ar" else str(cand.tier)
        pct = _format_pct(cand.score)
        tasri_tag = (" | تصريع" if lang == "ar" else " | tasri'") if cand.is_tasri else ""
        cost_tag = f" | تكلفة الزحاف: {cand.zihaf_cost}" if lang == "ar" else f" | zihaf_cost: {cand.zihaf_cost}"
        lines.append(f"    • {name} ({btype}, {tier_str}) — {pct}{cost_tag}{tasri_tag}")
    return lines


def _format_verse_pretty(verse: VerseAnalysis, lang: Lang, use_color: bool) -> str:
    lines: list[str] = []
    btype = _label_bahr_type(str(verse.bahr_type), lang)
    pct = _format_pct(verse.score)

    if lang == "ar":
        tasri_tag = " [تصريع]" if verse.is_tasri else ""
        header = (
            f"═══ [البيت {verse.verse_index + 1}] {verse.meter_name_ar} "
            f"({btype}) — {verse.meter_name_en}{tasri_tag} ═══"
        )
        lines.append(_paint(header, _BOLD + _CYAN, use_color))
        lines.append(f"• الصدر: {verse.sadr_text}")
        if verse.ajuz_text:
            lines.append(f"• العجز: {verse.ajuz_text}")
        if verse.standard_pattern:
            lines.append(f"• النمط العروضي القياسي: {verse.standard_pattern}")
        status_raw = "صحيح موزون" if verse.is_valid else "مكسور أو به خلل"
        status_str = _paint(status_raw, _GREEN if verse.is_valid else _RED, use_color)
        lines.append(f"• درجة التوافق: {pct} | الحالة: {status_str}")
    else:
        tasri_tag = " [Tasri']" if verse.is_tasri else ""
        header = (
            f"=== [Verse {verse.verse_index + 1}] {verse.meter_name_en} "
            f"({btype}) — {verse.meter_name_ar}{tasri_tag} ==="
        )
        lines.append(_paint(header, _BOLD + _CYAN, use_color))
        lines.append(f"• Sadr: {verse.sadr_text}")
        if verse.ajuz_text:
            lines.append(f"• Ajuz: {verse.ajuz_text}")
        if verse.standard_pattern:
            lines.append(f"• Standard Pattern: {verse.standard_pattern}")
        status_raw = "Sound" if verse.is_valid else "Broken"
        status_str = _paint(status_raw, _GREEN if verse.is_valid else _RED, use_color)
        lines.append(f"• Confidence: {pct} | Status: {status_str}")

    if verse.sadr:
        lines.extend(_format_shatr_pretty(verse.sadr, "تقطيع الصدر", "Sadr Scansion", lang, use_color))

    if verse.ajuz:
        lines.extend(_format_shatr_pretty(verse.ajuz, "تقطيع العجز", "Ajuz Scansion", lang, use_color))

    if verse.errors:
        err_heading = "الأخطاء والملاحظات" if lang == "ar" else "Errors & Diagnostics"
        lines.append(f"\n  {_paint(f'[{err_heading}]', _BOLD + _RED, use_color)}")
        for err in verse.errors:
            lines.append(f"    {_paint('!', _RED, use_color)} {err}")

    if verse.qafiyah and verse.qafiyah.rawi:
        lines.extend(_format_qafiyah_pretty(verse.qafiyah, lang, use_color))

    if verse.alternatives:
        lines.extend(_format_alternatives_pretty(verse.alternatives, lang, use_color))

    return "\n".join(lines)


def _format_verse_compact(verse: VerseAnalysis, lang: Lang, use_color: bool) -> str:
    btype = _label_bahr_type(str(verse.bahr_type), lang)
    pct = _format_pct(verse.score)
    status_sym = _paint("✓", _GREEN, use_color) if verse.is_valid else _paint("✗", _RED, use_color)
    meter_name = verse.meter_name_ar if lang == "ar" else verse.meter_name_en
    tasri = (" [تصريع]" if lang == "ar" else " [Tasri']") if verse.is_tasri else ""
    text_pair = f"{verse.sadr_text} ... {verse.ajuz_text}" if verse.ajuz_text else verse.sadr_text

    lines = [f"[{verse.verse_index + 1}] {status_sym} {meter_name} ({btype}) {pct}{tasri} | {text_pair}"]

    foot_parts: list[str] = []
    if verse.sadr and verse.sadr.feet:
        sadr_f = " ".join(
            f"{_foot_symbol(str(f.status), use_color)}{f.actual_tafeela or f.base_tafeela}({f.actual_segment})"
            for f in verse.sadr.feet
        )
        foot_parts.append(sadr_f)
    if verse.ajuz and verse.ajuz.feet:
        ajuz_f = " ".join(
            f"{_foot_symbol(str(f.status), use_color)}{f.actual_tafeela or f.base_tafeela}({f.actual_segment})"
            for f in verse.ajuz.feet
        )
        foot_parts.append(ajuz_f)
    if foot_parts:
        lines.append("    " + "  ||  ".join(foot_parts))

    meta_parts: list[str] = []
    if verse.qafiyah and verse.qafiyah.rawi:
        rawi_lbl = "الروي" if lang == "ar" else "Rawi"
        q_type = verse.qafiyah.qafiyah_type_ar if lang == "ar" else verse.qafiyah.qafiyah_type_en
        meta_parts.append(f"{rawi_lbl}: {verse.qafiyah.rawi} ({q_type})")
    if verse.errors:
        err_lbl = "أخطاء" if lang == "ar" else "Errors"
        meta_parts.append(f"{err_lbl}: {'; '.join(verse.errors)}")
    if verse.alternatives:
        alt_lbl = "بدائل" if lang == "ar" else "Alts"
        alt_names = ", ".join(
            f"{c.meter_name_ar if lang == 'ar' else (c.meter_name_en or c.meter_key)}({_format_pct(c.score)})"
            for c in verse.alternatives
        )
        meta_parts.append(f"{alt_lbl}: {alt_names}")
    if meta_parts:
        lines.append("    " + " | ".join(meta_parts))

    return "\n".join(lines)


def _format_shatr_markdown(shatr: ShatrAnalysis, title_ar: str, title_en: str, lang: Lang) -> list[str]:
    lines: list[str] = []
    heading = title_ar if lang == "ar" else title_en
    lines.append(f"\n#### {heading}\n")
    if shatr.arudi_text:
        lbl = "الكتابة العروضية" if lang == "ar" else "Arudi"
        lines.append(f"- **{lbl}:** `{shatr.arudi_text}`")
    if shatr.pattern:
        lbl = "النمط" if lang == "ar" else "Pattern"
        lines.append(f"- **{lbl}:** `{shatr.pattern}`")

    if shatr.feet:
        lines.append("")
        if lang == "ar":
            lines.append("| # | التفعيلة | الأصل | النمط | النص العروضي | الزحاف / العلة | الحالة |")
        else:
            lines.append("| # | Foot | Base | Pattern | Arudi | Zihaf / 'Ilah | Status |")
        lines.append("|---:|---|---|---|---|---|---|")
        for foot in shatr.feet:
            sym = _foot_symbol(str(foot.status), use_color=False)
            actual = foot.actual_tafeela or foot.base_tafeela or "-"
            base = foot.base_tafeela or "-"
            pat = (
                f"`{foot.actual_segment}`"
                if str(foot.status) == "ok" or not foot.expected_pattern
                else f"`{foot.actual_segment}` (≠ `{foot.expected_pattern}`)"
            )
            arudi_cell = foot.arudi_text or "-"
            zihaf_cell = _foot_zihaf_label(foot, lang)
            row = (
                f"| {foot.foot_index + 1} | {actual} | {base} | {pat} "
                f"| {arudi_cell} | {zihaf_cell} | {sym} `{foot.status}` |"
            )
            lines.append(row)
    return lines


def _format_qafiyah_markdown(qafiyah: QafiyahAnalysis, lang: Lang) -> list[str]:
    heading = "علم القافية" if lang == "ar" else "Qafiyah (Rhyme)"
    lines = [f"\n#### {heading}\n"]
    haraka_lbl = _label_haraka(qafiyah.rawi_haraka, lang)

    if lang == "ar":
        lines.append(f"- **الروي:** {qafiyah.rawi} ({haraka_lbl})")
        if qafiyah.wasl:
            lines.append(f"- **الوصل:** {qafiyah.wasl}")
        if qafiyah.khuruj:
            lines.append(f"- **الخروج:** {qafiyah.khuruj}")
        if qafiyah.ridf:
            lines.append(f"- **الردف:** {qafiyah.ridf}")
        if qafiyah.tasees:
            lines.append(f"- **التأسيس:** {qafiyah.tasees}")
        if qafiyah.dakhil:
            lines.append(f"- **الدخيل:** {qafiyah.dakhil}")
        rhyme_cls = _label_rhyme_class(str(qafiyah.rhyme_classification), "ar")
        struct_part = f" — {qafiyah.structural_type_ar}" if qafiyah.structural_type_ar else ""
        lines.append(f"- **نوع القافية:** {qafiyah.qafiyah_type_ar} ({rhyme_cls}){struct_part}")
        lines.append(f"- **مقطع القافية:** {qafiyah.qafiyah_text} (`{qafiyah.qafiyah_pattern}`)")
        if qafiyah.qafiyah_arudi:
            lines.append(f"- **القافية عروضياً:** `{qafiyah.qafiyah_arudi}`")
    else:
        lines.append(f"- **Rawi:** {qafiyah.rawi} ({haraka_lbl})")
        if qafiyah.wasl:
            lines.append(f"- **Wasl:** {qafiyah.wasl}")
        if qafiyah.khuruj:
            lines.append(f"- **Khuruj:** {qafiyah.khuruj}")
        if qafiyah.ridf:
            lines.append(f"- **Ridf:** {qafiyah.ridf}")
        if qafiyah.tasees:
            lines.append(f"- **Ta'sees:** {qafiyah.tasees}")
        if qafiyah.dakhil:
            lines.append(f"- **Dakhil:** {qafiyah.dakhil}")
        rhyme_cls = _label_rhyme_class(str(qafiyah.rhyme_classification), "en")
        struct_part = f" — {qafiyah.structural_type_en}" if qafiyah.structural_type_en else ""
        lines.append(f"- **Rhyme Type:** {qafiyah.qafiyah_type_en} ({rhyme_cls}){struct_part}")
        lines.append(f"- **Qafiyah Span:** {qafiyah.qafiyah_text} (`{qafiyah.qafiyah_pattern}`)")
        if qafiyah.qafiyah_arudi:
            lines.append(f"- **Qafiyah (Arudi):** `{qafiyah.qafiyah_arudi}`")

    mvs: list[str] = []
    for attr, ar_lbl, en_lbl in _MOVEMENT_LABELS:
        val = getattr(qafiyah, attr, "")
        if val:
            mvs.append(f"{ar_lbl if lang == 'ar' else en_lbl}: {_label_haraka(val, lang)}")
    if mvs:
        mv_lbl = "الحركات" if lang == "ar" else "Movements"
        lines.append(f"- **{mv_lbl}:** {', '.join(mvs)}")

    return lines


def _format_verse_markdown(verse: VerseAnalysis, lang: Lang) -> str:
    btype = _label_bahr_type(str(verse.bahr_type), lang)
    pct = _format_pct(verse.score)

    if lang == "ar":
        tasri_tag = " — تصريع" if verse.is_tasri else ""
        lines = [f"### البيت {verse.verse_index + 1}: {verse.meter_name_ar} ({btype}){tasri_tag}\n"]
        lines.append(f"- **الصدر:** {verse.sadr_text}")
        if verse.ajuz_text:
            lines.append(f"- **العجز:** {verse.ajuz_text}")
        if verse.standard_pattern:
            lines.append(f"- **النمط القياسي:** `{verse.standard_pattern}`")
        status_str = "صحيح موزون" if verse.is_valid else "مكسور أو به خلل"
        lines.append(f"- **درجة التوافق:** {pct} | **الحالة:** {status_str}")
    else:
        tasri_tag = " — Tasri'" if verse.is_tasri else ""
        lines = [f"### Verse {verse.verse_index + 1}: {verse.meter_name_en} ({btype}){tasri_tag}\n"]
        lines.append(f"- **Sadr:** {verse.sadr_text}")
        if verse.ajuz_text:
            lines.append(f"- **Ajuz:** {verse.ajuz_text}")
        if verse.standard_pattern:
            lines.append(f"- **Standard Pattern:** `{verse.standard_pattern}`")
        status_str = "Sound" if verse.is_valid else "Broken"
        lines.append(f"- **Confidence:** {pct} | **Status:** {status_str}")

    if verse.sadr:
        lines.extend(_format_shatr_markdown(verse.sadr, "تقطيع الصدر", "Sadr Scansion", lang))
    if verse.ajuz:
        lines.extend(_format_shatr_markdown(verse.ajuz, "تقطيع العجز", "Ajuz Scansion", lang))

    if verse.errors:
        heading = "الأخطاء والملاحظات" if lang == "ar" else "Errors & Diagnostics"
        lines.append(f"\n#### {heading}\n")
        for err in verse.errors:
            lines.append(f"- {err}")

    if verse.qafiyah and verse.qafiyah.rawi:
        lines.extend(_format_qafiyah_markdown(verse.qafiyah, lang))

    if verse.alternatives:
        heading = "بدائل محتملة" if lang == "ar" else "Alternative Candidates"
        lines.append(f"\n#### {heading}\n")
        if lang == "ar":
            lines.append("| البحر | النوع | الطبقة | التوافق | تكلفة الزحاف |")
        else:
            lines.append("| Meter | Variation | Tier | Score | Zihaf Cost |")
        lines.append("|---|---|---|---:|---:|")
        for cand in verse.alternatives:
            cname = cand.meter_name_ar if lang == "ar" else (cand.meter_name_en or cand.meter_key)
            cbtype = _label_bahr_type(str(cand.bahr_type), lang)
            ctier = _TIER_AR.get(str(cand.tier), str(cand.tier)) if lang == "ar" else str(cand.tier)
            lines.append(f"| {cname} | {cbtype} | {ctier} | {_format_pct(cand.score)} | {cand.zihaf_cost} |")

    return "\n".join(lines)


def _format_rhyme_faults_pretty(faults: list[RhymeFault], lang: Lang, use_color: bool) -> list[str]:
    if not faults:
        return []
    heading = "عيوب القافية" if lang == "ar" else "Rhyme Faults"
    lines = [f"\n{_paint(f'[{heading}]', _BOLD + _YELLOW, use_color)}"]
    for fault in faults:
        sev_code = _RED if fault.severity == "error" else _YELLOW
        sev_tag = _paint(f"[{fault.severity.upper()}]", sev_code, use_color)
        v_nums = ", ".join(str(i + 1) for i in fault.verse_indices)
        if lang == "ar":
            desc = f" — {fault.description_ar}" if fault.description_ar else ""
            lines.append(f"  {sev_tag} {fault.name_ar} (أبيات: {v_nums}){desc}")
        else:
            desc = f" — {fault.description_en}" if fault.description_en else ""
            lines.append(f"  {sev_tag} {fault.name_en} (verses: {v_nums}){desc}")
    return lines


def format_verse_report(
    verse: VerseAnalysis,
    *,
    lang: Lang = "ar",
    style: Style = "pretty",
    color: bool | None = None,
) -> str:
    """Format a single verse analysis into a readable prosodic report."""
    _validate_options(lang, style)
    use_color = _resolve_color(color, style)

    if style == "markdown":
        return _format_verse_markdown(verse, lang)
    if style == "compact":
        return _format_verse_compact(verse, lang, use_color)
    return _format_verse_pretty(verse, lang, use_color)


def format_poem_report(
    poem: PoemAnalysis,
    *,
    lang: Lang = "ar",
    style: Style = "pretty",
    color: bool | None = None,
) -> str:
    """Format a complete poem analysis into an executive prosodic report."""
    _validate_options(lang, style)
    use_color = _resolve_color(color, style)
    btype = _label_bahr_type(str(poem.bahr_type), lang)
    avg_pct = _format_pct(poem.average_score)

    if style == "markdown":
        if lang == "ar":
            lines = [f"## تقرير التحليل العروضي الشامل: {poem.meter_name_ar}\n"]
            lines.append(f"- **البحر المكتشف:** {poem.meter_name_ar} ({poem.meter_name_en}) — {btype}")
            lines.append(f"- **عدد الأبيات:** {poem.total_verses} | **الأبيات السليمة:** {poem.valid_verses_count}")
            lines.append(f"- **متوسط التوافق العروضي:** {avg_pct}")
            homo = "تام ومتجانس" if poem.is_homogeneous else "متفاوت / متعدد البحور"
            lines.append(f"- **وحدة البحر:** {homo}")
            if poem.dominant_rawi:
                lines.append(f"- **حرف الروي السائد:** {poem.dominant_rawi}")
            if poem.has_tasri:
                lines.append("- **التصريع:** موجود في مطلع القصيدة")
        else:
            lines = [f"## Prosodic Analysis Report: {poem.meter_name_en}\n"]
            lines.append(f"- **Detected Meter:** {poem.meter_name_en} ({poem.meter_name_ar}) — {btype}")
            lines.append(f"- **Verses:** {poem.valid_verses_count}/{poem.total_verses} valid")
            lines.append(f"- **Average Confidence:** {avg_pct}")
            homo = "Homogeneous" if poem.is_homogeneous else "Mixed meters"
            lines.append(f"- **Meter Consistency:** {homo}")
            if poem.dominant_rawi:
                lines.append(f"- **Dominant Rawi:** {poem.dominant_rawi}")
            if poem.has_tasri:
                lines.append("- **Tasri':** Present in opening verse")

        if poem.rhyme_faults:
            heading = "عيوب القافية" if lang == "ar" else "Rhyme Faults"
            lines.append(f"\n### {heading}\n")
            if lang == "ar":
                lines.append("| العيب | الخطورة | الأبيات | الوصف |")
            else:
                lines.append("| Fault | Severity | Verses | Description |")
            lines.append("|---|---|---|---|")
            for f in poem.rhyme_faults:
                fname = f.name_ar if lang == "ar" else f.name_en
                fdesc = f.description_ar if lang == "ar" else f.description_en
                v_nums = ", ".join(str(i + 1) for i in f.verse_indices)
                lines.append(f"| {fname} | `{f.severity}` | {v_nums} | {fdesc} |")

        for v in poem.verses:
            lines.append("")
            lines.append(_format_verse_markdown(v, lang))

        return "\n".join(lines)

    if style == "compact":
        meter_name = poem.meter_name_ar if lang == "ar" else poem.meter_name_en
        rawi_part = f" | {'الروي' if lang == 'ar' else 'Rawi'}: {poem.dominant_rawi}" if poem.dominant_rawi else ""
        tasri_part = (" | [تصريع]" if lang == "ar" else " | [Tasri']") if poem.has_tasri else ""
        homo_part = (
            ("متجانس" if poem.is_homogeneous else "متعدد البحور")
            if lang == "ar"
            else ("homogeneous" if poem.is_homogeneous else "mixed")
        )
        lines = [
            f"{meter_name} ({btype}) | {poem.valid_verses_count}/{poem.total_verses} "
            f"| {avg_pct} | {homo_part}{rawi_part}{tasri_part}"
        ]
        if poem.rhyme_faults:
            fault_lbl = "عيوب القافية" if lang == "ar" else "Rhyme faults"
            fault_items = ", ".join(
                f"{f.name_ar if lang == 'ar' else f.name_en}({','.join(str(i + 1) for i in f.verse_indices)})"
                for f in poem.rhyme_faults
            )
            lines.append(f"  {_paint(f'{fault_lbl}:', _YELLOW, use_color)} {fault_items}")
        for v in poem.verses:
            lines.append(_format_verse_compact(v, lang, use_color))
        return "\n".join(lines)

    # Pretty style — RTL-safe horizontal banners (no fragile fixed-width box borders)
    rule = "═" * 64
    if lang == "ar":
        title = f"  تقرير التحليل العروضي الشامل — {poem.meter_name_ar} ({btype})"
        lines = [
            _paint(rule, _CYAN, use_color),
            _paint(title, _BOLD + _CYAN, use_color),
            _paint(rule, _CYAN, use_color),
            f"• البحر المكتشف: {poem.meter_name_ar} ({poem.meter_name_en}) — {btype}",
            f"• عدد الأبيات: {poem.total_verses} | الأبيات السليمة: {poem.valid_verses_count}",
            f"• متوسط التوافق العروضي: {avg_pct}",
            f"• وحدة البحر: {'تام ومتجانس' if poem.is_homogeneous else 'متفاوت / متعدد البحور'}",
        ]
        if poem.dominant_rawi:
            lines.append(f"• حرف الروي السائد: {poem.dominant_rawi}")
        if poem.has_tasri:
            lines.append("• التصريع: موجود في مطلع القصيدة")
    else:
        title = f"  Prosodic Analysis Report — {poem.meter_name_en} ({btype})"
        lines = [
            _paint(rule, _CYAN, use_color),
            _paint(title, _BOLD + _CYAN, use_color),
            _paint(rule, _CYAN, use_color),
            f"• Detected Meter: {poem.meter_name_en} ({poem.meter_name_ar}) — {btype}",
            f"• Total Verses: {poem.total_verses} | Valid Verses: {poem.valid_verses_count}",
            f"• Average Confidence: {avg_pct}",
            f"• Consistency: {'Homogeneous' if poem.is_homogeneous else 'Mixed meters'}",
        ]
        if poem.dominant_rawi:
            lines.append(f"• Dominant Rawi: {poem.dominant_rawi}")
        if poem.has_tasri:
            lines.append("• Tasri': Present in opening verse")

    if poem.rhyme_faults:
        lines.extend(_format_rhyme_faults_pretty(poem.rhyme_faults, lang, use_color))

    lines.append("\n" + "─" * 64 + "\n")

    for v in poem.verses:
        lines.append(_format_verse_pretty(v, lang, use_color))
        lines.append("")

    return "\n".join(lines)


__all__ = [
    "Lang",
    "Style",
    "format_poem_report",
    "format_verse_report",
]

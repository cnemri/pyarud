"""
Prosodic Feet (Tafeelat / التفاعيل العروضية) for PyArud.

Defines the 10 fundamental classical Arabic prosodic feet (التفاعيل العشر) built from:
- Asbab (الأسباب): Sabab Khafif (10), Sabab Thaqeel (11)
- Awtad (الأوتاد): Watad Majmu' (110), Watad Mafruq (101)
- Fawasil (الفواصل): Fasilah Sughra (1110), Fasilah Kubra (11110)

Includes the authoritative mapping ``TAFEELA_FORM_NAMES_AR`` from ``(base_tafeela, rule)``
to the resulting classical Arabic surface foot name (e.g. ``مفاعلتن + Qataf -> فعولن``).
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import ClassVar

from ..core.constants import SUKUN
from .zihaf import (
    Akal,
    Asab,
    BaseEllahZehaf,
    Edmaar,
    Kaff,
    Khabal,
    Khaban,
    Khazal,
    Nakas,
    Qabadh,
    Shakal,
    Tay,
    Thalm,
    Tharm,
    Waqas,
)

SUKUN_CHAR = SUKUN

# Authoritative Farahidian surface Arabic foot names:
# (base_tafeela_en, rule_class_name) -> actual_tafeela_ar
TAFEELA_FORM_NAMES_AR: dict[tuple[str, str], str] = {
    # 1. Fawlon (فعولن - 11010)
    ("Fawlon", "NoZehafNorEllah"): "فعولن",
    ("Fawlon", "Qabadh"): "فعولُ",
    ("Fawlon", "Thalm"): "فَعْلُنْ",
    ("Fawlon", "Tharm"): "فَعْلُ",
    ("Fawlon", "Hadhf"): "فَعَلْ",
    ("Fawlon", "Qasar"): "فعولْ",
    ("Fawlon", "Batr"): "فَعْ",
    # 2. Faelon (فاعلن - 10110)
    ("Faelon", "NoZehafNorEllah"): "فاعلن",
    ("Faelon", "Khaban"): "فَعِلُنْ",
    ("Faelon", "Qataa"): "فَعْلُنْ",
    ("Faelon", "Tasheeth"): "فَعْلُنْ",
    ("Faelon", "Tatheel"): "فاعلانْ",
    ("Faelon", "TatheelAndKhaban"): "فَعِلَانْ",
    ("Faelon", "Tarfeel"): "فاعلاتن",
    ("Faelon", "TarfeelAndKhaban"): "فَعِلَاتُنْ",
    # 3. Mafaeelon (مفاعيلن - 1101010)
    ("Mafaeelon", "NoZehafNorEllah"): "مفاعيلن",
    ("Mafaeelon", "Qabadh"): "مفاعلن",
    ("Mafaeelon", "Kaff"): "مفاعيلُ",
    ("Mafaeelon", "Hadhf"): "فعولن",
    ("Mafaeelon", "Qasar"): "مفاعيلْ",
    # 4. Mustafelon (مستفعلن - 1010110)
    ("Mustafelon", "NoZehafNorEllah"): "مستفعلن",
    ("Mustafelon", "Khaban"): "مفاعلن",
    ("Mustafelon", "Tay"): "مفتعلن",
    ("Mustafelon", "Khabal"): "فَعَلَتُنْ",
    ("Mustafelon", "Qataa"): "مفعولن",
    ("Mustafelon", "KhabanAndQataa"): "فعولن",
    ("Mustafelon", "Tatheel"): "مستفعلانْ",
    ("Mustafelon", "TatheelAndKhaban"): "مُتَفْعِلَانْ",
    ("Mustafelon", "TatheelAndTay"): "مُفْتَعِلَانْ",
    # 5. Mutafaelon (متفاعلن - 1110110)
    ("Mutafaelon", "NoZehafNorEllah"): "متفاعلن",
    ("Mutafaelon", "Edmaar"): "مُتْفَاعِلُنْ",
    ("Mutafaelon", "Waqas"): "مفاعلن",
    ("Mutafaelon", "Khazal"): "مُتْفَعِلُنْ",
    ("Mutafaelon", "Qataa"): "مُتَفَاعِلْ",
    ("Mutafaelon", "QataaAndEdmaar"): "مُتْفَاعِلْ",
    ("Mutafaelon", "Hathath"): "فَعِلُنْ",
    ("Mutafaelon", "HathathAndEdmaar"): "فَعْلُنْ",
    ("Mutafaelon", "Tatheel"): "متفاعلانْ",
    ("Mutafaelon", "TatheelAndEdmaar"): "مُتْفَاعِلَانْ",
    ("Mutafaelon", "Tarfeel"): "متفاعلاتن",
    ("Mutafaelon", "TarfeelAndEdmaar"): "مُتْفَاعِلَاتُنْ",
    # 6. Mafaelaton (مفاعلتن - 1101110)
    ("Mafaelaton", "NoZehafNorEllah"): "مفاعلتن",
    ("Mafaelaton", "Asab"): "مفاعيلن",
    ("Mafaelaton", "Akal"): "مفاعلن",
    ("Mafaelaton", "Nakas"): "مفاعيلُ",
    ("Mafaelaton", "Qataf"): "فعولن",
    # 7. Mafoolato (مفعولاتُ - 1010101)
    ("Mafoolato", "NoZehafNorEllah"): "مفعولاتُ",
    ("Mafoolato", "Khaban"): "مفاعيلُ",
    ("Mafoolato", "Tay"): "فاعلاتُ",
    ("Mafoolato", "Khabal"): "فَعِلَاتُ",
    ("Mafoolato", "Kasf"): "مفعولن",
    ("Mafoolato", "Waqf"): "مفعولانْ",
    ("Mafoolato", "TayAndKasf"): "فاعلن",
    ("Mafoolato", "KhabalAndKasf"): "فَعِلُنْ",
    ("Mafoolato", "WaqfAndTay"): "فاعلانْ",
    ("Mafoolato", "Salam"): "فَعْلُنْ",
    # 8. Fae_laton (فاعِ لاتن - 1011010)
    ("Fae_laton", "NoZehafNorEllah"): "فاعِ لاتن",
    ("Fae_laton", "Kaff"): "فاعِ لاتُ",
    ("Fae_laton", "Qasar"): "فاعِ لاتْ",
    # 9. Mustafe_lon (مستفعِ لن - 1010110)
    ("Mustafe_lon", "NoZehafNorEllah"): "مستفعِ لن",
    ("Mustafe_lon", "Khaban"): "مفاعلن",
    ("Mustafe_lon", "Kaff"): "مستفعِ لُ",
    ("Mustafe_lon", "Shakal"): "مفاعلُ",
    ("Mustafe_lon", "Qasar"): "مفعولن",
    ("Mustafe_lon", "KhabanAndQasar"): "فعولن",
    # 10. Faelaton (فاعلاتن - 1011010)
    ("Faelaton", "NoZehafNorEllah"): "فاعلاتن",
    ("Faelaton", "Khaban"): "فَعِلَاتُنْ",
    ("Faelaton", "Kaff"): "فاعلاتُ",
    ("Faelaton", "Shakal"): "فَعِلَاتُ",
    ("Faelaton", "Hadhf"): "فاعلن",
    ("Faelaton", "HadhfAndKhaban"): "فَعِلُنْ",
    ("Faelaton", "Qasar"): "فاعلاتْ",
    ("Faelaton", "KhabanAndQasar"): "فَعِلَاتْ",
    ("Faelaton", "Tasbeegh"): "فاعلاتانْ",
    ("Faelaton", "TasbeeghAndKhaban"): "فَعِلَاتَانْ",
    ("Faelaton", "Batr"): "فَعْلُنْ",
    ("Faelaton", "Tasheeth"): "مفعولن",
}


def resolve_actual_tafeela_name(
    base_tafeela_en: str,
    rule_cls_name: str,
    fallback_ar: str,
) -> str:
    """Resolve the classical Arabic surface form name for ``(base_tafeela, rule)``."""
    return TAFEELA_FORM_NAMES_AR.get((base_tafeela_en, rule_cls_name), fallback_ar)


class Tafeela:
    """Immutable, hashable base class for an Arabic prosodic foot (تفعيلة)."""

    name: ClassVar[str] = ""
    name_en: ClassVar[str] = ""
    base_pattern: ClassVar[str] = ""
    ending_unit_default: ClassVar[str] = "other"  # "watad_majmu", "sabab_khafif", "watad_mafruq", "other"
    allowed_zehafs: ClassVar[tuple[type[BaseEllahZehaf], ...]] = ()

    __slots__ = (
        "_pattern",
        "_pattern_str",
        "_original_pattern",
        "_ending_unit",
        "_applied_rule",
        "_actual_name",
    )

    def __init__(
        self,
        *,
        _pattern: tuple[int, ...] | None = None,
        _ending_unit: str | None = None,
        _applied_rule: type[BaseEllahZehaf] | None = None,
        _actual_name: str | None = None,
    ) -> None:
        orig = tuple(int(d) for d in self.base_pattern)
        pat = orig if _pattern is None else _pattern
        self._original_pattern: tuple[int, ...] = orig
        self._pattern: tuple[int, ...] = pat
        self._pattern_str: str = "".join(str(b) for b in pat)
        self._ending_unit: str = self.ending_unit_default if _ending_unit is None else _ending_unit
        self._applied_rule: type[BaseEllahZehaf] | None = _applied_rule
        self._actual_name: str = self.name if _actual_name is None else _actual_name

    @property
    def original_pattern(self) -> tuple[int, ...]:
        return self._original_pattern

    @property
    def pattern(self) -> tuple[int, ...]:
        return self._pattern

    @property
    def pattern_str(self) -> str:
        return self._pattern_str

    @property
    def pattern_int(self) -> int:
        """Legacy integer representation of the binary pattern (read-only)."""
        return int(self._pattern_str) if self._pattern_str else 0

    @property
    def ending_unit(self) -> str:
        return self._ending_unit

    @property
    def applied_ella_zehaf_class(self) -> type[BaseEllahZehaf] | None:
        return self._applied_rule

    @property
    def actual_name(self) -> str:
        """Surface Arabic name after applying Zihaf/'Ilah (e.g. 'فعولن' for مقطوفة مفاعلتن)."""
        return self._actual_name

    def clone(self) -> Tafeela:
        """Fast shallow copy of this immutable foot."""
        return self.__class__(
            _pattern=self._pattern,
            _ending_unit=self._ending_unit,
            _applied_rule=self._applied_rule,
            _actual_name=self._actual_name,
        )

    def with_deleted(self, index: int, *, ending_unit: str | None = None) -> Tafeela:
        """Return a new Tafeela with the bit at ``index`` removed."""
        if not (0 <= index < len(self._pattern)):
            raise AssertionError(f"Index {index} out of bounds for {self._pattern_str}")
        new_pat = self._pattern[:index] + self._pattern[index + 1 :]
        return self.__class__(
            _pattern=new_pat,
            _ending_unit=self._ending_unit if ending_unit is None else ending_unit,
            _applied_rule=self._applied_rule,
            _actual_name=self._actual_name,
        )

    def with_edited(self, index: int, bit: int, *, ending_unit: str | None = None) -> Tafeela:
        """Return a new Tafeela with the bit at ``index`` replaced by ``bit``."""
        if not (0 <= index < len(self._pattern)):
            raise AssertionError(f"Index {index} out of bounds for {self._pattern_str}")
        new_pat = self._pattern[:index] + (bit,) + self._pattern[index + 1 :]
        return self.__class__(
            _pattern=new_pat,
            _ending_unit=self._ending_unit if ending_unit is None else ending_unit,
            _applied_rule=self._applied_rule,
            _actual_name=self._actual_name,
        )

    def with_appended(self, bits: tuple[int, ...], *, ending_unit: str | None = None) -> Tafeela:
        """Return a new Tafeela with ``bits`` appended to the end."""
        return self.__class__(
            _pattern=self._pattern + bits,
            _ending_unit=self._ending_unit if ending_unit is None else ending_unit,
            _applied_rule=self._applied_rule,
            _actual_name=self._actual_name,
        )

    def with_pattern(
        self,
        new_pattern: tuple[int, ...],
        *,
        ending_unit: str | None = None,
    ) -> Tafeela:
        """Return a new Tafeela with an explicit pattern tuple."""
        return self.__class__(
            _pattern=new_pattern,
            _ending_unit=self._ending_unit if ending_unit is None else ending_unit,
            _applied_rule=self._applied_rule,
            _actual_name=self._actual_name,
        )

    def with_applied_rule(self, rule_cls: type[BaseEllahZehaf] | None) -> Tafeela:
        """Return a new Tafeela stamped with ``rule_cls`` and resolved ``actual_name``."""
        rule_name = rule_cls.__name__ if rule_cls is not None else "NoZehafNorEllah"
        resolved = resolve_actual_tafeela_name(self.name_en, rule_name, self.name)
        return self.__class__(
            _pattern=self._pattern,
            _ending_unit=self._ending_unit,
            _applied_rule=rule_cls,
            _actual_name=resolved,
        )

    def all_zehaf_tafeela_forms(
        self,
        extra_zehafs: Sequence[type[BaseEllahZehaf]] = (),
    ) -> list[Tafeela]:
        """Generate all permissible modified forms of this foot through its allowed Zihafat."""
        forms: list[Tafeela] = [self]
        seen_classes: set[type[BaseEllahZehaf]] = set()
        for zehaf_class in (*self.allowed_zehafs, *extra_zehafs):
            if zehaf_class in seen_classes:
                continue
            seen_classes.add(zehaf_class)
            try:
                zehaf = zehaf_class(self)
                forms.append(zehaf.modified_tafeela)
            except AssertionError:
                continue
        return forms

    def __str__(self) -> str:
        return self._pattern_str

    def __repr__(self) -> str:
        return f"{self._actual_name}({self._pattern_str})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Tafeela):
            return (
                self._pattern == other._pattern
                and self.name == other.name
                and self._applied_rule == other._applied_rule
            )
        return False

    def __hash__(self) -> int:
        return hash((self.name, self._pattern, self._applied_rule))


class Fawlon(Tafeela):
    """فعولن (11010): Watad Majmu' (110) + Sabab Khafif (10)."""

    name = "فعولن"
    name_en = "Fawlon"
    base_pattern = "11010"
    ending_unit_default = "sabab_khafif"
    allowed_zehafs = (Qabadh, Thalm, Tharm)


class Faelon(Tafeela):
    """فاعلن (10110): Sabab Khafif (10) + Watad Majmu' (110)."""

    name = "فاعلن"
    name_en = "Faelon"
    base_pattern = "10110"
    ending_unit_default = "watad_majmu"
    # Note: Qataa (فَعْلُنْ = 1010) in Al-Mutadarak/Al-Khabab is meter-scoped, NOT a global Faelon zihaf.
    allowed_zehafs = (Khaban,)


class Mafaeelon(Tafeela):
    """مفاعيلن (1101010): Watad Majmu' (110) + 2 Sabab Khafif (10 10)."""

    name = "مفاعيلن"
    name_en = "Mafaeelon"
    base_pattern = "1101010"
    ending_unit_default = "sabab_khafif"
    allowed_zehafs = (Qabadh, Kaff)


class Mustafelon(Tafeela):
    """مستفعلن (1010110): 2 Sabab Khafif (10 10) + Watad Majmu' (110)."""

    name = "مستفعلن"
    name_en = "Mustafelon"
    base_pattern = "1010110"
    ending_unit_default = "watad_majmu"
    allowed_zehafs = (Khaban, Tay, Khabal)


class Mutafaelon(Tafeela):
    """متفاعلن (1110110): Fasilah Sughra (1110) + Watad Majmu' (110)."""

    name = "متفاعلن"
    name_en = "Mutafaelon"
    base_pattern = "1110110"
    ending_unit_default = "watad_majmu"
    allowed_zehafs = (Edmaar, Waqas, Khazal)


class Mafaelaton(Tafeela):
    """مفاعلتن (1101110): Watad Majmu' (110) + Fasilah Sughra (1110)."""

    name = "مفاعلتن"
    name_en = "Mafaelaton"
    base_pattern = "1101110"
    ending_unit_default = "sabab_khafif"
    allowed_zehafs = (Asab, Akal, Nakas)


class Mafoolato(Tafeela):
    """مفعولاتُ (1010101): 2 Sabab Khafif (10 10) + Watad Mafruq (101)."""

    name = "مفعولات"
    name_en = "Mafoolato"
    base_pattern = "1010101"
    ending_unit_default = "watad_mafruq"
    # Note: Kasf (101010) is an 'Ilah (Arud/Darb only), strictly forbidden in Hashw!
    allowed_zehafs = (Khaban, Tay, Khabal)


class Fae_laton(Tafeela):
    """فاعِ لاتن (1011010): Watad Mafruq (101) + 2 Sabab Khafif (10 10)."""

    name = "فاع لاتن"
    name_en = "Fae_laton"
    base_pattern = "1011010"
    ending_unit_default = "sabab_khafif"
    allowed_zehafs = (Kaff,)


class Mustafe_lon(Tafeela):
    """مستفعِ لن (1010110): Sabab Khafif (10) + Watad Mafruq (101) + Sabab Khafif (10)."""

    name = "مستفع لن"
    name_en = "Mustafe_lon"
    base_pattern = "1010110"
    ending_unit_default = "sabab_khafif"
    # Note: Tay is strictly forbidden because the 4th letter (فْ) lies inside Watad Mafruq (تَفْعِ)!
    allowed_zehafs = (Khaban, Kaff, Shakal)


class Faelaton(Tafeela):
    """فاعلاتن (1011010): Sabab Khafif (10) + Watad Majmu' (110) + Sabab Khafif (10)."""

    name = "فاعلاتن"
    name_en = "Faelaton"
    base_pattern = "1011010"
    ending_unit_default = "sabab_khafif"
    allowed_zehafs = (Khaban, Kaff, Shakal)

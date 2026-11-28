"""
Classical Arabic Poetic Meters (Buhur / بحور الشعر العربي) for PyArud.

Defines all 16 classical meters established by Al-Khalil ibn Ahmad al-Farahidi
and Al-Akhfash, including their authentic sub-bahrs (Tam, Majzoo, Mashtoor,
Manhook, Mukhalla'), permissible Hashw Zihafat, Muraqabah (المراقبة),
Mu'aqabah (المعاقبة), I'timad (الاعتماد), Arud/Darb validation matrices,
and first-class Tasri' (التصريع) pairings.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Any, ClassVar

from .tafeela import (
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
    NoZehafNorEllah,
    Qabadh,
    Qasar,
    Qataa,
    QataaAndEdmaar,
    Qataf,
    Salam,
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
    Waqf,
    WaqfAndTay,
)


@dataclass(frozen=True, slots=True)
class AdjacentFootConstraint:
    """Prosodic constraint between consecutive feet ``(i, i + 1)`` within a hemistich.

    Models classical Farahidian contextual laws:
    - المعاقبة (Mu'aqabah): forbids Kaff/Shakal directly before Khaban (Madeed, Ramal, Khafeef, Mujtath).
    - الاعتماد (I'timad): penalizes Qabadh before Hadhf/Batr (Mutakareb) or un-qabudhed Fawlon before Hadhf (Taweel).
    - اتساق الخبب: penalizes mixing Salim ``فاعلن`` with Maqtu' ``فَعْلُنْ`` in the same hemistich.
    """

    left_rule: str
    right_rule: str
    slot_index: int | None = None  # None => applies to every adjacent pair (i, i + 1)
    penalty: int = 4
    forbidden: bool = False
    name_ar: str = ""


# Reusable Mu'aqabah (المعاقبة) rule tuples
_MUAQABAH_MADEED: tuple[AdjacentFootConstraint, ...] = (
    AdjacentFootConstraint("Kaff", "Khaban", slot_index=0, forbidden=True, name_ar="المعاقبة"),
    AdjacentFootConstraint("Shakal", "Khaban", slot_index=0, forbidden=True, name_ar="المعاقبة"),
)

_MUAQABAH_RAMAL: tuple[AdjacentFootConstraint, ...] = tuple(
    AdjacentFootConstraint(left, right, forbidden=True, name_ar="المعاقبة")
    for left in ("Kaff", "Shakal")
    for right in ("Khaban", "Shakal", "HadhfAndKhaban", "KhabanAndQasar", "TasbeeghAndKhaban")
)

_MUAQABAH_KHAFEEF: tuple[AdjacentFootConstraint, ...] = tuple(
    AdjacentFootConstraint(left, right, forbidden=True, name_ar="المعاقبة")
    for left in ("Kaff", "Shakal")
    for right in ("Khaban", "Shakal", "HadhfAndKhaban", "KhabanAndQasar")
)

_MUAQABAH_MUJTATH: tuple[AdjacentFootConstraint, ...] = tuple(
    AdjacentFootConstraint(left, right, slot_index=0, forbidden=True, name_ar="المعاقبة")
    for left in ("Kaff", "Shakal")
    for right in ("Khaban",)
)

_KHABAB_CONSISTENCY: tuple[AdjacentFootConstraint, ...] = (
    AdjacentFootConstraint("NoZehafNorEllah", "Qataa", penalty=3, forbidden=False, name_ar="اتساق الخبب"),
    AdjacentFootConstraint("Qataa", "NoZehafNorEllah", penalty=3, forbidden=False, name_ar="اتساق الخبب"),
)


class Bahr:
    """
    Base class for defining classical poetic meters (Buhur).

    Subclasses define base feet (tafeelat), valid Arud/Darb combinations,
    first-class Tasri' pairs, optional extended post-classical pairs,
    position-scoped Hashw allowances/exclusions, and adjacent-foot constraints.
    """

    name_ar: ClassVar[str] = ""
    name_en: ClassVar[str] = ""
    key: ClassVar[str] = ""
    bahr_type: ClassVar[str] = "tam"  # 'tam', 'majzoo', 'mashtoor', 'manhook', 'mukhalla'

    tafeelat: ClassVar[tuple[type[Tafeela], ...]] = ()
    arod_dharbs_map: ClassVar[
        dict[type[BaseEllahZehaf], tuple[type[BaseEllahZehaf], ...]] | set[type[BaseEllahZehaf]]
    ] = {}
    tasri_pairs: ClassVar[tuple[tuple[type[BaseEllahZehaf], type[BaseEllahZehaf]], ...]] = ()
    extended_pairs: ClassVar[tuple[tuple[type[BaseEllahZehaf], type[BaseEllahZehaf]], ...]] = ()
    sub_bahrs: ClassVar[tuple[type[Bahr], ...]] = ()
    only_one_shatr: ClassVar[bool] = False
    disallowed_zehafs_for_hashw: ClassVar[dict[int, tuple[list[type[BaseEllahZehaf]], ...]]] = {}
    extra_hashw_zehafs: ClassVar[dict[int, tuple[list[type[BaseEllahZehaf]], ...]]] = {}
    adjacent_constraints: ClassVar[tuple[AdjacentFootConstraint, ...]] = ()

    @property
    def last_tafeela(self) -> Tafeela:
        return self.tafeelat[-1]()

    def get_shatr_hashw_combinations(self, shatr_index: int = 0) -> list[list[Tafeela]]:
        """Generate valid variations for interior feet (Hashw), honoring Muraqabah & exclusions."""
        combinations: list[list[Tafeela]] = []
        for i, tafeela_class in enumerate(self.tafeelat[:-1]):
            tafeela = tafeela_class()
            extra: list[type[BaseEllahZehaf]] = []
            if shatr_index in self.extra_hashw_zehafs:
                extra_tuple = self.extra_hashw_zehafs[shatr_index]
                if i < len(extra_tuple):
                    extra = extra_tuple[i]

            forms = tafeela.all_zehaf_tafeela_forms(extra_zehafs=extra)

            if shatr_index in self.disallowed_zehafs_for_hashw:
                disallowed = self.disallowed_zehafs_for_hashw[shatr_index]
                if i < len(disallowed):
                    disallowed_set = set(disallowed[i])
                    filtered: list[Tafeela] = []
                    for form in forms:
                        applied = form.applied_ella_zehaf_class or NoZehafNorEllah
                        if applied not in disallowed_set:
                            filtered.append(form)
                    forms = filtered

            combinations.append(forms)
        return combinations

    def get_allowed_feet_patterns(self, shatr_index: int = 0) -> list[list[str]]:
        """Return allowed binary strings per foot position for a hemistich."""
        allowed_per_index: list[list[str]] = []

        hashw_combs = self.get_shatr_hashw_combinations(shatr_index)
        for forms in hashw_combs:
            allowed_per_index.append([str(f) for f in forms])

        last_feet: list[str] = []
        seen: set[str] = set()

        def _add_cls(z_cls: type[BaseEllahZehaf]) -> None:
            try:
                pat = str(z_cls(self.last_tafeela).modified_tafeela)
                if pat not in seen:
                    seen.add(pat)
                    last_feet.append(pat)
            except AssertionError:
                return

        if self.only_one_shatr:
            for z_cls in self.arod_dharbs_map:
                _add_cls(z_cls)
        elif isinstance(self.arod_dharbs_map, dict):
            if shatr_index == 0:
                for z_cls in self.arod_dharbs_map:
                    _add_cls(z_cls)
                for a_cls, _ in (*self.tasri_pairs, *self.extended_pairs):
                    _add_cls(a_cls)
            else:
                for d_list in self.arod_dharbs_map.values():
                    for z_cls in d_list:
                        _add_cls(z_cls)
                for _, d_cls in (*self.tasri_pairs, *self.extended_pairs):
                    _add_cls(d_cls)

        allowed_per_index.append(last_feet)
        return allowed_per_index

    @property
    def detailed_patterns(self) -> dict[str, Any]:
        """Return structured legacy pattern dictionary for backward compatibility."""
        patterns: dict[str, Any] = {
            "sadr": [],
            "ajuz": [],
            "pairs": set(),
        }

        if self.only_one_shatr:
            hashw = self.get_shatr_hashw_combinations(0)
            endings: list[Tafeela] = []
            for z_cls in self.arod_dharbs_map:
                try:
                    endings.append(z_cls(self.last_tafeela).modified_tafeela)
                except AssertionError:
                    continue

            for perm in itertools.product(*hashw, endings):
                feet_strs = [str(t) for t in perm]
                full_str = "".join(feet_strs)
                patterns["sadr"].append(
                    {
                        "pattern": full_str,
                        "feet": feet_strs,
                        "type": "single_shatr",
                    }
                )
                patterns["pairs"].add((full_str, ""))

        elif isinstance(self.arod_dharbs_map, dict):
            sadr_hashw = self.get_shatr_hashw_combinations(0)
            ajuz_hashw = self.get_shatr_hashw_combinations(1)
            seen_sadr: set[str] = set()
            seen_ajuz: set[str] = set()

            combined_map: dict[type[BaseEllahZehaf], list[type[BaseEllahZehaf]]] = {}
            for a_cls, d_list in self.arod_dharbs_map.items():
                combined_map.setdefault(a_cls, []).extend(d_list)
            for a_cls, d_cls in (*self.tasri_pairs, *self.extended_pairs):
                target = combined_map.setdefault(a_cls, [])
                if d_cls not in target:
                    target.append(d_cls)

            for arudh_z_cls, dharb_z_list in combined_map.items():
                try:
                    arudh_obj = arudh_z_cls(self.last_tafeela).modified_tafeela
                except AssertionError:
                    continue

                arudh_str = str(arudh_obj)
                sadr_pat_list: list[str] = []
                for sp in itertools.product(*sadr_hashw, [arudh_obj]):
                    feet_strs = [str(t) for t in sp]
                    full_sadr = "".join(feet_strs)
                    sadr_pat_list.append(full_sadr)
                    if full_sadr not in seen_sadr:
                        seen_sadr.add(full_sadr)
                        patterns["sadr"].append(
                            {
                                "pattern": full_sadr,
                                "feet": feet_strs,
                                "arudh_foot": arudh_str,
                                "arudh_class": arudh_z_cls.__name__,
                            }
                        )

                compatible_dharbs: list[Tafeela] = []
                for d_z in dharb_z_list:
                    try:
                        compatible_dharbs.append(d_z(self.last_tafeela).modified_tafeela)
                    except AssertionError:
                        continue

                if not compatible_dharbs:
                    continue

                ajuz_pat_list: list[str] = []
                for ap in itertools.product(*ajuz_hashw, compatible_dharbs):
                    feet_strs_a = [str(t) for t in ap]
                    full_ajuz = "".join(feet_strs_a)
                    ajuz_pat_list.append(full_ajuz)
                    if full_ajuz not in seen_ajuz:
                        seen_ajuz.add(full_ajuz)
                        patterns["ajuz"].append(
                            {
                                "pattern": full_ajuz,
                                "feet": feet_strs_a,
                                "dharb_foot": feet_strs_a[-1],
                                "allowed_arudhs": [arudh_str],
                            }
                        )

                for fs in sadr_pat_list:
                    for fa in ajuz_pat_list:
                        patterns["pairs"].add((fs, fa))

        for sub in self.sub_bahrs:
            sub_p = sub().detailed_patterns
            patterns["sadr"].extend(sub_p["sadr"])
            patterns["ajuz"].extend(sub_p["ajuz"])
            patterns["pairs"].update(sub_p["pairs"])

        return patterns

    @property
    def bait_combinations(self) -> list[str]:
        p = self.detailed_patterns
        if self.only_one_shatr:
            return sorted({x["pattern"] for x in p["sadr"]}, key=len)
        return sorted([s + a for s, a in p["pairs"]], key=len)


# ==========================================
# Sub-Bahr Definitions
# ==========================================


class RajazManhook(Bahr):
    """منهوك الرجز: مستفعلن مستفعلن (شطر واحد)."""

    name_ar = "منهوك الرجز"
    name_en = "Rajaz Manhook"
    key = "rajaz"
    bahr_type = "manhook"
    tafeelat = (Mustafelon, Mustafelon)
    arod_dharbs_map = {
        NoZehafNorEllah,
        Khaban,
        Tay,
        Khabal,
        Qataa,
        KhabanAndQataa,
        Tatheel,
        TatheelAndKhaban,
        TatheelAndTay,
    }
    only_one_shatr = True


class RajazMashtoor(Bahr):
    """مشطور الرجز: مستفعلن مستفعلن مستفعلن (شطر واحد)."""

    name_ar = "مشطور الرجز"
    name_en = "Rajaz Mashtoor"
    key = "rajaz"
    bahr_type = "mashtoor"
    tafeelat = (Mustafelon, Mustafelon, Mustafelon)
    arod_dharbs_map = {
        NoZehafNorEllah,
        Khaban,
        Tay,
        Khabal,
        Qataa,
        KhabanAndQataa,
        Tatheel,
        TatheelAndKhaban,
        TatheelAndTay,
    }
    only_one_shatr = True


class RajazMajzoo(Bahr):
    """مجزوء الرجز: مستفعلن مستفعلن (مرتان)."""

    name_ar = "مجزوء الرجز"
    name_en = "Rajaz Majzoo"
    key = "rajaz"
    bahr_type = "majzoo"
    tafeelat = (Mustafelon, Mustafelon)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Khaban, Tay, Khabal),
        Khaban: (NoZehafNorEllah, Khaban, Tay, Khabal),
        Tay: (NoZehafNorEllah, Khaban, Tay, Khabal),
        Khabal: (NoZehafNorEllah, Khaban, Tay, Khabal),
    }


class RamalMajzoo(Bahr):
    """مجزوء الرمل: فاعلاتن فاعلاتن (مرتان)."""

    name_ar = "مجزوء الرمل"
    name_en = "Ramal Majzoo"
    key = "ramal"
    bahr_type = "majzoo"
    tafeelat = (Faelaton, Faelaton)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Khaban, Tasbeegh, TasbeeghAndKhaban, Hadhf, HadhfAndKhaban),
        Khaban: (NoZehafNorEllah, Khaban, Tasbeegh, TasbeeghAndKhaban, Hadhf, HadhfAndKhaban),
    }
    tasri_pairs = (
        (Tasbeegh, Tasbeegh),
        (Tasbeegh, TasbeeghAndKhaban),
        (TasbeeghAndKhaban, Tasbeegh),
        (TasbeeghAndKhaban, TasbeeghAndKhaban),
        (Hadhf, Hadhf),
        (Hadhf, HadhfAndKhaban),
        (HadhfAndKhaban, Hadhf),
        (HadhfAndKhaban, HadhfAndKhaban),
    )
    extended_pairs = (
        (NoZehafNorEllah, Qasar),
        (NoZehafNorEllah, KhabanAndQasar),
        (Khaban, Qasar),
        (Khaban, KhabanAndQasar),
        (Qasar, Qasar),
        (KhabanAndQasar, KhabanAndQasar),
    )
    adjacent_constraints = _MUAQABAH_RAMAL


class SareeMashtoor(Bahr):
    """مشطور السريع: مستفعلن مستفعلن مفعولاتُ (شطر واحد)."""

    name_ar = "مشطور السريع"
    name_en = "Saree Mashtoor"
    key = "saree"
    bahr_type = "mashtoor"
    tafeelat = (Mustafelon, Mustafelon, Mafoolato)
    arod_dharbs_map = {Waqf, Kasf}
    only_one_shatr = True


class MunsarehManhook(Bahr):
    """منهوك المنسرح: مستفعلن مفعولاتُ (شطر واحد)."""

    name_ar = "منهوك المنسرح"
    name_en = "Munsareh Manhook"
    key = "munsareh"
    bahr_type = "manhook"
    tafeelat = (Mustafelon, Mafoolato)
    arod_dharbs_map = {Waqf, Kasf}
    only_one_shatr = True


class KhafeefMajzoo(Bahr):
    """مجزوء الخفيف: فاعلاتن مستفعِ لن (مرتان)."""

    name_ar = "مجزوء الخفيف"
    name_en = "Khafeef Majzoo"
    key = "khafeef"
    bahr_type = "majzoo"
    tafeelat = (Faelaton, Mustafe_lon)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Khaban, KhabanAndQasar),
        Khaban: (NoZehafNorEllah, Khaban, KhabanAndQasar),
    }
    tasri_pairs = ((KhabanAndQasar, KhabanAndQasar),)
    adjacent_constraints = _MUAQABAH_KHAFEEF


class MutakarebMajzoo(Bahr):
    """مجزوء المتقارب: فعولن فعولن فعولن (مرتان)."""

    name_ar = "مجزوء المتقارب"
    name_en = "Mutakareb Majzoo"
    key = "mutakareb"
    bahr_type = "majzoo"
    tafeelat = (Fawlon, Fawlon, Fawlon)
    arod_dharbs_map = {
        Hadhf: (Hadhf, Batr),
    }
    tasri_pairs = ((Batr, Batr),)
    # Attested post-classical/modern Majzoo Mutakareb with Salim Arud/Darb (فعولن)
    extended_pairs = (
        (NoZehafNorEllah, NoZehafNorEllah),
        (Qabadh, NoZehafNorEllah),
    )
    disallowed_zehafs_for_hashw = {0: ([], [Thalm, Tharm]), 1: ([Thalm, Tharm], [Thalm, Tharm])}
    adjacent_constraints = (
        AdjacentFootConstraint("Qabadh", "Hadhf", slot_index=1, penalty=4, forbidden=False, name_ar="الاعتماد"),
        AdjacentFootConstraint("Qabadh", "Batr", slot_index=1, penalty=4, forbidden=False, name_ar="الاعتماد"),
    )


class MutadarakMajzoo(Bahr):
    """مجزوء المتدارك: فاعلن فاعلن فاعلن (مرتان)."""

    name_ar = "مجزوء المتدارك"
    name_en = "Mutadarak Majzoo"
    key = "mutadarak"
    bahr_type = "majzoo"
    tafeelat = (Faelon, Faelon, Faelon)
    extra_hashw_zehafs = {0: ([Qataa], [Qataa]), 1: ([Qataa], [Qataa])}
    arod_dharbs_map = {
        NoZehafNorEllah: (
            NoZehafNorEllah,
            Khaban,
            Qataa,
            Tatheel,
            TatheelAndKhaban,
            Tarfeel,
            TarfeelAndKhaban,
        ),
        Khaban: (
            NoZehafNorEllah,
            Khaban,
            Qataa,
            Tatheel,
            TatheelAndKhaban,
            Tarfeel,
            TarfeelAndKhaban,
        ),
        Qataa: (
            NoZehafNorEllah,
            Khaban,
            Qataa,
            Tatheel,
            TatheelAndKhaban,
            Tarfeel,
            TarfeelAndKhaban,
        ),
    }
    tasri_pairs = (
        (Tatheel, Tatheel),
        (Tatheel, TatheelAndKhaban),
        (TatheelAndKhaban, Tatheel),
        (TatheelAndKhaban, TatheelAndKhaban),
        (Tarfeel, Tarfeel),
        (Tarfeel, TarfeelAndKhaban),
        (TarfeelAndKhaban, Tarfeel),
        (TarfeelAndKhaban, TarfeelAndKhaban),
    )
    adjacent_constraints = _KHABAB_CONSISTENCY


class MutadarakMashtoor(Bahr):
    """Deprecated non-classical placeholder kept unregistered for import compatibility only.

    Classical Arabic prosody has no Mashtoor form of Al-Mutadarak (only Rajaz and Saree
    have Mashtoor forms). Not included in ``Mutadarak.sub_bahrs`` or ``MeterRegistry.classical()``.
    """

    name_ar = "مشطور المتدارك"
    name_en = "Mutadarak Mashtoor"
    key = "mutadarak"
    bahr_type = "mashtoor"
    tafeelat = (Faelon, Faelon, Faelon)
    extra_hashw_zehafs = {0: ([Qataa], [Qataa])}
    arod_dharbs_map = {NoZehafNorEllah, Khaban, Qataa, Tatheel, TatheelAndKhaban, Tarfeel, TarfeelAndKhaban}
    only_one_shatr = True


class BaseetMajzoo(Bahr):
    """مجزوء البسيط: مستفعلن فاعلن مستفعلن (مرتان)."""

    name_ar = "مجزوء البسيط"
    name_en = "Baseet Majzoo"
    key = "baseet"
    bahr_type = "majzoo"
    tafeelat = (Mustafelon, Faelon, Mustafelon)
    arod_dharbs_map = {
        NoZehafNorEllah: (
            NoZehafNorEllah,
            Khaban,
            Tay,
            Tatheel,
            TatheelAndKhaban,
            TatheelAndTay,
            Qataa,
            KhabanAndQataa,
        ),
        Khaban: (
            NoZehafNorEllah,
            Khaban,
            Tay,
            Tatheel,
            TatheelAndKhaban,
            TatheelAndTay,
            Qataa,
            KhabanAndQataa,
        ),
        Tay: (
            NoZehafNorEllah,
            Khaban,
            Tay,
            Tatheel,
            TatheelAndKhaban,
            TatheelAndTay,
            Qataa,
            KhabanAndQataa,
        ),
        Qataa: (Qataa,),
    }
    tasri_pairs = (
        (Tatheel, Tatheel),
        (Tatheel, TatheelAndKhaban),
        (TatheelAndKhaban, Tatheel),
        (TatheelAndKhaban, TatheelAndKhaban),
    )


class BaseetMukhalla(Bahr):
    """مخلع البسيط: مستفعلن فاعلن فعولن (مرتان)."""

    name_ar = "مخلع البسيط"
    name_en = "Baseet Mukhalla"
    key = "baseet"
    bahr_type = "mukhalla"
    tafeelat = (Mustafelon, Faelon, Mustafelon)
    arod_dharbs_map = {KhabanAndQataa: (KhabanAndQataa,)}
    tasri_pairs = ()
    extended_pairs = (
        (Qataa, KhabanAndQataa),
        (KhabanAndQataa, Qataa),
    )


class WaferMajzoo(Bahr):
    """مجزوء الوافر: مفاعلتن مفاعلتن (مرتان)."""

    name_ar = "مجزوء الوافر"
    name_en = "Wafer Majzoo"
    key = "wafer"
    bahr_type = "majzoo"
    tafeelat = (Mafaelaton, Mafaelaton)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Asab),
        Asab: (NoZehafNorEllah, Asab),
    }


class KamelMajzoo(Bahr):
    """مجزوء الكامل: متفاعلن متفاعلن (مرتان)."""

    name_ar = "مجزوء الكامل"
    name_en = "Kamel Majzoo"
    key = "kamel"
    bahr_type = "majzoo"
    tafeelat = (Mutafaelon, Mutafaelon)
    arod_dharbs_map = {
        NoZehafNorEllah: (
            NoZehafNorEllah,
            Edmaar,
            Qataa,
            QataaAndEdmaar,
            Tatheel,
            TatheelAndEdmaar,
            Tarfeel,
            TarfeelAndEdmaar,
        ),
        Edmaar: (
            NoZehafNorEllah,
            Edmaar,
            Qataa,
            QataaAndEdmaar,
            Tatheel,
            TatheelAndEdmaar,
            Tarfeel,
            TarfeelAndEdmaar,
        ),
    }
    tasri_pairs = (
        (Qataa, Qataa),
        (Qataa, QataaAndEdmaar),
        (QataaAndEdmaar, Qataa),
        (QataaAndEdmaar, QataaAndEdmaar),
        (Tatheel, Tatheel),
        (Tatheel, TatheelAndEdmaar),
        (TatheelAndEdmaar, Tatheel),
        (TatheelAndEdmaar, TatheelAndEdmaar),
        (Tarfeel, Tarfeel),
        (Tarfeel, TarfeelAndEdmaar),
        (TarfeelAndEdmaar, Tarfeel),
        (TarfeelAndEdmaar, TarfeelAndEdmaar),
    )


# ==========================================
# 16 Primary Classical Meters
# ==========================================


class Taweel(Bahr):
    """بحر الطويل: فعولن مفاعيلن فعولن مفاعيلن (مرتان)."""

    name_ar = "بحر الطويل"
    name_en = "Al-Taweel"
    key = "taweel"
    bahr_type = "tam"
    tafeelat = (Fawlon, Mafaeelon, Fawlon, Mafaeelon)
    arod_dharbs_map = {Qabadh: (NoZehafNorEllah, Qabadh, Hadhf)}
    tasri_pairs = (
        (NoZehafNorEllah, NoZehafNorEllah),
        (Hadhf, Hadhf),
    )
    disallowed_zehafs_for_hashw = {
        0: ([], [], [Thalm, Tharm]),
        1: ([Thalm, Tharm], [], [Thalm, Tharm]),
    }
    adjacent_constraints = (
        AdjacentFootConstraint(
            "NoZehafNorEllah",
            "Hadhf",
            slot_index=2,
            penalty=2,
            forbidden=False,
            name_ar="الاعتماد",
        ),
    )


class Madeed(Bahr):
    """بحر المديد: فاعلاتن فاعلن فاعلاتن (مرتان - مجزوء وجوباً)."""

    name_ar = "بحر المديد"
    name_en = "Al-Madeed"
    key = "madeed"
    bahr_type = "majzoo"
    tafeelat = (Faelaton, Faelon, Faelaton)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Khaban),
        Khaban: (NoZehafNorEllah, Khaban),
        Hadhf: (Qasar, Hadhf, Batr),
        HadhfAndKhaban: (HadhfAndKhaban, Batr),
    }
    tasri_pairs = (
        (Qasar, Qasar),
        (Batr, Batr),
    )
    adjacent_constraints = _MUAQABAH_MADEED


class Baseet(Bahr):
    """بحر البسيط: مستفعلن فاعلن مستفعلن فاعلن (مرتان)."""

    name_ar = "بحر البسيط"
    name_en = "Al-Baseet"
    key = "baseet"
    bahr_type = "tam"
    tafeelat = (Mustafelon, Faelon, Mustafelon, Faelon)
    arod_dharbs_map = {Khaban: (Khaban, Qataa)}
    tasri_pairs = (
        (Qataa, Qataa),
        (NoZehafNorEllah, NoZehafNorEllah),
    )
    sub_bahrs = (BaseetMajzoo, BaseetMukhalla)


class Wafer(Bahr):
    """بحر الوافر: مفاعلتن مفاعلتن فعولن (مرتان)."""

    name_ar = "بحر الوافر"
    name_en = "Al-Wafer"
    key = "wafer"
    bahr_type = "tam"
    tafeelat = (Mafaelaton, Mafaelaton, Mafaelaton)
    arod_dharbs_map = {Qataf: (Qataf,)}
    sub_bahrs = (WaferMajzoo,)


class Kamel(Bahr):
    """بحر الكامل: متفاعلن متفاعلن متفاعلن (مرتان)."""

    name_ar = "بحر الكامل"
    name_en = "Al-Kamel"
    key = "kamel"
    bahr_type = "tam"
    tafeelat = (Mutafaelon, Mutafaelon, Mutafaelon)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Edmaar, Qataa, QataaAndEdmaar, HathathAndEdmaar),
        Edmaar: (NoZehafNorEllah, Edmaar, Qataa, QataaAndEdmaar, HathathAndEdmaar),
        Hathath: (Hathath, HathathAndEdmaar),
        HathathAndEdmaar: (Hathath, HathathAndEdmaar),
    }
    tasri_pairs = (
        (Qataa, Qataa),
        (Qataa, QataaAndEdmaar),
        (QataaAndEdmaar, Qataa),
        (QataaAndEdmaar, QataaAndEdmaar),
    )
    sub_bahrs = (KamelMajzoo,)


class Hazaj(Bahr):
    """بحر الهزج: مفاعيلن مفاعيلن (مرتان - مجزوء وجوباً)."""

    name_ar = "بحر الهزج"
    name_en = "Al-Hazaj"
    key = "hazaj"
    bahr_type = "majzoo"
    tafeelat = (Mafaeelon, Mafaeelon)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Hadhf),
        Kaff: (NoZehafNorEllah, Hadhf),
    }
    tasri_pairs = ((Hadhf, Hadhf),)
    extended_pairs = (
        (NoZehafNorEllah, Qasar),
        (Kaff, Qasar),
        (Qasar, Qasar),
    )
    disallowed_zehafs_for_hashw = {0: ([Qabadh],), 1: ([Qabadh],)}


class Rajaz(Bahr):
    """بحر الرجز: مستفعلن مستفعلن مستفعلن (مرتان)."""

    name_ar = "بحر الرجز"
    name_en = "Al-Rajaz"
    key = "rajaz"
    bahr_type = "tam"
    tafeelat = (Mustafelon, Mustafelon, Mustafelon)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Khaban, Tay, Khabal, Qataa, KhabanAndQataa),
        Khaban: (NoZehafNorEllah, Khaban, Tay, Khabal, Qataa, KhabanAndQataa),
        Tay: (NoZehafNorEllah, Khaban, Tay, Khabal, Qataa, KhabanAndQataa),
        Khabal: (NoZehafNorEllah, Khaban, Tay, Khabal, Qataa, KhabanAndQataa),
    }
    tasri_pairs = (
        (Qataa, Qataa),
        (Qataa, KhabanAndQataa),
        (KhabanAndQataa, Qataa),
        (KhabanAndQataa, KhabanAndQataa),
    )
    sub_bahrs = (RajazMajzoo, RajazMashtoor, RajazManhook)


class Ramal(Bahr):
    """بحر الرمل: فاعلاتن فاعلاتن فاعلاتن (مرتان)."""

    name_ar = "بحر الرمل"
    name_en = "Al-Ramal"
    key = "ramal"
    bahr_type = "tam"
    tafeelat = (Faelaton, Faelaton, Faelaton)
    arod_dharbs_map = {
        Hadhf: (NoZehafNorEllah, Khaban, Qasar, KhabanAndQasar, Hadhf, HadhfAndKhaban),
        HadhfAndKhaban: (NoZehafNorEllah, Khaban, Qasar, KhabanAndQasar, Hadhf, HadhfAndKhaban),
    }
    tasri_pairs = (
        (NoZehafNorEllah, NoZehafNorEllah),
        (NoZehafNorEllah, Khaban),
        (Khaban, NoZehafNorEllah),
        (Khaban, Khaban),
        (Qasar, Qasar),
        (Qasar, KhabanAndQasar),
        (KhabanAndQasar, Qasar),
        (KhabanAndQasar, KhabanAndQasar),
    )
    # Attested post-classical/modern Ramal Tam with Salim/Khaban Arud paired with Hadhf/Qasar
    extended_pairs = (
        (NoZehafNorEllah, Hadhf),
        (NoZehafNorEllah, HadhfAndKhaban),
        (NoZehafNorEllah, Qasar),
        (NoZehafNorEllah, KhabanAndQasar),
        (Khaban, Hadhf),
        (Khaban, HadhfAndKhaban),
        (Khaban, Qasar),
        (Khaban, KhabanAndQasar),
    )
    adjacent_constraints = _MUAQABAH_RAMAL
    sub_bahrs = (RamalMajzoo,)


class Saree(Bahr):
    """بحر السريع: مستفعلن مستفعلن مفعولاتُ (مرتان)."""

    name_ar = "بحر السريع"
    name_en = "Al-Saree"
    key = "saree"
    bahr_type = "tam"
    tafeelat = (Mustafelon, Mustafelon, Mafoolato)
    arod_dharbs_map = {
        TayAndKasf: (WaqfAndTay, TayAndKasf, Salam),
        KhabalAndKasf: (KhabalAndKasf, Salam),
    }
    tasri_pairs = (
        (WaqfAndTay, WaqfAndTay),
        (Salam, Salam),
    )
    sub_bahrs = (SareeMashtoor,)


class Munsareh(Bahr):
    """بحر المنسرح: مستفعلن مفعولاتُ مستفعلن (مرتان)."""

    name_ar = "بحر المنسرح"
    name_en = "Al-Munsareh"
    key = "munsareh"
    bahr_type = "tam"
    tafeelat = (Mustafelon, Mafoolato, Mustafelon)
    arod_dharbs_map = {
        NoZehafNorEllah: (Tay, Qataa),
        Tay: (Tay, Qataa),
        Khaban: (Tay, Qataa),
    }
    tasri_pairs = (
        (Qataa, Qataa),
        (NoZehafNorEllah, NoZehafNorEllah),
    )
    sub_bahrs = (MunsarehManhook,)


class Khafeef(Bahr):
    """بحر الخفيف: فاعلاتن مستفعِ لن فاعلاتن (مرتان)."""

    name_ar = "بحر الخفيف"
    name_en = "Al-Khafeef"
    key = "khafeef"
    bahr_type = "tam"
    tafeelat = (Faelaton, Mustafe_lon, Faelaton)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Khaban, Tasheeth, Hadhf, HadhfAndKhaban),
        Khaban: (NoZehafNorEllah, Khaban, Tasheeth, Hadhf, HadhfAndKhaban),
        Hadhf: (Hadhf, HadhfAndKhaban),
        HadhfAndKhaban: (Hadhf, HadhfAndKhaban),
    }
    tasri_pairs = (
        (Tasheeth, Tasheeth),
        (Tasheeth, NoZehafNorEllah),
        (Tasheeth, Khaban),
    )
    adjacent_constraints = _MUAQABAH_KHAFEEF
    sub_bahrs = (KhafeefMajzoo,)


class Mudhare(Bahr):
    """بحر المضارع: مفاعيلن فاعِ لاتن (مرتان - مجزوء وجوباً مع المراقبة)."""

    name_ar = "بحر المضارع"
    name_en = "Al-Mudhare"
    key = "mudhare"
    bahr_type = "majzoo"
    tafeelat = (Mafaeelon, Fae_laton)
    arod_dharbs_map = {NoZehafNorEllah: (NoZehafNorEllah,)}
    # Post-classical muqayyad Mudhare (القصر على فاعِ لاتن -> فاعِ لاتْ 101100)
    extended_pairs = (
        (NoZehafNorEllah, Qasar),
        (Qasar, Qasar),
    )
    # المراقبة الواجبة: مفاعيلن لا تأتي سالمة في المضارع، بل مقبوضة أو مكفوفة فقط
    disallowed_zehafs_for_hashw = {0: ([NoZehafNorEllah],), 1: ([NoZehafNorEllah],)}


class Muqtadheb(Bahr):
    """بحر المقتضب: مفعولاتُ مستفعلن (مرتان - مجزوء وجوباً مع المراقبة)."""

    name_ar = "بحر المقتضب"
    name_en = "Al-Muqtadheb"
    key = "muqtadheb"
    bahr_type = "majzoo"
    tafeelat = (Mafoolato, Mustafelon)
    arod_dharbs_map = {Tay: (Tay,)}
    # المراقبة الواجبة: مفعولاتُ في المقتضب مخبونة أو مطوية فقط (لا سالمة ولا مخبولة)
    disallowed_zehafs_for_hashw = {
        0: ([NoZehafNorEllah, Khabal],),
        1: ([NoZehafNorEllah, Khabal],),
    }


class Mujtath(Bahr):
    """بحر المجتث: مستفعِ لن فاعلاتن (مرتان - مجزوء وجوباً)."""

    name_ar = "بحر المجتث"
    name_en = "Al-Mujtath"
    key = "mujtath"
    bahr_type = "majzoo"
    tafeelat = (Mustafe_lon, Faelaton)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Khaban, Tasheeth),
        Khaban: (NoZehafNorEllah, Khaban, Tasheeth),
    }
    tasri_pairs = (
        (Tasheeth, Tasheeth),
        (Tasheeth, NoZehafNorEllah),
        (Tasheeth, Khaban),
    )
    adjacent_constraints = _MUAQABAH_MUJTATH


class Mutakareb(Bahr):
    """بحر المتقارب: فعولن فعولن فعولن فعولن (مرتان)."""

    name_ar = "بحر المتقارب"
    name_en = "Al-Mutakareb"
    key = "mutakareb"
    bahr_type = "tam"
    tafeelat = (Fawlon, Fawlon, Fawlon, Fawlon)
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Qasar, Hadhf, Batr),
        Qabadh: (NoZehafNorEllah, Qasar, Hadhf, Batr),
        Hadhf: (NoZehafNorEllah, Qasar, Hadhf, Batr),
    }
    tasri_pairs = (
        (Qasar, Qasar),
        (Batr, Batr),
    )
    disallowed_zehafs_for_hashw = {
        0: ([], [Thalm, Tharm], [Thalm, Tharm]),
        1: ([Thalm, Tharm], [Thalm, Tharm], [Thalm, Tharm]),
    }
    adjacent_constraints = (
        AdjacentFootConstraint("Qabadh", "Hadhf", slot_index=2, penalty=4, forbidden=False, name_ar="الاعتماد"),
        AdjacentFootConstraint("Qabadh", "Batr", slot_index=2, penalty=4, forbidden=False, name_ar="الاعتماد"),
    )
    sub_bahrs = (MutakarebMajzoo,)


class Mutadarak(Bahr):
    """بحر المتدارك (الخبب / المحدث): فاعلن فاعلن فاعلن فاعلن (مرتان)."""

    name_ar = "بحر المتدارك"
    name_en = "Al-Mutadarak"
    key = "mutadarak"
    bahr_type = "tam"
    tafeelat = (Faelon, Faelon, Faelon, Faelon)
    extra_hashw_zehafs = {0: ([Qataa], [Qataa], [Qataa]), 1: ([Qataa], [Qataa], [Qataa])}
    arod_dharbs_map = {
        NoZehafNorEllah: (NoZehafNorEllah, Khaban, Qataa),
        Khaban: (NoZehafNorEllah, Khaban, Qataa),
        Qataa: (NoZehafNorEllah, Khaban, Qataa),
    }
    adjacent_constraints = _KHABAB_CONSISTENCY
    sub_bahrs = (MutadarakMajzoo,)


def get_all_meters() -> dict[str, type[Bahr]]:
    """Returns a dictionary mapping the 16 classical meter keys to their primary Bahr classes."""
    return {
        "taweel": Taweel,
        "madeed": Madeed,
        "baseet": Baseet,
        "wafer": Wafer,
        "kamel": Kamel,
        "hazaj": Hazaj,
        "rajaz": Rajaz,
        "ramal": Ramal,
        "saree": Saree,
        "munsareh": Munsareh,
        "khafeef": Khafeef,
        "mudhare": Mudhare,
        "muqtadheb": Muqtadheb,
        "mujtath": Mujtath,
        "mutakareb": Mutakareb,
        "mutadarak": Mutadarak,
    }

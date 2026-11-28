"""
Opt-in Pack of the 6 Neglected Classical Farahidian Meters (البحور المهملة الستة).

Al-Khalil's 5 prosodic circles (الدوائر العروضية الخمس) mathematically generate 22 meters:
16 classical meters used by the Arabs (البحور المستعملة) and 6 neglected circle rotations
(البحور المهملة) studied by classical prosodists and experimented with by neo-classical
and Andalusian poets:

1. المستطيل (Al-Mustateel) — Da'irat al-Mukhtalif (reverse of Al-Taweel)
2. الممتد (Al-Mumtadd) — Da'irat al-Mukhtalif (reverse of Al-Madeed)
3. المتوفر (Al-Mutawaffir) — Da'irat al-Mu'talif (rotation of Al-Wafer / Al-Kamel)
4. المتئد (Al-Muttaid) — Da'irat al-Mushtabah (reverse of Al-Mujtath / Al-Khafeef circle)
5. المنسرد (Al-Munsarid) — Da'irat al-Mushtabah
6. المطرد (Al-Muttarid) — Da'irat al-Mushtabah

These meters are opt-in (NOT enabled in ``MeterRegistry.classical()`` by default) and can
be added via ``MeterRegistry.classical().with_meters(*MUHMAL_METERS)`` or
``MeterRegistry.classical_with_muhmal()``.
"""

from __future__ import annotations

from .specs import (
    BATR,
    FAE_LATON,
    FAELATON,
    FAELON,
    FAWLON,
    HADHF,
    HADHF_AND_KHABAN,
    KAFF,
    KHABAN,
    KHABAN_AND_QASAR,
    MAFAEELON,
    MUSTAFE_LON,
    QABADH,
    QASAR,
    QATAA,
    SALIM,
    THALM,
    THARM,
    FootSlotSpec,
    MeterSpec,
    ProsodicRule,
    TafeelaSpec,
)

# Custom circle foot for Al-Mutawaffir (فاعلاتُكَ = 10 110 11 = Sabab Khafif + Watad Majmu' + Sabab Thaqil)
_TASKIN_7TH = ProsodicRule.quiesce_at(
    "MutawaffirTaskeen",
    6,
    name_ar="مسكّنة السابع",
    name_en="Taskeen 7th",
    kind="zihaf",
    cost=1,
    description_ar="تسكين السابع المتحرك في فاعلاتك فتصير فاعلاتن",
    form_names_ar={"faelatoka": "فاعلاتن"},
)

FAELATOKA = TafeelaSpec(
    key="faelatoka",
    name_ar="فاعلاتُكَ",
    name_en="Faelatoka",
    pattern="1011011",
    allowed_zihafs=(KHABAN, _TASKIN_7TH),
    ending_unit="other",
    form_names_ar={
        "NoZehafNorEllah": "فاعلاتُكَ",
        "Khaban": "فَعِلَاتُكَ",
        "MutawaffirTaskeen": "فاعلاتن",
    },
)

# 1. بحر المستطيل (Al-Mustateel): مفاعيلن فعولن مفاعيلن فعولن (مرتان)
MUSTATEEL = MeterSpec.from_tafeelat(
    key="mustateel",
    name_ar="بحر المستطيل",
    name_en="Al-Mustateel",
    feet=(
        MAFAEELON,
        FootSlotSpec(tafeela=FAWLON, disallowed_rules=(THALM, THARM)),
        MAFAEELON,
        FAWLON,
    ),
    arud_darb={
        SALIM: (SALIM, QABADH, HADHF, QASAR, BATR),
        QABADH: (SALIM, QABADH, HADHF, QASAR, BATR),
        HADHF: (HADHF, BATR),
    },
    tasri_pairs=((QASAR, QASAR), (BATR, BATR)),
    variation="muhmal",
    tier="muhmal",
    priority=8,
    metadata={"circle": "دائرة المختلف", "circle_en": "Da'irat al-Mukhtalif"},
)

# 2. بحر الممتد (Al-Mumtadd): فاعلن فاعلاتن فاعلن فاعلاتن (مرتان)
MUMTADD = MeterSpec.from_tafeelat(
    key="mumtadd",
    name_ar="بحر الممتد",
    name_en="Al-Mumtadd",
    feet=(FAELON, FAELATON, FAELON, FAELATON),
    arud_darb={
        SALIM: (SALIM, KHABAN, HADHF, HADHF_AND_KHABAN, QASAR),
        KHABAN: (SALIM, KHABAN, HADHF, HADHF_AND_KHABAN, QASAR),
        HADHF: (HADHF, HADHF_AND_KHABAN, QASAR),
    },
    tasri_pairs=((QASAR, QASAR),),
    variation="muhmal",
    tier="muhmal",
    priority=8,
    metadata={"circle": "دائرة المختلف", "circle_en": "Da'irat al-Mukhtalif"},
)

# 3. بحر المتوفر (Al-Mutawaffir): فاعلاتُكَ فاعلاتُكَ فاعلن (مرتان)
MUTAWAFFIR = MeterSpec.from_tafeelat(
    key="mutawaffir",
    name_ar="بحر المتوفر",
    name_en="Al-Mutawaffir",
    feet=(FAELATOKA, FAELATOKA, FAELON),
    arud_darb={
        SALIM: (SALIM, KHABAN, QATAA),
        KHABAN: (SALIM, KHABAN, QATAA),
    },
    tasri_pairs=((QATAA, QATAA),),
    variation="muhmal",
    tier="muhmal",
    priority=8,
    metadata={"circle": "دائرة المؤتلف", "circle_en": "Da'irat al-Mu'talif"},
)

# 4. بحر المتئد (Al-Muttaid): فاعلاتن فاعلاتن مستفعِ لن (مرتان)
MUTTAID = MeterSpec.from_tafeelat(
    key="muttaid",
    name_ar="بحر المتئد",
    name_en="Al-Muttaid",
    feet=(FAELATON, FAELATON, MUSTAFE_LON),
    arud_darb={
        SALIM: (SALIM, KHABAN, KHABAN_AND_QASAR),
        KHABAN: (SALIM, KHABAN, KHABAN_AND_QASAR),
    },
    tasri_pairs=((KHABAN_AND_QASAR, KHABAN_AND_QASAR),),
    variation="muhmal",
    tier="muhmal",
    priority=8,
    metadata={"circle": "دائرة المشتبه", "circle_en": "Da'irat al-Mushtabah"},
)

# 5. بحر المنسرد (Al-Munsarid): مفاعيلن مفاعيلن فاعِ لاتن (مرتان)
MUNSARID = MeterSpec.from_tafeelat(
    key="munsarid",
    name_ar="بحر المنسرد",
    name_en="Al-Munsarid",
    feet=(MAFAEELON, MAFAEELON, FAE_LATON),
    arud_darb={
        SALIM: (SALIM,),
        KAFF: (SALIM,),
    },
    variation="muhmal",
    tier="muhmal",
    priority=8,
    metadata={"circle": "دائرة المشتبه", "circle_en": "Da'irat al-Mushtabah"},
)

# 6. بحر المطرد (Al-Muttarid): فاعِ لاتن مفاعيلن مفاعيلن (مرتان)
MUTTARID = MeterSpec.from_tafeelat(
    key="muttarid",
    name_ar="بحر المطرد",
    name_en="Al-Muttarid",
    feet=(FAE_LATON, MAFAEELON, MAFAEELON),
    arud_darb={
        SALIM: (SALIM, QABADH, HADHF),
        QABADH: (SALIM, QABADH, HADHF),
    },
    tasri_pairs=((HADHF, HADHF),),
    variation="muhmal",
    tier="muhmal",
    priority=8,
    metadata={"circle": "دائرة المشتبه", "circle_en": "Da'irat al-Mushtabah"},
)

MUHMAL_METERS: tuple[MeterSpec, ...] = (
    MUSTATEEL,
    MUMTADD,
    MUTAWAFFIR,
    MUTTAID,
    MUNSARID,
    MUTTARID,
)

MUHMAL_METERS_BY_KEY: dict[str, MeterSpec] = {m.key: m for m in MUHMAL_METERS}

__all__ = [
    "FAELATOKA",
    "MUSTATEEL",
    "MUMTADD",
    "MUTAWAFFIR",
    "MUTTAID",
    "MUNSARID",
    "MUTTARID",
    "MUHMAL_METERS",
    "MUHMAL_METERS_BY_KEY",
]

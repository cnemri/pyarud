"""
Custom User-Defined Bahrs, Opt-In Muhmal Meters, Free-Verse (شعر التفعيلة),
Asymmetric Muwashshah Patterns, Fluent MeterBuilder, and TOML/JSON Loading.
"""

from __future__ import annotations

from pyarud import (
    ArudProcessor,
    MeterBuilder,
    MeterRegistry,
    MeterSpec,
    ProsodicRule,
    TafeelaSpec,
    format_verse_report,
)
from pyarud.meters.specs import EDMAAR, HADHF, HATHATH, MUTAFAELON, QATAA, SALIM


def main() -> None:
    # 1. Opt-in 6 neglected Farahidian circle meters (البحور المهملة)
    print("=== 1. Muhmal Meter: Al-Mustateel (بحر المستطيل) ===")
    muhmal_proc = ArudProcessor(include_muhmal=True)
    res_muhmal = muhmal_proc.analyze_verse(
        "لَقَدْ هَاجَ اشْتِيَاقِي غَزَالٌ فِي المَرَاعِي",
        "أَمِيرُ الحُسْنِ يَزْهُو عَلَى كُلِّ البِقَاعِ",
    )
    print(format_verse_report(res_muhmal, lang="ar", style="compact", color=False))

    # 2. Modern Arabic Free-Verse (شعر التفعيلة) with variable foot count
    print("\n=== 2. Free-Verse Taf'ilah Meter (تفعيلة الكامل) ===")
    free_kamel = MeterSpec.free_verse(
        key="tafeela_kamel",
        name_ar="تفعيلة الكامل",
        name_en="Free-Verse Kamel",
        foot=MUTAFAELON,
        min_feet=1,
        max_feet=10,
        ending_rules=(SALIM, EDMAAR, QATAA, HATHATH),
    )
    free_proc = ArudProcessor(registry=MeterRegistry.from_specs([free_kamel]))
    res_free = free_proc.analyze_verse("مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ")
    print(format_verse_report(res_free, lang="en", style="compact", color=False))

    # 3. Asymmetric Muwashshah / Personal Meter via binary patterns
    print("\n=== 3. Asymmetric Custom Meter (Muwashshah) ===")
    muwashshah = MeterSpec.from_patterns(
        key="my_muwashshah",
        name_ar="موشّح أندلسي خاص",
        name_en="Custom Muwashshah",
        sadr=["1011010", "10110"],
        ajuz=["1010110", "10110"],
    )
    # Non-mutating scoped processor copy
    scoped_proc = ArudProcessor().with_meters(muwashshah, prefer_custom=True)
    res_muw = scoped_proc.analyze_verse("فَاعِلَاتُنْ فَاعِلُنْ", "مُسْتَفْعِلُنْ فَاعِلُنْ")
    print(format_verse_report(res_muw, lang="en", style="compact", color=False))

    # 4. Custom Tafeela from Arabic + Custom ProsodicRule + Fluent MeterBuilder
    print("\n=== 4. Custom Tafeela + Custom Rule + MeterBuilder ===")
    custom_foot = TafeelaSpec.from_arabic("failatuk", "فَاعِلَاتُكْ")
    drop_tail = ProsodicRule.strip_suffix(
        "drop_tail",
        "10",
        name_ar="حذف الذيل",
        name_en="Drop Tail",
        cost=0,
    )
    built_spec = (
        MeterBuilder("neo_classic", "وزن مستحدث", "Neo-Classical Meter")
        .add_foot(custom_foot)
        .add_foot("فَعُولُنْ")
        .arud_darb(SALIM, [SALIM, HADHF, drop_tail])
        .variation("custom")
        .build()
    )
    built_proc = ArudProcessor(registry=MeterRegistry.from_specs([built_spec]))
    res_built = built_proc.analyze_verse("فَاعِلَاتُكْ فَعُولُنْ", "فَاعِلَاتُكْ فَعُو")
    print(format_verse_report(res_built, lang="en", style="compact", color=False))

    # 5. Declarative TOML Registry Loading (stdlib tomllib — zero deps)
    print("\n=== 5. TOML Declarative Custom Meter ===")
    toml_spec = """
[[meters]]
key = "toml_duo"
name_ar = "ثنائي التومل"
name_en = "TOML Duo"
variation = "custom"
sadr_feet = ["مفاعيلن", "فعولن"]
"""
    toml_registry = MeterRegistry.from_toml(toml_spec)
    toml_proc = ArudProcessor(registry=toml_registry)
    res_toml = toml_proc.analyze_verse("مَفَاعِيلُنْ فَعُولُنْ", "مَفَاعِيلُنْ فَعُولُنْ")
    print(format_verse_report(res_toml, lang="en", style="compact", color=False))


if __name__ == "__main__":
    main()

# Custom, Muhmal & Free-Verse Meters (البحور المخصصة والمهملة وشعر التفعيلة)

PyArud provides a fully declarative, immutable, zero-global-state API for defining and scanning meters beyond the 16 classical Farahidian Buhur:

- **البحور المهملة (6 Neglected Circle Meters)**: *المستطيل، الممتد، المتوفر، المتئد، المنسرد، المطرد* (built-in opt-in pack `MUHMAL_METERS`).
- **شعر التفعيلة / الشعر الحر (Modern Arabic Free Verse)**: Variable-length single-shatr lines repeating a foot `min_feet..max_feet` times.
- **الموشحات الأندلسية (Andalusian Muwashshah) & Asymmetric Meters**: Independent Sadr and Ajuz foot sequences.
- **Personal / Experimental Meters**: Custom taf'ilat (from binary strings or diacritized Arabic), custom zihaf/'ilal rules, fluent `MeterBuilder`, and zero-dependency JSON/TOML definitions usable from both Python and the `pyarud` CLI (`--custom-meters`).

---

## 1. Opt-In Farahidian Neglected Meters (`MUHMAL_METERS`)

Default `ArudProcessor()` contains **only** the 16 classical meters so classical accuracy is never affected. Opt in to all 6 neglected Farahidian circle meters with `include_muhmal=True` (or `--include-muhmal` on the CLI):

<div class="verse-couplet">
  <div class="verse-header">
    <span class="verse-meter-badge">بحر المستطيل · Al-Mustateel (Muhmal · دائرة المختلف)</span>
    <span class="verse-poet">شاهد بحر المستطيل · Inverted Taweel</span>
  </div>
  <div class="verse-body" dir="rtl">
    <div class="verse-sadr">لَقَدْ هَاجَ اشْتِيَاقِي غَزَالٌ فِي المَرَاعِي</div>
    <div class="verse-divider" aria-hidden="true">❖</div>
    <div class="verse-ajuz">أَمِيرُ الحُسْنِ يَزْهُو عَلَى كُلِّ البِقَاعِ</div>
  </div>
</div>

<div class="foot-strip" dir="rtl">
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">مَفَاعِيلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">لقد هاجش</span>
  </div>
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">فَعُولُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">تياقي</span>
  </div>
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">مَفَاعِيلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">غزالن فل</span>
  </div>
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">فَعُولُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">مراعي</span>
  </div>
</div>

=== "Python API"

    ```python
    from pyarud import ArudProcessor

    processor = ArudProcessor(include_muhmal=True)

    # Al-Mustateel (بحر المستطيل): مفاعيلن فعولن مفاعيلن فعولن
    res = processor.analyze_verse(
        "لَقَدْ هَاجَ اشْتِيَاقِي غَزَالٌ فِي المَرَاعِي",
        "أَمِيرُ الحُسْنِ يَزْهُو عَلَى كُلِّ البِقَاعِ",
    )
    print(res.meter_key, res.meter_name_ar, res.bahr_type, res.is_valid)
    # mustateel بحر المستطيل muhmal True
    ```

=== "CLI"

    ```bash
    pyarud scan \
      --sadr "لَقَدْ هَاجَ اشْتِيَاقِي غَزَالٌ فِي المَرَاعِي" \
      --ajuz "أَمِيرُ الحُسْنِ يَزْهُو عَلَى كُلِّ البِقَاعِ" \
      --include-muhmal --format json
    ```

| Key (`MUHMAL_METERS`) | Arabic Name | Circle | Hemistich Feet |
| :--- | :--- | :--- | :--- |
| `mustateel` | بحر المستطيل | دائرة المختلف | <span class="arabic-inline" dir="rtl">مفاعيلن فعولن مفاعيلن فعولن</span> |
| `mumtadd` | بحر الممتد | دائرة المختلف | <span class="arabic-inline" dir="rtl">فاعلن فاعلاتن فاعلن فاعلاتن</span> |
| `mutawaffir` | بحر المتوفر | دائرة المؤتلف | <span class="arabic-inline" dir="rtl">فاعلاتُكَ فاعلاتُكَ فاعلن</span> |
| `muttaid` | بحر المتئد | دائرة المشتبه | <span class="arabic-inline" dir="rtl">فاعلاتن فاعلاتن مستفعِ لن</span> |
| `munsarid` | بحر المنسرد | دائرة المشتبه | <span class="arabic-inline" dir="rtl">مفاعيلن مفاعيلن فاعِ لاتن</span> |
| `muttarid` | بحر المطرد | دائرة المشتبه | <span class="arabic-inline" dir="rtl">فاعِ لاتن مفاعيلن مفاعيلن</span> |

---

## 2. Declarative Custom Meters (`MeterSpec`)

=== "Classical Taf'ilat (`from_tafeelat`)"

    ```python
    from pyarud import ArudProcessor, MeterSpec
    from pyarud.meters.specs import HADHF, QABADH, SALIM

    custom_meter = MeterSpec.from_tafeelat(
        key="neo_taweel",
        name_ar="طويل مستحدث",
        name_en="Neo-Taweel",
        feet=["مفاعيلن", "فعولن", "مفاعيلن", "فعولن"],
        arud_darb={SALIM: (SALIM, QABADH, HADHF)},
    )

    # Non-mutating scoped processor (original ArudProcessor() is untouched)
    proc = ArudProcessor().with_meters(custom_meter, prefer_custom=True)
    res = proc.analyze_verse(
        "لَقَدْ هَاجَ اشْتِيَاقِي غَزَالٌ فِي المَرَاعِي",
        "أَمِيرُ الحُسْنِ يَزْهُو عَلَى كُلِّ البِقَاعِ",
    )
    print(res.meter_key, res.is_valid)
    ```

=== "Asymmetric Muwashshah (`from_patterns`)"

    Ideal for Andalusian *Muwashshah* or personal rhythms where Sadr and Ajuz carry distinct foot sequences:

    ```python
    from pyarud import ArudProcessor, MeterRegistry, MeterSpec

    muwashshah = MeterSpec.from_patterns(
        key="my_muwashshah",
        name_ar="موشّح خاص",
        name_en="Custom Muwashshah",
        sadr=["1011010", "10110"],
        ajuz=["1010110", "10110"],
    )

    proc = ArudProcessor(registry=MeterRegistry.from_specs([muwashshah]))
    res = proc.analyze_verse("فَاعِلَاتُنْ فَاعِلُنْ", "مُسْتَفْعِلُنْ فَاعِلُنْ")
    print(res.meter_key, res.is_valid)  # my_muwashshah True
    ```

=== "Free Verse — شعر التفعيلة (`free_verse`)"

    Define variable-length single-shatr *التفعيلة* meters supporting both bounded NFA/DP exact parsing and slot-Viterbi broken-line diagnostics:

    ```python
    from pyarud import ArudProcessor, MeterRegistry, MeterSpec
    from pyarud.meters.specs import EDMAAR, HATHATH, MUTAFAELON, QATAA, SALIM

    free_kamel = MeterSpec.free_verse(
        key="tafeela_kamel",
        name_ar="تفعيلة الكامل",
        name_en="Free-Verse Kamel",
        foot=MUTAFAELON,
        min_feet=1,
        max_feet=10,
        ending_rules=(SALIM, EDMAAR, QATAA, HATHATH),
    )

    proc = ArudProcessor(registry=MeterRegistry.from_specs([free_kamel]))
    line = proc.analyze_verse("مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ")
    print(line.meter_key, line.bahr_type, len(line.sadr.feet) if line.sadr else 0, line.is_valid)
    ```

---

## 3. Custom Taf'ilat, Custom Rules & Fluent `MeterBuilder`

Build completely custom feet directly from diacritized Arabic (`TafeelaSpec.from_arabic`) and declarative pattern-transform rules (`ProsodicRule`: `delete_at`, `quiesce_at`, `append_pattern`, `strip_suffix`, `explicit`, `compose`):

```python
from pyarud import ArudProcessor, MeterBuilder, MeterRegistry, ProsodicRule, TafeelaSpec
from pyarud.meters.specs import HADHF, SALIM

# Derive binary pattern directly from vocalized Arabic
failatuk = TafeelaSpec.from_arabic("failatuk", "فَاعِلَاتُكْ")

# Declarative rule factories: delete_at, quiesce_at, append_pattern, strip_suffix, explicit, compose
short_end = ProsodicRule.strip_suffix(
    "short_end",
    "10",
    name_ar="حذف النهاية",
    name_en="Short End",
    cost=0,
)

spec = (
    MeterBuilder("custom_builder_meter", "بحر المبنِيّ", "Builder Meter")
    .add_foot(failatuk)
    .add_foot("فَعُولُنْ")
    .arud_darb(SALIM, [SALIM, HADHF, short_end])
    .variation("custom")
    .build()
)

proc = ArudProcessor(registry=MeterRegistry.from_specs([spec]))
res = proc.analyze_verse("فَاعِلَاتُكْ فَعُولُنْ", "فَاعِلَاتُكْ فَعُو")
print(res.meter_key, res.is_valid)
```

---

## 4. Zero-Dependency TOML & JSON Loading

Load custom meter packs from TOML (`tomllib`) or JSON (`json`) — the exact same files work with both `MeterRegistry.from_toml()`/`from_json()` and `pyarud scan --custom-meters`:

=== "TOML (Python)"

    ```python
    from pyarud import ArudProcessor, MeterRegistry

    toml_data = """
    [[meters]]
    key = "duo_toml"
    name_ar = "وزن تومل"
    name_en = "TOML Duo"
    variation = "custom"
    sadr_feet = ["مفاعيلن", "فعولن"]
    """

    registry = MeterRegistry.from_toml(toml_data)
    proc = ArudProcessor(registry=registry)
    res = proc.analyze_verse("مَفَاعِيلُنْ فَعُولُنْ", "مَفَاعِيلُنْ فَعُولُنْ")
    print(res.meter_key, res.is_valid)
    ```

=== "JSON (Python)"

    ```python
    from pyarud import ArudProcessor, MeterRegistry

    json_data = """
    {
      "meters": [
        {
          "key": "hurr_ramal",
          "name_ar": "شعر التفعيلة (الرمل الحر)",
          "name_en": "Free-Verse Ramal",
          "variation": "free_verse",
          "single_shatr": true,
          "repeat_range": [1, 8],
          "sadr_feet": ["فاعلاتن"],
          "arud_darb_rules": ["NoZehafNorEllah", "Khaban", "Hadhf", "Qasar"]
        }
      ]
    }
    """

    registry = MeterRegistry.from_json(json_data)
    proc = ArudProcessor(registry=registry)
    res = proc.analyze_verse("فَاعِلَاتُنْ فَاعِلَاتُنْ فَاعِلَاتُنْ")
    print(res.meter_key, res.is_valid)
    ```

---

## 5. Scoped `MeterRegistry` & Precedence Rules

!!! info "Immutability & Disambiguation Guarantees"
    - **Zero global mutation**: `registry.with_meters(...)`, `registry.without_meters(...)`, and `processor.with_meters(...)` always return **new** immutable instances while sharing compiled grammars for untouched meters.
    - **Tiered disambiguation**: By default, exact ties prefer `classical > muhmal > custom` so classical 16-meter accuracy is never degraded. Pass `prefer_custom=True` (or `--prefer-custom`, higher `priority=...`, or `forced_meter="my_key"`) when custom meters should win ties.
    - **Strict validation**: Malformed specs raise `InvalidMeterSpecError`, and querying an unregistered `forced_meter` raises `MeterNotFoundError`.

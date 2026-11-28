# Custom Meters, Free Verse (*Shi'r al-Taf'ilah*) & Muhmal Meters

`pyarud` is not restricted to the 16 classical meters. You can activate the **6 classical *Muhmal* circle meters** with `--include-muhmal`, or define any **custom meter**, **asymmetric *muwashshah***, or **free-verse (*شعر التفعيلة*)** pattern in TOML or JSON and pass it via `--custom-meters`.

---

## 1. The 6 Opt-In Muhmal Circle Meters (`--include-muhmal`)

Derived from Al-Khalil's five prosodic circles (*الدوائر العروضية*) but unused in classical canonical poetry; disabled by default so they never steal classical scansion unless explicitly requested:

| `meter_key` | Arabic Name | English Name | Hemistich Feet | Binary Pattern |
| :--- | :--- | :--- | :--- | :--- |
| `mustateel` | بحر المستطيل | Al-Mustateel | مفاعيلن فعولن مفاعيلن فعولن | `1101010 11010 1101010 11010` |
| `mumtadd` | بحر الممتد | Al-Mumtadd | فاعلن فاعلاتن فاعلن فاعلاتن | `10110 1011010 10110 1011010` |
| `mutawaffir` | بحر المتوفر | Al-Mutawaffir | فاعلاتُكَ فاعلاتُكَ فاعلن | `1011011 1011011 10110` |
| `muttaid` | بحر المتئد | Al-Muttaid | فاعلاتن فاعلاتن مستفع لن | `1011010 1011010 1010110` |
| `munsarid` | بحر المنسرد | Al-Munsarid | مفاعيلن مفاعيلن فاع لاتن | `1101010 1101010 1011010` |
| `muttarid` | بحر المطرد | Al-Muttarid | فاع لاتن مفاعيلن مفاعيلن | `1011010 1101010 1101010` |

---

## 2. CLI & Python Usage

```bash
# List classical + Muhmal meters
pyarud meters --include-muhmal --format json

# Scan against a custom TOML/JSON meter file (repeatable --custom-meters)
pyarud scan --sadr "فَاعِلَاتُنْ فَاعِلُنْ" --ajuz "مُسْتَفْعِلُنْ فَاعِلُنْ" --custom-meters custom_meters.toml --prefer-custom --format json

# Force a specific custom meter key (free verse / shi'r al-taf'ilah)
pyarud scan --sadr "فَاعِلَاتُنْ فَاعِلَاتُنْ فَاعِلَاتُنْ" --custom-meters free_verse.toml --meter hurr_ramal --strict --format json
```

In Python:

```python
from pyarud import ArudProcessor, MeterRegistry

custom = MeterRegistry.from_toml("custom_meters.toml")
proc = ArudProcessor().with_meters(*custom, prefer_custom=True)
```

---

## 3. Copy-Pasteable TOML Recipes

A TOML file may define a **single meter** at top level OR multiple meters under `[[meters]]`.

### Recipe A: Free Verse (*Shi'r al-Taf'ilah* / شعر التفعيلة) with `repeat_range`

Use `single_shatr = true` and `repeat_range = [min_feet, max_feet]` on a single base foot. For single-shatr meters, `arud_darb_rules` is a flat list of allowed line-ending rule keys.

```toml
[[meters]]
key = "hurr_ramal"
name_ar = "شعر التفعيلة (الرمل الحر)"
name_en = "Free-Verse Ramal"
variation = "free_verse"
tier = "custom"
single_shatr = true
repeat_range = [1, 8]
sadr_feet = ["فاعلاتن"]
arud_darb_rules = ["NoZehafNorEllah", "Khaban", "Hadhf", "Qasar", "Tasbeegh"]
```

### Recipe B: Asymmetric *Muwashshah* (الموشح) with Different Sadr & Ajuz Feet

Provide both `sadr_feet` and `ajuz_feet`. Each foot slot may be a classical tafeela name (`"فاعلاتن"`, `"مستفعلن"`, `"fawlon"`, etc.) or an object `{ tafeela = "...", allowed_rules = [...], disallowed_rules = [...], extra_patterns = [...] }`.

```toml
[[meters]]
key = "muwashshah_andalus"
name_ar = "موشح أندلسي"
name_en = "Andalusian Muwashshah"
variation = "muwashshah"
tier = "custom"
sadr_feet = ["فاعلاتن", "فاعلن"]
ajuz_feet = ["مستفعلن", "فاعلن"]

[meters.arud_darb_rules]
NoZehafNorEllah = ["NoZehafNorEllah", "Khaban"]
Khaban = ["NoZehafNorEllah", "Khaban"]
```

### Recipe C: Custom `ProsodicRule` Operations & Custom `TafeelaSpec`

Supported declarative rule `spec.op` primitives:
- `delete_at`: `{ op = "delete_at", index = 1, expected = "0" }` (0-indexed bit removal; `expected` optional)
- `quiesce_at`: `{ op = "quiesce_at", index = 1 }` (turns `1` at `index` into `0`)
- `append_pattern`: `{ op = "append_pattern", suffix = "10", require_suffix = "110" }` (`require_suffix` optional)
- `strip_suffix`: `{ op = "strip_suffix", suffix = "10", replace_with = "" }` (`replace_with` optional)
- `explicit`: `{ op = "explicit", mapping = { "1011010" = "101010" } }`
- `compose`: `{ op = "compose", rules = ["rule_a", "rule_b"] }` (topologically resolved in any order)

```toml
[[meters]]
key = "bahr_al_nahar"
name_ar = "بحر النهار"
name_en = "Al-Nahar"
variation = "custom"
tier = "custom"
sadr_feet = ["faelaton_nahar", "faelaton_nahar"]

[[meters.custom_rules]]
key = "nahar_tail"
name_ar = "تقصير النهار"
name_en = "Nahar Tail"
kind = "illah"
cost = 0
is_illah = true
spec = { op = "strip_suffix", suffix = "10" }

[[meters.custom_rules]]
key = "nahar_compound"
name_ar = "خبن وتقصير النهار"
name_en = "Nahar Khaban + Tail"
kind = "compound"
cost = 1
is_illah = true
spec = { op = "compose", rules = ["Khaban", "nahar_tail"] }

[[meters.custom_tafeelat]]
key = "faelaton_nahar"
name_ar = "فاعلاتن النهار"
name_en = "Faelaton-Nahar"
pattern = "1011010"
ending_unit = "sabab_khafif"
allowed_zihafs = ["Khaban"]

[meters.arud_darb_rules]
NoZehafNorEllah = ["NoZehafNorEllah", "nahar_tail", "nahar_compound"]
nahar_tail = ["nahar_tail", "nahar_compound"]
```

---

## 4. Copy-Pasteable JSON Recipe

JSON files accept a single meter object `{...}`, a top-level array `[...]`, or `{"meters": [...]}`:

```json
{
  "meters": [
    {
      "key": "dubayt_custom",
      "name_ar": "الدوبيت المخصص",
      "name_en": "Custom Dubayt",
      "variation": "custom",
      "tier": "custom",
      "custom_tafeelat": [
        {
          "key": "faelon_dubayt",
          "name_ar": "فعلن الدوبيت",
          "name_en": "Faelon-Dubayt",
          "pattern": "1010110",
          "ending_unit": "watad_majmu",
          "allowed_zihafs": ["Khaban", "Tay"]
        }
      ],
      "sadr_feet": ["faelon_dubayt", "مستفعلن", "فاعلن"],
      "arud_darb_rules": {
        "NoZehafNorEllah": ["NoZehafNorEllah", "Qataa"],
        "Khaban": ["Khaban", "Qataa"]
      }
    }
  ]
}
```

---

## 5. Schema Quick Reference (`MeterSpec.from_dict`)

| Field | Type | Required | Notes |
| :--- | :--- | :--- | :--- |
| `key` | `string` | Yes | Unique lowercase identifier (used with `--meter`). |
| `name_ar` / `name_en` | `string` | No | Display names (default to `key`). |
| `variation` | `string` | No | e.g., `"tam"`, `"majzoo"`, `"free_verse"`, `"muwashshah"`, `"custom"`. |
| `tier` | `"custom" \| "muhmal" \| "classical"` | No | Defaults to `"custom"`. Use `--prefer-custom` to outrank classical ties. |
| `single_shatr` | `bool` | No | `true` for one-hemistich / free-verse lines (default `false`). |
| `sadr_feet` (or `feet`) | `list[str \| FootSlot]` | Yes | Built-in Arabic/English tafeela names or `custom_tafeelat` keys. |
| `ajuz_feet` | `list[str \| FootSlot]` | No | Omit to mirror `sadr_feet`; set for asymmetric *muwashshah*. |
| `repeat_range` | `[int, int]` | No | `[min, max]` repetitions of a 1-foot `sadr_feet` template (*shi'r al-taf'ilah*). |
| `arud_darb_rules` | `dict[str, list[str]]` or `list[str]` | No | Dict for 2-shatr meters (`arud -> [darbs]`); list for `single_shatr = true`. Defaults to `NoZehafNorEllah`. |
| `tasri_pairs` / `extended_pairs` | `list[[str, str]]` | No | Optional `[arud_rule, darb_rule]` pairs allowed on verse 1 / extended forms. |
| `adjacent_constraints` | `list[object]` | No | `{ left_rule, right_rule, slot_index?, penalty?, forbidden?, name_ar? }`. |
| `custom_rules` | `list[object]` | No | Custom `ProsodicRule` definitions (order-independent topological resolution). |
| `custom_tafeelat` | `list[object]` | No | Custom `TafeelaSpec` definitions (`key`, `pattern`, `ending_unit`, `allowed_zihafs`). |

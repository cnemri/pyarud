# Quick Start

Get started analyzing Arabic poetry, extracting phonetic *Kitabah 'Arudiyyah*, and inspecting rhymes with **PyArud** in under 5 minutes.

!!! note "Tashkeel (Diacritics) Requirement"
    Arabic meter depends on exact short vowels (*harakat*), *shaddah*, and *sukun*. Provide vocalized text for deterministic scansion, or check coverage first with `validate_tashkeel(text)`.

<div class="verse-couplet">
  <div class="verse-header">
    <span class="verse-meter-badge">بَحْرُ الوَافِر · Al-Wafer (Tam) · تصريع ✓</span>
    <span class="verse-poet">أبو الطيب المتنبي</span>
  </div>
  <div class="verse-body" dir="rtl">
    <div class="verse-sadr">إِذَا غَامَرْتَ فِي شَرَفٍ مَرُومِ</div>
    <div class="verse-divider" aria-hidden="true">✦</div>
    <div class="verse-ajuz">فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ</div>
  </div>
  <div class="foot-strip" dir="rtl">
    <div class="foot-chip foot-chip--zihaf">
      <span class="foot-ar">مَفَاعِيلُنْ</span>
      <span class="foot-bits">1101010</span>
      <span class="foot-meta">إذا غامر · معصوبة</span>
    </div>
    <div class="foot-chip foot-chip--salim">
      <span class="foot-ar">مُفَاعَلَتُنْ</span>
      <span class="foot-bits">1101110</span>
      <span class="foot-meta">ت في شرفن · سالمة</span>
    </div>
    <div class="foot-chip foot-chip--illah">
      <span class="foot-ar">فَعُولُنْ</span>
      <span class="foot-bits">11010</span>
      <span class="foot-meta">مرومي · مقطوفة</span>
    </div>
    <div class="foot-chip foot-chip--zihaf">
      <span class="foot-ar">مَفَاعِيلُنْ</span>
      <span class="foot-bits">1101010</span>
      <span class="foot-meta">فلا تقنع · معصوبة</span>
    </div>
    <div class="foot-chip foot-chip--zihaf">
      <span class="foot-ar">مَفَاعِيلُنْ</span>
      <span class="foot-bits">1101010</span>
      <span class="foot-meta">بما دونن · معصوبة</span>
    </div>
    <div class="foot-chip foot-chip--illah">
      <span class="foot-ar">فَعُولُنْ</span>
      <span class="foot-bits">11010</span>
      <span class="foot-meta">نجومي · مقطوفة</span>
    </div>
  </div>
  <div class="verse-footer">
    <span><strong>الروي:</strong> <span class="arabic-inline">م (كسرة)</span> · <strong>الردف:</strong> <span class="arabic-inline">و</span> · <strong>الوصل:</strong> <span class="arabic-inline">ي</span> · <strong>القافية:</strong> <span class="arabic-inline">المتواتر (مطلقة مردوفة موصولة بلين)</span></span>
  </div>
</div>

## 1. Single Verse Analysis

The primary entry point is `ArudProcessor` (also exported as `ArudhProcessor`):

```python
from pyarud import ArudProcessor, format_verse_report

processor = ArudProcessor()

sadr = "إِذَا غَامَرْتَ فِي شَرَفٍ مَرُومِ"
ajuz = "فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ"

# Returns a strongly typed VerseAnalysis object
verse_analysis = processor.analyze_verse(sadr, ajuz)

# Print a formatted Arabic or English report
print(format_verse_report(verse_analysis, lang="ar", style="pretty"))
```

### Direct Attribute Access

All prosodic, foot-level, and rhyme fields are strongly typed:

```python
print("Bahr Key:", verse_analysis.meter_key)          # 'wafer'
print("Bahr Arabic:", verse_analysis.meter_name_ar)   # 'بحر الوافر'
print("Variation:", verse_analysis.bahr_type)         # 'tam'
print("Score:", verse_analysis.score)                 # e.g. 0.9855 (strictly in [0.0, 1.0])
print("Valid:", verse_analysis.is_valid)              # True
print("Tasri':", verse_analysis.is_tasri)             # True

# Sadr details & per-foot Arudi text
if verse_analysis.sadr:
    print("Sadr Arudi Text:", verse_analysis.sadr.arudi_text)
    print("Sadr Pattern:", verse_analysis.sadr.pattern)
    for foot in verse_analysis.sadr.feet:
        print(
            f"  Foot {foot.foot_index + 1}: {foot.actual_tafeela} "
            f"(base={foot.base_tafeela}) | Pattern: {foot.actual_segment} "
            f"| Arudi: {foot.arudi_text} | Status: {foot.status} "
            f"| Rule: {foot.zihaf_name_ar}"
        )

# Qafiyah & Rhyme details
if verse_analysis.qafiyah:
    q = verse_analysis.qafiyah
    print(f"Rawi: {q.rawi} ({q.rawi_haraka}) | Class: {q.rhyme_classification}")
    print(f"Qafiyah Pattern: {q.qafiyah_pattern} ({q.qafiyah_type_ar})")
    print(f"Structure: {q.structural_type_ar} | Majra: {q.majra}")
```

---

## 2. Multi-Verse Poem Analysis

Use `analyze_poem()` to detect the poem's consensus meter, check homogeneity, detect opening-verse *Tasri'*, and find poem-level rhyme faults (*عيوب القافية*):

```python
from pyarud import ArudProcessor, format_poem_report

processor = ArudProcessor()

poem = [
    ("إِذَا غَامَرْتَ فِي شَرَفٍ مَرُومِ", "فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ"),
    ("فَطَعْمُ المَوْتِ فِي أَمْرٍ حَقِيرٍ", "كَطَعْمِ المَوْتِ فِي أَمْرٍ عَظِيمِ"),
    ("يَرَى الجُبَنَاءُ أَنَّ العَجْزَ عَقْلٌ", "وَتِلْكَ خَدِيعَةُ الطَّبْعِ اللَّئِيمِ"),
]

poem_analysis = processor.analyze_poem(poem)
print(format_poem_report(poem_analysis, lang="en", style="compact"))

print("Dominant Meter:", poem_analysis.meter_name_ar)
print("Homogeneous:", poem_analysis.is_homogeneous)
print("Opening Tasri':", poem_analysis.has_tasri)
print("Dominant Rawi:", poem_analysis.dominant_rawi)
print("Rhyme Faults:", poem_analysis.rhyme_faults)
print("Average Score:", poem_analysis.average_score)
print(f"Total Verses: {len(poem_analysis.verses)}")
```

---

## 3. Phonetic Alignment & Binary Patterns

If you only need Arudi phonetic transcription or guaranteed `1:1` letter-to-bit alignment:

```python
from pyarud import ArudiConverter

converter = ArudiConverter()

arudi_text, pattern = converter.prepare_text("مُسْتَفْعِلُنْ مَفْعُولَاتُ")
print("Arudi Text:", arudi_text)
print("Binary Pattern:", pattern)

# Exact 1:1 bit-to-character alignment
alignment = converter.align_pattern("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ")
print("First foot Arudi slice:", alignment.slice_arudi(0, 5))
```

---

## 4. UTF-8 JSON & Dictionary Serialization

Every analysis model provides `.to_dict()` and `.to_json(ensure_ascii=False)`:

```python
# Nested dictionary
data = verse_analysis.to_dict()

# UTF-8 JSON string (Arabic preserved cleanly)
json_output = verse_analysis.to_json(indent=2)
```

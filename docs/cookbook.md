# Cookbook: Common Recipes

Practical, copy-pasteable recipes for real-world poetry analysis, rhyme auditing, diacritic validation, and structured reporting with **PyArud**.

---

## 1. Analyzing a Poem (`Sadr | Ajuz`)

PyArud recognizes `|`, `...`, `***`, `*`, and `—` hemistich separators out of the box across both Python and CLI:

=== "Python API"

    ```python
    from pyarud import ArudProcessor, format_poem_report

    processor = ArudProcessor()
    lines = [
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ | بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ",
        "فَتُوضِحَ فَالْمِقْرَاةِ لَمْ يَعْفُ رَسْمُهَا | لِمَا نَسَجَتْهَا مِنْ جَنُوبٍ وَشَمْأَلِ",
    ]
    verses = [tuple(part.strip() for part in line.split("|", 1)) for line in lines if "|" in line]

    analysis = processor.analyze_poem(verses)
    print(format_poem_report(analysis, lang="ar", style="pretty"))
    ```

=== "CLI"

    ```bash
    pyarud scan --file poem.txt --poem --strict --format pretty
    ```

---

## 2. Filtering Verses by Specific Meter

```python
from pyarud import ArudProcessor, MeterKey

processor = ArudProcessor()
all_verses = [
    ("سَأَتْرُكُ حُبَّكُمْ مِنْ غَيْرِ بُغْضٍ", "وَلَكِنْ كَثْرَةُ الشُّرَكَاءِ فِيهِ"),
    ("إِذَا غَامَرْتَ فِي شَرَفٍ مَرُومِ", "فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ"),
]

wafer_verses = [
    (sadr, ajuz)
    for sadr, ajuz in all_verses
    if processor.analyze_verse(sadr, ajuz).meter_key == MeterKey.WAFER
]
print(f"Found {len(wafer_verses)} Wafer verses.")
```

---

## 3. Extracting Complete Qafiyah Details (Letters & 6 Movements)

<div class="verse-couplet">
  <div class="verse-header">
    <span class="verse-meter-badge">علم القافية · Al-Mutawatir (مطلقة مردوفة)</span>
    <span class="verse-poet">المتنبي · Rawi: م (kasra) · Ridf: و · Wasl: ي</span>
  </div>
  <div class="verse-body" dir="rtl">
    <div class="verse-sadr">إِذَا غَامَرْتَ فِي شَرَفٍ مَرُومِ</div>
    <div class="verse-divider" aria-hidden="true">❖</div>
    <div class="verse-ajuz">فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ</div>
  </div>
</div>

```python
from pyarud import QafiyahAnalyzer

analyzer = QafiyahAnalyzer()

ajuz = "فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ"
q = analyzer.analyze(ajuz)

print("Qafiyah Text:", q.qafiyah_text)
print("Qafiyah Arudi:", q.qafiyah_arudi)
print("Qafiyah Pattern:", q.qafiyah_pattern)
print("Rawi Letter:", q.rawi)                      # م
print("Rawi Haraka:", q.rawi_haraka)               # kasra
print("Wasl:", q.wasl)                             # ي
print("Ridf:", q.ridf)                             # و
print("Classification:", q.rhyme_classification)   # mutlaqah
print("Rhythmic Type:", q.qafiyah_type_ar)         # المتواتر
print("Structural Type:", q.structural_type_ar)
print("Majra / Hadhw:", q.majra, "/", q.hadhw)
```

---

## 4. Detecting Poem-Level Rhyme Faults (*عيوب القافية*)

!!! warning "Al-Iqwa' (`الإقواء`) Example"
    Shifting the *Rawi* vowel (*المجرى*) from **kasra** (<span class="arabic-inline" dir="rtl">فَحَوْمَلِ</span>) to **damma** (<span class="arabic-inline" dir="rtl">فَحَوْمَلُ</span>) triggers an error-level `iqwa` fault in `poem.rhyme_faults` (and exits `1` under `pyarud scan --strict`).

```python
from pyarud import ArudProcessor

processor = ArudProcessor()
verses_with_iqwa = [
    ("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ", "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"),
    ("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلُ", "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلُ"),
]

poem = processor.analyze_poem(verses_with_iqwa)
for fault in poem.rhyme_faults:
    print(f"[{fault.severity}] {fault.name_ar} ({fault.fault_type}): {fault.description_ar}")
```

---

## 5. Validating Diacritization (Tashkeel) Before Scansion

```python
from pyarud import ArudProcessor, TashkeelError, tashkeel_ratio

processor = ArudProcessor()
unvocalized = "قفا نبك من ذكرى حبيب ومنزل"

print("Tashkeel coverage:", f"{tashkeel_ratio(unvocalized):.0%}")
try:
    processor.validate_tashkeel(unvocalized, min_ratio=0.4, raise_on_error=True)
except TashkeelError as exc:
    print("Missing diacritics:", exc)
```

---

## 6. Phonetic Alignment & Single-Hemistich Scansion

```python
from pyarud import ArudiConverter, ArudProcessor

converter = ArudiConverter()
text = "عَلَى قَدْرِ أَهْلِ العَزْمِ تَأْتِي العَزَائِمُ"
alignment = converter.align_pattern(text)
print("Arudi:", alignment.arudi_text)
print("Pattern:", alignment.pattern)
assert len(alignment.arudi_text.replace(" ", "")) == len(alignment.pattern)

# Single-hemistich scansion
processor = ArudProcessor()
res = processor.analyze_verse("يَا دَارَ مَيَّةَ بِالعَلْيَاءِ فَالسَّنَدِ")
print("Meter:", res.meter_name_ar, "| Valid:", res.is_valid)
```

---

## 7. Exporting Markdown & UTF-8 JSON Reports

```python
from pyarud import ArudProcessor, format_verse_report

processor = ArudProcessor()
res = processor.analyze_verse(
    "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى",
    "فَحَقَّ الْجِهَادُ وَحَقَّ الْفِدَا",
)

# GitHub-Flavored Markdown (guaranteed ANSI-free)
md = format_verse_report(res, lang="en", style="markdown")
print(md)

# UTF-8 JSON (Arabic letters preserved without \uXXXX escaping)
json_text = res.to_json(indent=2)
print(json_text)
```

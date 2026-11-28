# Step-by-Step Analysis Tutorial

In this tutorial, we walk through analyzing a classical Arabic verse, inspecting its synchronized foot-by-foot scansion, intentionally breaking its meter, and seeing how PyArud's Viterbi DP localizes the exact defective foot.

---

## The Verse

We begin with a celebrated *Al-Baseet* verse by **Al-Mutanabbi**:

<div class="verse-couplet">
  <div class="verse-header">
    <span class="verse-meter-badge">بحر البسيط · Al-Baseet (Tam)</span>
    <span class="verse-poet">أبو الطيب المتنبي · Al-Mutanabbi</span>
  </div>
  <div class="verse-body" dir="rtl">
    <div class="verse-sadr">أَنَامُ مِلْءَ جُفُونِي عَنْ شَوَارِدِهَا</div>
    <div class="verse-divider" aria-hidden="true">❖</div>
    <div class="verse-ajuz">وَيَسْهَرُ الْخَلْقُ جَرَّاهَا وَيَخْتَصِمُ</div>
  </div>
</div>

---

## Step 1: Arudi Phonetic Alignment

First, PyArud compiles standard Arabic spelling into phonetic Arudi script and a `1:1` aligned binary pattern (<span class="bits-mono"><span class="bit-1">1</span></span> = *Mutaharrik*, <span class="bits-mono"><span class="bit-0">0</span></span> = *Sakin*):

```python
from pyarud import ArudiConverter

converter = ArudiConverter()
sadr = "أَنَامُ مِلْءَ جُفُونِي عَنْ شَوَارِدِهَا"

alignment = converter.align_pattern(sadr)
print(f"Arudi Text: {alignment.arudi_text}")
print(f"Pattern:    {alignment.pattern}")
```

---

## Step 2: Full Meter & Foot Scansion

Now pass both hemistichs to `ArudProcessor.analyze_verse()`:

```python
from pyarud import ArudProcessor, format_verse_report

processor = ArudProcessor()
analysis = processor.analyze_verse(
    "أَنَامُ مِلْءَ جُفُونِي عَنْ شَوَارِدِهَا",
    "وَيَسْهَرُ الْخَلْقُ جَرَّاهَا وَيَخْتَصِمُ",
)

print(f"Detected meter: {analysis.meter_key} ({analysis.meter_name_ar}, {analysis.bahr_type})")
print(f"Score: {analysis.score:.2%} | Valid: {analysis.is_valid}")
print(format_verse_report(analysis, lang="en", style="pretty", color=False))
```

PyArud parses the Sadr cleanly into *Al-Baseet Tam* (`مستفعلن فاعلن مستفعلن فاعلن` with permitted *Khaban* zihafs):

<div class="foot-strip" dir="rtl">
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">مَفَاعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">أنام مل · الخبن (OK)</span>
  </div>
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">فَعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">ء جفو · الخبن (OK)</span>
  </div>
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">مُسْتَفْعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">ني عن شوا · سالمة (OK)</span>
  </div>
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">فَعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">ردها · الخبن (العروض OK)</span>
  </div>
</div>

---

## Step 3: Introducing a Metrical Defect

Now remove <span class="arabic-inline" dir="rtl">مِلْءَ</span> from the Sadr and pass `forced_meter="baseet"` so PyArud aligns the damaged verse against *Al-Baseet* via slot-level Viterbi DP:

```python
broken = processor.analyze_verse(
    "أَنَامُ جُفُونِي عَنْ شَوَارِدِهَا",
    "وَيَسْهَرُ الْخَلْقُ جَرَّاهَا وَيَخْتَصِمُ",
    forced_meter="baseet",
)

print(f"Valid: {broken.is_valid} | Score: {broken.score:.2%}")
if broken.sadr:
    for foot in broken.sadr.feet:
        print(
            f"Foot {foot.foot_index + 1}: [{foot.status}] "
            f"expected={foot.expected_pattern:<8} got={foot.actual_segment:<8} "
            f"arudi=«{foot.arudi_text}»"
        )
for err in broken.errors:
    print("Error:", err)
```

Notice how the slot-level Viterbi DP keeps feet 2, 3, and 4 aligned while isolating the exact damage to **Foot 1**:

<div class="foot-strip" dir="rtl">
  <div class="foot-chip foot-chip--broken">
    <span class="foot-ar">أنا</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">BROKEN · expected 11110</span>
  </div>
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">فَعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">م جفو · OK</span>
  </div>
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">مُسْتَفْعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">ني عن شوا · OK</span>
  </div>
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">فَعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">ردها · OK</span>
  </div>
</div>

!!! tip "Why `forced_meter` Is Essential During Composition"
    Passing `forced_meter="baseet"` (or `--meter baseet` in the CLI) tells PyArud *"I intend Al-Baseet — show me every foot where my draft deviates."* If an unregistered meter key is passed, PyArud raises `MeterNotFoundError` cleanly instead of silently failing.

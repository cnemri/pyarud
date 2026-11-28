---
hide:
  - navigation
  - toc
---

<div class="pyarud-hero">
  <div class="pyarud-hero-inner">
    <div class="pyarud-hero-kicker">Classical Farahidian Prosody · Modern Computational Engine</div>
    <h1 class="pyarud-hero-title">PyArud <span class="pyarud-hero-ar">پَايْعَرُوضْ</span></h1>
    <p class="pyarud-hero-subtitle">
      A deterministic, zero-dependency Python library, CLI, and AI Agent Skill for Arabic prosody
      (<em>علم العروض</em>), rhyme analysis (<em>علم القافية</em>), and extensible custom &amp; free-verse meters.
    </p>
    <div class="pyarud-hero-actions">
      <a href="quickstart/">Get Started →</a>
      <a href="meters/">Explore the 16 Meters</a>
      <a href="cli/">CLI Reference</a>
      <a href="custom_meters/">Custom Bahrs</a>
    </div>
  </div>
</div>

<div class="verse-couplet">
  <div class="verse-header">
    <span class="verse-meter-badge">بَحْرُ الطَّوِيل · Al-Taweel (Tam) · تصريع ✓</span>
    <span class="verse-poet">امرؤ القيس — المعلّقة</span>
  </div>
  <div class="verse-body" dir="rtl">
    <div class="verse-sadr">قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ</div>
    <div class="verse-divider" aria-hidden="true">✦</div>
    <div class="verse-ajuz">بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ</div>
  </div>
  <div class="foot-strip" dir="rtl">
    <div class="foot-chip foot-chip--salim">
      <span class="foot-ar">فَعُولُنْ</span>
      <span class="foot-bits">11010</span>
      <span class="foot-meta">قفا نب · سالمة</span>
    </div>
    <div class="foot-chip foot-chip--salim">
      <span class="foot-ar">مَفَاعِيلُنْ</span>
      <span class="foot-bits">1101010</span>
      <span class="foot-meta">ك من ذكرى · سالمة</span>
    </div>
    <div class="foot-chip foot-chip--salim">
      <span class="foot-ar">فَعُولُنْ</span>
      <span class="foot-bits">11010</span>
      <span class="foot-meta">حبيبن · سالمة</span>
    </div>
    <div class="foot-chip foot-chip--zihaf">
      <span class="foot-ar">مَفَاعِلُنْ</span>
      <span class="foot-bits">110110</span>
      <span class="foot-meta">ومنزلي · مقبوضة</span>
    </div>
    <div class="foot-chip foot-chip--salim">
      <span class="foot-ar">فَعُولُنْ</span>
      <span class="foot-bits">11010</span>
      <span class="foot-meta">بسقطل · سالمة</span>
    </div>
    <div class="foot-chip foot-chip--salim">
      <span class="foot-ar">مَفَاعِيلُنْ</span>
      <span class="foot-bits">1101010</span>
      <span class="foot-meta">لوى بيند · سالمة</span>
    </div>
    <div class="foot-chip foot-chip--zihaf">
      <span class="foot-ar">فَعُولُ</span>
      <span class="foot-bits">1101</span>
      <span class="foot-meta">دخول · مقبوضة</span>
    </div>
    <div class="foot-chip foot-chip--zihaf">
      <span class="foot-ar">مَفَاعِلُنْ</span>
      <span class="foot-bits">110110</span>
      <span class="foot-meta">فحوملي · مقبوضة</span>
    </div>
  </div>
  <div class="verse-footer">
    <span><strong>الروي:</strong> <span class="arabic-inline">ل (كسرة)</span> · <strong>الوصل:</strong> <span class="arabic-inline">ي</span> · <strong>القافية:</strong> <span class="arabic-inline">فَحَوْمَلِ — المتدارك (مطلقة مجردة موصولة بلين)</span></span>
    <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
  </div>
</div>

<div class="pyarud-metrics">
  <div class="pyarud-metric">
    <strong>16 + 6</strong>
    <span>Classical Buhur + Opt-in Muhmal</span>
  </div>
  <div class="pyarud-metric">
    <strong>0 Deps</strong>
    <span>Pure Python 3.12+ Stdlib</span>
  </div>
  <div class="pyarud-metric">
    <strong>~10k / s</strong>
    <span>1:1 Arudi Scansion Speed</span>
  </div>
  <div class="pyarud-metric">
    <strong>10 Faults</strong>
    <span>Complete Qafiyah &amp; Rhyme Engine</span>
  </div>
</div>

## Capabilities

<div class="pyarud-cards">
  <div class="pyarud-card">
    <h3>Exact Farahidian Grammar</h3>
    <p>Deterministic parsing across all 16 classical Buhur (29 authentic forms) with Arudh–Dharb pairing, <em>Tasri'</em>, <em>Muraqabah</em>, <em>Mu'aqabah</em>, and <em>I'timad</em>.</p>
    <a href="meters/">Explore Meters →</a>
  </div>
  <div class="pyarud-card">
    <h3>1:1 Kitabah 'Arudiyyah</h3>
    <p>Inflection-preserving phonetic compilation with strict character-to-bit bijection, solar assimilation, <em>Iltiqa' al-Sakinayn</em>, and exact foot spans.</p>
    <a href="theory/writing/">Arudi Writing Rules →</a>
  </div>
  <div class="pyarud-card">
    <h3>Complete Qafiyah &amp; Faults</h3>
    <p>Extracts all 6 rhyme letters, 6 classical movements, structural types, opening <em>Tasri'</em>, and poem-level faults (<em>الإقواء، الإصراف، الإكفاء، الإجازة، السناد، الإيطاء</em>).</p>
    <a href="quickstart/">See Qafiyah Output →</a>
  </div>
  <div class="pyarud-card">
    <h3>Custom &amp; Free-Verse Bahrs</h3>
    <p>Build custom meters, asymmetric <em>Muwashshah</em> patterns, and modern <em>Taf'ilah</em> free verse via immutable Python specs, TOML, or JSON.</p>
    <a href="custom_meters/">Define Custom Meters →</a>
  </div>
  <div class="pyarud-card">
    <h3>Slot-Viterbi Diagnostics</h3>
    <p>When a verse is metrically broken, slot-level Viterbi DP pinpoints exact <code>broken</code>, <code>missing</code>, and <code>extra_bits</code> feet with Arabic slices.</p>
    <a href="tutorials/debugging/">Debugging Guide →</a>
  </div>
  <div class="pyarud-card">
    <h3>Zero-Dep CLI &amp; Agent Skill</h3>
    <p>Ships <code>pyarud</code> / <code>arud</code> CLI with UTF-8 JSON &amp; <code>--strict</code> CI exit codes, plus an open <code>skills/arud/SKILL.md</code> skill for AI poetry workflows.</p>
    <a href="cli/">CLI Documentation →</a>
  </div>
</div>

## Quick Start

=== "Python"

    ```python
    from pyarud import ArudProcessor, format_verse_report

    processor = ArudProcessor()

    # Analyze Al-Mutanabbi's famous Al-Wafer verse
    sadr = "إِذَا غَامَرْتَ فِي شَرَفٍ مَرُومِ"
    ajuz = "فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ"

    analysis = processor.analyze_verse(sadr, ajuz)
    print(format_verse_report(analysis))

    print("Meter:", analysis.meter_name_ar)                  # بحر الوافر
    print("Key:", analysis.meter_key)                        # wafer
    print("Score:", analysis.score)                          # <= 1.0
    if analysis.qafiyah:
        print("Rawi:", analysis.qafiyah.rawi)                # م
        print("Classification:", analysis.qafiyah.rhyme_classification)  # mutlaqah
        print("Structure:", analysis.qafiyah.structural_type_ar)
    ```

=== "CLI"

    ```bash
    # Install once — registers both `pyarud` and `arud`
    pip install pyarud

    # Pretty Arabic scansion with foot-by-foot alignment & Qafiyah
    pyarud scan "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ ... بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"

    # Strict UTF-8 JSON for CI pipelines and AI agents (exit 0 = valid, 1 = broken)
    pyarud scan --sadr "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى" \
                --ajuz "فَحَقَّ الْجِهَادُ وَحَقَّ الْفِدَا" \
                --format json --strict
    ```

=== "Custom Bahrs"

    ```python
    from pyarud import ArudProcessor, MeterSpec

    # Modern Arabic free-verse (شعر التفعيلة) using Kamel feet (1–6 repeats)
    kamel_free = MeterSpec.free_verse(
        key="kamel_free",
        name_ar="تفعيلة الكامل الحر",
        name_en="Free-Verse Kamel",
        foot="متفاعلن",
        min_feet=1,
        max_feet=6,
    )

    processor = ArudProcessor(extra_meters=[kamel_free], prefer_custom=True)
    result = processor.analyze_verse("مُتَفَاعِلُنْ مُتَفَاعِلُنْ")
    print(result.meter_key, result.bahr_type, result.is_valid)
    ```

=== "Agent Skill"

    PyArud ships a ready-to-use Open Agent Skill at `skills/arud/SKILL.md` so AI coding and writing agents compose, vocalize, verify, and repair Arabic poetry deterministically instead of guessing syllable weights:

    ```bash
    # Step-by-step pedagogical explanation in JSON or Markdown
    pyarud explain "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى ... فَحَقَّ الْجِهَادُ وَحَقَّ الْفِدَا" --lang en --format markdown

    # Inspect phoneme-level Kitabah 'Arudiyyah & tashkeel coverage
    pyarud arudi --format json "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"
    ```

## Al-Khalil's Five Prosodic Circles

<figure class="circles-figure">
  <img src="assets/al_khalil_circles.svg" alt="Al-Khalil's Five Prosodic Circles — الدوائر العروضية الخمس">
  <figcaption>
    <strong>Al-Khalil ibn Ahmad al-Farahidi's Five Prosodic Circles (الدوائر العروضية الخمس):</strong>
    all 16 classical Arabic meters are active by default in <code>MeterRegistry.classical()</code>, and all 6 neglected
    <em>Muhmal</em> circle meters can be enabled via <code>include_muhmal=True</code> or <code>--include-muhmal</code>.
  </figcaption>
</figure>

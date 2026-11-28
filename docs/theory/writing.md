# Arudi Writing (الكتابة العروضية)

Before a poem can be scanned metrically, standard orthographic Arabic (*الكتابة الإملائية*) must be compiled into pure phonetic prosodic script (*الكتابة العروضية*), where every written character maps **1:1** to a spoken *Haraka* (<span class="bits-mono"><span class="bit-1">1</span></span>) or *Sukun* (<span class="bits-mono"><span class="bit-0">0</span></span>).

<div class="verse-couplet">
  <div class="verse-header">
    <span class="verse-meter-badge">القاعدة الذهبية · The Golden Rule of Arudi Phonetics</span>
    <span class="verse-poet">علم العروض</span>
  </div>
  <div class="verse-body" dir="rtl">
    <div class="verse-sadr">مَا يُنْطَقُ يُكْتَبُ، وَمَا لَا يُنْطَقُ لَا يُكْتَبُ</div>
  </div>
  <div class="verse-footer"><em>"What is pronounced is written; what is not pronounced is omitted."</em></div>
</div>

---

## Phonetic Transformation Rules

=== "Rules of Addition (ما يُزاد)"

    Letters pronounced in speech that do not appear explicitly in standard Arabic spelling are materialized into `arudi_text`:

    | Phenomenon | Standard Spelling | Arudi Script | Binary Pattern | Prosodic Note |
    | :--- | :--- | :--- | :--- | :--- |
    | **Tanween** (mid-line) | <span class="arabic-inline" dir="rtl">كِتَابٌ</span> / <span class="arabic-inline" dir="rtl">مَدْرَسَةٍ</span> | <span class="arabic-inline" dir="rtl">كتابن</span> / <span class="arabic-inline" dir="rtl">مدرستن</span> | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> / <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Nunation expands to quiescent `نْ`. |
    | **Tanween Fath** (pause) | <span class="arabic-inline" dir="rtl">كِتَابًا</span> | <span class="arabic-inline" dir="rtl">كتابا</span> | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | At hemistich pause (`saturate=True`), `ـاً` saturates to `ا`. |
    | **Shadda** (فك الإدغام) | <span class="arabic-inline" dir="rtl">مَدَّ</span> | <span class="arabic-inline" dir="rtl">مدد</span> | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span></span> | Geminated letter splits into Sakin (`0`) + Mutaharrik (`1`). |
    | **Madda (`آ`)** | <span class="arabic-inline" dir="rtl">آمَنَ</span> | <span class="arabic-inline" dir="rtl">أامن</span> | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span></span> | Expands into vocalized Hamza + long Alif (`10`). |
    | **Unwritten Alif / Waw** | <span class="arabic-inline" dir="rtl">هَذَا</span> · <span class="arabic-inline" dir="rtl">اللَّهُ</span> · <span class="arabic-inline" dir="rtl">لَكِنْ</span> · <span class="arabic-inline" dir="rtl">دَاوُدُ</span> | <span class="arabic-inline" dir="rtl">هاذا</span> · <span class="arabic-inline" dir="rtl">أللاه</span> · <span class="arabic-inline" dir="rtl">لاكن</span> · <span class="arabic-inline" dir="rtl">داوود</span> | `1010` · `10101` · `1010` · `10101` | Inflection-preserving lexical expansion (`DEFAULT_ARUDI_REPLACEMENTS`). |
    | **Rhyme Ishba' (الإشباع)** | <span class="arabic-inline" dir="rtl">القَلَمُ</span> *(Mutlaq)* | <span class="arabic-inline" dir="rtl">ألقلمو</span> | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Final short vowel elongates (`َ→ا`, `ُ→و`, `ِ→ي`) unless `muqayyad=True`. |
    | **Pronominal `هاء الضمير`** | <span class="arabic-inline" dir="rtl">لَهُ دَارٌ</span> vs. <span class="arabic-inline" dir="rtl">فِيهِ نُورٌ</span> | <span class="arabic-inline" dir="rtl">لهو دارن</span> vs. <span class="arabic-inline" dir="rtl">فيه نورن</span> | `1101010` vs. `1011010` | Saturates mid-line **only** between two vowels (never after Sakin or on root `ه`). |

=== "Rules of Omission (ما يُحْذَف)"

    Orthographic letters that are silent in connected classical recitation are dropped:

    | Phenomenon | Standard Spelling | Arudi Script | Binary Pattern | Prosodic Note |
    | :--- | :--- | :--- | :--- | :--- |
    | **Connected Hamzat al-Wasl** | <span class="arabic-inline" dir="rtl">وَاسْتَمَعَ</span> · <span class="arabic-inline" dir="rtl">قَالَ ابْنُ</span> | <span class="arabic-inline" dir="rtl">وستمع</span> · <span class="arabic-inline" dir="rtl">قال بن</span> | `10111` · `10101` | Pronounced at hemistich start, elided mid-line. |
    | **Solar Lam (`اللام الشمسية`)** | <span class="arabic-inline" dir="rtl">الشَّمْسُ</span> · <span class="arabic-inline" dir="rtl">وَالشَّمْسِ</span> · <span class="arabic-inline" dir="rtl">لِلشَّمْسِ</span> | <span class="arabic-inline" dir="rtl">أششمس</span> · <span class="arabic-inline" dir="rtl">وششمس</span> · <span class="arabic-inline" dir="rtl">لششمس</span> | `10101` | `ل` assimilates completely into any of the 14 solar letters. |
    | **Iltiqa' al-Sakinayn (Madd)** | <span class="arabic-inline" dir="rtl">فِي الْبَيْتِ</span> · <span class="arabic-inline" dir="rtl">عَلَى الْأَرْضِ</span> | <span class="arabic-inline" dir="rtl">فلبيت</span> · <span class="arabic-inline" dir="rtl">عللأرض</span> | `10101` · `110101` | Final long vowel (`ي`/`ى`/`ا`/`و`) drops before Hamzat Wasl. |
    | **Iltiqa' al-Sakinayn (Sukun)** | <span class="arabic-inline" dir="rtl">مِنْ الشَّمْسِ</span> · <span class="arabic-inline" dir="rtl">قُمْ الَّيْلَ</span> | <span class="arabic-inline" dir="rtl">منششمس</span> · <span class="arabic-inline" dir="rtl">قملليل</span> | `110101` · `110101` | Quiescent consonant takes epenthetic vowel before Wasl. |
    | **Alif al-Tafriq (`ألف التفريق`)** | <span class="arabic-inline" dir="rtl">قَالُوا نَعَمْ</span> | <span class="arabic-inline" dir="rtl">قالو نعم</span> | `1010110` | Silent `ا` after plural `وا` is dropped. |
    | **Silent Waw & Alif** | <span class="arabic-inline" dir="rtl">أُولَٰئِكَ</span> · <span class="arabic-inline" dir="rtl">عَمْرُو</span> · <span class="arabic-inline" dir="rtl">مِائَة</span> | <span class="arabic-inline" dir="rtl">ألائك</span> · <span class="arabic-inline" dir="rtl">عمر</span> · <span class="arabic-inline" dir="rtl">مئة</span> | `11011` · `101` · `111` | Silent `و` in `أولئك`/`عمرو` and silent `ا` in `مائة` drop cleanly. |

---

## How PyArud Compiles Arudi Text

`ArudiConverter` (`pyarud.core.phonetics`) runs a deterministic 5-stage pipeline guaranteeing a strict **1:1 bijection** (`len(arudi_text.replace(" ", "")) == len(pattern)`):

1. **Normalization (`pyarud.core.arabic`)**: Strips tatweel (`ـ`), punctuation, invisible/waqf marks; normalizes Unicode ligatures (`لا`, `ﷲ`), Persian/Urdu variants (`ی`/`ک`/`ہ`), Uthmani marks (`\u06e1`, `ىٰ`); canonicalizes Shadda + Haraka ordering.
2. **Lexical & Morphological Expansion**: Applies `DEFAULT_ARUDI_REPLACEMENTS` (plus user entries via `register_custom_spelling()`) while preserving inflectional vowels and guarding whole-word boundaries so unrelated words (`لَيْسَ`, `بَالِي`, `وَالِدِي`) are never corrupted.
3. **Connected-Speech Phonology**: Resolves Solar/Lunar `الـ`, `لِلـ`, Hamzat al-Wasl, Alif al-Tafriq, and Iltiqa' al-Sakinayn.
4. **Phonemic Tokenization & Alignment**: Emits synchronized `(arudi_text, pattern)` and per-token spans (`ArudiAlignment`), enabling every `FootAnalysis` to slice its exact Arabic Arudi text.
5. **End-of-Shatr Saturation & Licenses**: Generates primary Mutlaq (`saturate=True`) and fallback Muqayyad (`muqayyad=True`) readings plus optional classical poetic licenses (*ikhtilas*, *ishba'* after sakin, lengthened `أَنَا`), always preferring the faithful primary reading whenever it matches a valid meter.

!!! tip "Inspect Phonetic Output Directly"
    Test any phrase from the terminal with `pyarud arudi "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ" --notation classical` or in Python with `ArudiConverter().align_pattern(...)`.

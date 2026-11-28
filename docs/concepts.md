# Core Concepts

Understanding how **PyArud** (<span class="arabic-inline" dir="rtl">پَايْعَرُوضْ</span>) analyzes Arabic poetry builds on four foundational concepts from classical Farahidian prosody (*علم العروض*).

---

## 1. The Arudi Binary Pattern

Arabic prosody reduces spoken verse to a pure binary cadence:

- **Mutaharrik (<span class="arabic-inline" dir="rtl">متحرك</span> — <span class="bits-mono"><span class="bit-1">1</span></span> / `/`)**: A consonant carrying a short vowel (*Fatha*, *Damma*, or *Kasra*).
- **Sakin (<span class="arabic-inline" dir="rtl">ساكن</span> — <span class="bits-mono"><span class="bit-0">0</span></span> / `0`)**: A quiescent consonant (`ْ`) or a long vowel letter (`ا`, `و`, `ي`).

PyArud compiles Arabic text into a `1:1` synchronized Arudi phonetic string and binary sequence:

<div class="foot-strip" dir="rtl">
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">فَعُولُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">Fa'ulun · وتد مجموع + سبب خفيف</span>
  </div>
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">مَفَاعِيلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">Mafa'ilun · وتد مجموع + سببان</span>
  </div>
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">مُسْتَفْعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">Mustaf'ilun · سببان + وتد مجموع</span>
  </div>
</div>

---

## 2. The 16 Classical Meters (البحور الستة عشر)

| Meter (Bahr) | Key (`MeterKey`) | Mnemonic (المفتاح) | Standard Feet (per Shatr) |
| :--- | :--- | :--- | :--- |
| **Al-Taweel** | `taweel` | <span class="arabic-inline" dir="rtl">طَوِيلٌ لَهُ دُونَ الْبُحُورِ فَضَائِلُ</span> | <span class="arabic-inline" dir="rtl">فعولن مفاعيلن فعولن مفاعيلن</span> |
| **Al-Madeed** | `madeed` | <span class="arabic-inline" dir="rtl">لِمَدِيدِ الشِّعْرِ عِنْدِي صِفَاتُ</span> | <span class="arabic-inline" dir="rtl">فاعلاتن فاعلن فاعلاتن</span> |
| **Al-Baseet** | `baseet` | <span class="arabic-inline" dir="rtl">إِنَّ الْبَسِيطَ لَدَيْهِ يُبْسَطُ الْأَمَلُ</span> | <span class="arabic-inline" dir="rtl">مستفعلن فاعلن مستفعلن فاعلن</span> |
| **Al-Wafer** | `wafer` | <span class="arabic-inline" dir="rtl">بُحُورُ الشِّعْرِ وَافِرُهَا جَمِيلُ</span> | <span class="arabic-inline" dir="rtl">مفاعلتن مفاعلتن فعولن</span> |
| **Al-Kamel** | `kamel` | <span class="arabic-inline" dir="rtl">كَمُلَ الْجَمَالُ مِنَ الْبُحُورِ الْكَامِلُ</span> | <span class="arabic-inline" dir="rtl">متفاعلن متفاعلن متفاعلن</span> |
| **Al-Hazaj** | `hazaj` | <span class="arabic-inline" dir="rtl">عَلَى الْأَهْزَاجِ تَسْهِيلُ</span> | <span class="arabic-inline" dir="rtl">مفاعيلن مفاعيلن</span> |
| **Al-Rajaz** | `rajaz` | <span class="arabic-inline" dir="rtl">فِي أَبْحُرِ الْأَرْجَازِ بَحْرٌ يَسْهُلُ</span> | <span class="arabic-inline" dir="rtl">مستفعلن مستفعلن مستفعلن</span> |
| **Al-Ramal** | `ramal` | <span class="arabic-inline" dir="rtl">رَمَلُ الْأَبْحُرِ يَرْوِيهِ الثِّقَاتُ</span> | <span class="arabic-inline" dir="rtl">فاعلاتن فاعلاتن فاعلاتن</span> |
| **Al-Saree** | `saree` | <span class="arabic-inline" dir="rtl">بَحْرٌ سَرِيعٌ مَا لَهُ سَاحِلُ</span> | <span class="arabic-inline" dir="rtl">مستفعلن مستفعلن فاعلن</span> |
| **Al-Munsareh** | `munsareh` | <span class="arabic-inline" dir="rtl">مُنْسَرِحٌ فِيهِ يُضْرَبُ الْمَثَلُ</span> | <span class="arabic-inline" dir="rtl">مستفعلن مفعولاتُ مفتعلن</span> |
| **Al-Khafeef** | `khafeef` | <span class="arabic-inline" dir="rtl">يَا خَفِيفاً خَفَّتْ بِهِ الْحَرَكَاتُ</span> | <span class="arabic-inline" dir="rtl">فاعلاتن مستفعِ لن فاعلاتن</span> |
| **Al-Mudhare** | `mudhare` | <span class="arabic-inline" dir="rtl">تُعَدُّ الْمُضَارِعَاتُ</span> | <span class="arabic-inline" dir="rtl">مفاعيلُ فاعِ لاتن</span> |
| **Al-Muqtadheb** | `muqtadheb` | <span class="arabic-inline" dir="rtl">اِقْتَضِبْ كَمَا سَأَلُوا</span> | <span class="arabic-inline" dir="rtl">مفعولاتُ مفتعلن</span> |
| **Al-Mujtath** | `mujtath` | <span class="arabic-inline" dir="rtl">إِنْ جُثَّتِ الْحَرَكَاتُ</span> | <span class="arabic-inline" dir="rtl">مستفعِ لن فاعلاتن</span> |
| **Al-Mutakareb** | `mutakareb` | <span class="arabic-inline" dir="rtl">عَنِ الْمُتَقَارِبِ قَالَ الْخَلِيلُ</span> | <span class="arabic-inline" dir="rtl">فعولن فعولن فعولن فعولن</span> |
| **Al-Mutadarak** | `mutadarak` | <span class="arabic-inline" dir="rtl">حَرَكَاتُ الْمُحْدَثِ تَنْتَقِلُ</span> | <span class="arabic-inline" dir="rtl">فاعلن فاعلن فاعلن فاعلن</span> |

PyArud also ships an opt-in pack (`include_muhmal=True`) for the **6 neglected Farahidian circle meters** (*البحور المهملة*) and supports custom user-defined & free-verse meters — see [Custom Meters](custom_meters.md).

---

## 3. Variations: Zihaf & 'Ilah (الزحاف والعلة)

!!! info "Interior Freedom vs. Cadence Binding"
    - **Zihaf (<span class="arabic-inline" dir="rtl">الزحاف</span>)**: Non-binding modification of a *Sabab* letter in interior (*Hashw*) feet (e.g., *Khaban*, *Tay*, *Qabadh*, *Kaff*, *Idmar*, *Asab*).
    - **'Ilah (<span class="arabic-inline" dir="rtl">العلة</span>)**: Binding structural addition or deletion occurring strictly in the *Arudh* (end of Sadr) and *Dharb* (end of Ajuz) (e.g., *Hadhf*, *Qataf*, *Qataa*, *Qasar*, *Batr*, *Hathath*, *Salam*, *Kasf*, *Waqf*, *Tarfeel*, *Tatheel*, *Tasbeegh*).

See [Zihafs & 'Ilal](zihafs.md) for visual bit-level transformation tables.

---

## 4. Two-Stage Deterministic Scansion & Diagnostics

PyArud runs a unified formal grammar engine with zero probabilistic guesswork:

1. **Exact Formal Grammar Parsing**: Every hemistich candidate is parsed against all registered meter grammars via suffix-pruned exact DFS (or bounded NFA/DP for free-verse meters), checking exact Arudh–Dharb pairings, *التصريع* (Tasri'), *المراقبة*, and *المعاقبة*. Competing classical exact matches are disambiguated by Farahidian foot-level rules, primary reading priority, and Zihaf cost.
2. **Slot-Level Viterbi DP Diagnosis**: When a verse is broken or irregular, PyArud runs slot-level Levenshtein Viterbi dynamic programming directly over each meter's foot slots to pinpoint every defective foot:

| `FootStatus` | Meaning |
| :--- | :--- |
| `ok` | Matches a permitted foot or Zihaf/'Ilah variation cleanly. |
| `broken` | Segment deviates from every allowed variation at that slot. |
| `missing` | Hemistich ended before this foot could be formed. |
| `extra_bits` | Unmatched leftover syllables remain after the final foot. |

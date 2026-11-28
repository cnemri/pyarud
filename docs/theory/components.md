# The Foundation: Components & Feet (الأركان والتفاعيل)

Arabic prosody is built on a pure **binary phonology**. Every pronounced unit is either moving (*Mutaharrik*) or still (*Sakin*). These two atoms assemble into six rhythmic molecules (*Asbab*, *Awtad*, *Fawasil*), which in turn compose the **10 classical feet (*Taf'ilat*)** of every Arabic meter.

---

## 1. The Binary Atoms (الحركة والسكون)

- **Haraka — Movement (<span class="bits-mono"><span class="bit-1">1</span></span> or `/`)**: A consonant carrying a short vowel (*Fatha* `َ`, *Damma* `ُ`, or *Kasra* `ِ`), such as <span class="arabic-inline" dir="rtl">كَ</span> in <span class="arabic-inline" dir="rtl">كَتَبَ</span>.
- **Sukun — Stillness (<span class="bits-mono"><span class="bit-0">0</span></span> or `0`)**: A quiescent consonant (`ْ`) or a long vowel letter (`ا`, `و`, `ي`), such as <span class="arabic-inline" dir="rtl">لْ</span> in <span class="arabic-inline" dir="rtl">قُلْ</span> or <span class="arabic-inline" dir="rtl">ا</span> in <span class="arabic-inline" dir="rtl">قَالَ</span>.

---

## 2. The Six Syllabic Molecules (المقاطع العروضية)

Classical prosodists preserved all six fundamental units inside a single famous six-word mnemonic sentence:

<div class="verse-couplet">
  <div class="verse-header">
    <span class="verse-meter-badge">المقاطع العروضية الستة · The Six Prosodic Units</span>
    <span class="verse-poet">Classical Mnemonic</span>
  </div>
  <div class="verse-body" dir="rtl">
    <div class="verse-sadr">لَمْ أَرَ عَلَى ظَهْرِ جَبَلٍ سَمَكَةً</div>
  </div>
  <div class="verse-footer"><em>Lam ara 'ala zahri jabalin samakatan</em> — "I did not see a fish on the back of a mountain."</div>
</div>

<div class="foot-strip" dir="rtl">
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">لَمْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">سبب خفيف · Sabab Khafif</span>
  </div>
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">أَرَ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span></span>
    <span class="foot-meta">سبب ثقيل · Sabab Thaqil</span>
  </div>
  <div class="foot-chip foot-chip--illah">
    <span class="foot-ar">عَلَى</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">وتد مجموع · Watad Majmu'</span>
  </div>
  <div class="foot-chip foot-chip--illah">
    <span class="foot-ar">ظَهْرِ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span></span>
    <span class="foot-meta">وتد مفروق · Watad Mafruq</span>
  </div>
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">جَبَلٍ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">فاصلة صغرى · Fasila Sughra</span>
  </div>
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">سَمَكَةً</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">فاصلة كبرى · Fasila Kubra</span>
  </div>
</div>

- **Asbab (الأسباب — Cords)**: Light Cord (`10`, *Sabab Khafif*) and Heavy Cord (`11`, *Sabab Thaqil*). Zihafs act **exclusively** on the second letter of a *Sabab*.
- **Awtad (الأوتاد — Pegs)**: Joined Peg (`110`, *Watad Majmu'*) and Separated Peg (`101`, *Watad Mafruq*). Pegs are the immutable structural backbone of every foot.
- **Fawasil (الفواصل — Separators)**: Small Separator (`1110` = `11` + `10`, *Fasila Sughra*) and Large Separator (`11110` = `11` + `110`, *Fasila Kubra*).

---

## 3. The 10 Classical Feet (التفاعيل العشر)

Al-Khalil combined these molecules into **10 standard feet** (two 5-letter feet and eight 7-letter feet, explicitly distinguishing the two split-peg feet <span class="arabic-inline" dir="rtl">فَاعِ لَاتُنْ</span> and <span class="arabic-inline" dir="rtl">مُسْتَفْعِ لُنْ</span>):

| Taf'ila (Arabic) | Key / Transliteration | Binary Pattern | Internal Structure | Used in Classical Meters |
| :--- | :--- | :--- | :--- | :--- |
| <span class="arabic-inline" dir="rtl">**فَعُولُنْ**</span> | `fawlon` · Fa'ulun | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Watad Majmu' (`110`) + Sabab Khafif (`10`) | Taweel, Mutakareb *(Wafer cadence via Qataf)* |
| <span class="arabic-inline" dir="rtl">**فَاعِلُنْ**</span> | `faelon` · Fa'ilun | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Sabab Khafif (`10`) + Watad Majmu' (`110`) | Madeed, Baseet, Mutadarak |
| <span class="arabic-inline" dir="rtl">**مَفَاعِيلُنْ**</span> | `mafaeelon` · Mafa'ilun | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Watad Majmu' (`110`) + 2 Sabab Khafif (`10 10`) | Taweel, Hazaj, Mudhare |
| <span class="arabic-inline" dir="rtl">**مُفَاعَلَتُنْ**</span> | `mafaelaton` · Mufa'alatun | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Watad Majmu' (`110`) + Fasila Sughra (`1110`) | Wafer |
| <span class="arabic-inline" dir="rtl">**مُتَفَاعِلُنْ**</span> | `mutafaelon` · Mutafa'ilun | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Fasila Sughra (`1110`) + Watad Majmu' (`110`) | Kamel |
| <span class="arabic-inline" dir="rtl">**فَاعِلَاتُنْ**</span> | `faelaton` · Fa'ilatun | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Sabab (`10`) + Watad Majmu' (`110`) + Sabab (`10`) | Madeed, Ramal, Khafeef, Mujtath |
| <span class="arabic-inline" dir="rtl">**مُسْتَفْعِلُنْ**</span> | `mustafelon` · Mustaf'ilun | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | 2 Sabab Khafif (`10 10`) + Watad Majmu' (`110`) | Baseet, Rajaz, Saree, Munsareh, Muqtadheb |
| <span class="arabic-inline" dir="rtl">**مَفْعُولَاتُ**</span> | `mafoolato` · Maf'ulatu | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span></span> | 2 Sabab Khafif (`10 10`) + Watad Mafruq (`101`) | Saree, Munsareh, Muqtadheb |
| <span class="arabic-inline" dir="rtl">**فَاعِ لَاتُنْ**</span> | `fae_laton` · Fa'i Latun | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Watad Mafruq (`101`) + 2 Sabab Khafif (`10 10`) | Mudhare |
| <span class="arabic-inline" dir="rtl">**مُسْتَفْعِ لُنْ**</span> | `mustafe_lon` · Mustaf'i Lun | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | Sabab (`10`) + Watad Mafruq (`101`) + Sabab (`10`) | Khafeef, Mujtath |

---

## 4. Why Split-Peg Feet (*ذات الوتد المفروق*) Matter

!!! warning "Identical Bitstring, Different Prosodic Law"
    Two pairs of feet share identical raw bitstrings yet obey **strictly different** Zihaf rules because Zihaf may alter only *Asbab* and never deletes a letter inside an *Awtad* peg:

    1. **`مُسْتَفْعِلُنْ` (`10 | 10 | 110`) vs. `مُسْتَفْعِ لُنْ` (`10 | 101 | 10`)**:
       - In `مُسْتَفْعِلُنْ` (Rajaz, Baseet, Saree), the 4th letter (`فْ`) belongs to a *Sabab* → **`Tay` (`101110`) is allowed**, while **`Kaff` is forbidden** (7th letter ends a *Watad Majmu'*).
       - In `مُسْتَفْعِ لُنْ` (Khafeef, Mujtath), the 4th letter (`فْ`) is the middle sakin of the **Watad Mafruq (`تَفْعِ`)** → **`Tay` is strictly forbidden**, while **`Kaff` (`101011`) is allowed**.
    2. **`فَاعِلَاتُنْ` (`10 | 110 | 10`) vs. `فَاعِ لَاتُنْ` (`101 | 10 | 10`)**:
       - In `فَاعِلَاتُنْ` (Ramal, Madeed, Khafeef, Mujtath), the 2nd letter (`ا`) belongs to a *Sabab* → **`Khaban` (`111010`) is allowed**.
       - In `فَاعِ لَاتُنْ` (Mudhare), the 2nd letter (`ا`) lies inside the **Watad Mafruq (`فَاعِ`)** → **`Khaban` is strictly forbidden**; only **`Kaff` (`101101`)** is permitted.

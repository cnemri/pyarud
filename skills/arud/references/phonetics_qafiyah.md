# Arabic Phonetics (الكتابة العروضية) & Rhyme (علم القافية) Reference

Use this reference when vocalizing (*تشكيل*), scanning, or repairing meter and rhyme with `pyarud`. Every example below matches `pyarud`'s deterministic `ArudiConverter` and `QafiyahAnalyzer` outputs.

---

## 1. Mandatory Tashkeel Checklist (Before Running `pyarud`)

Undiacritized Arabic text cannot be scanned reliably because meter depends on exact *harakah* (`1` / `/`) vs *sukun* (`0`). Before calling `pyarud scan`, verify all 5 items:

1. **Full internal harakat (`َ ُ ِ`)**: Mark every short vowel on every consonant (not just word endings).
2. **Explicit *shaddah* (`ّ`)**: Always mark geminated roots (`شَدَّ`, `مُتَلَوِّمِ`) and **solar letters after `ال`** (`الشَّمْسُ`, `الدَّخُولِ`). Missing `ّ` drops an entire `0` beat (`01` → `1`).
3. **Explicit *sukun* (`ْ`)**: Mark quiescent consonants (`مِنْ`, `يَبْسُطُ`, `بَيْتٍ`, `هَمَلْ`) so internal CVC syllables aren't misread.
4. **Explicit word-final *i'rab* & *harakat al-rawi***: Always vocalize the final letter of each hemistich (`وَالقَلَمُ`, `فَحَوْمَلِ`). Omitting the final vowel makes a *mutlaqah* (مطلقة) rhyme look *muqayyadah* (مقيدة / quiescent).
5. **Verify coverage**: Check `tashkeel_ratio` via `pyarud arudi --format json "<hemistich>"` (target **`>= 0.85`**; `--validate-tashkeel` fails below `0.40`).

---

## 2. Top LLM Vocalization & *Kitabah 'Arudiyyah* Traps

Golden rule: **ما يُنْطَقُ يُكْتَبُ، وما لا يُنْطَقُ لا يُكْتَبُ** (*what is pronounced is written; what is silent is dropped*). Every non-space character in `arudi_text` maps **1:1** to a bit in `pattern` (`1` = mutaharrik `/`, `0` = sakin `0`).

| Rule / Trap | Input | `arudi_text` | Binary (`1/0`) | Classical (`/0`) | Agent Watch-out |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Shaddah unpacking** (فك الإدغام) | `شَدَّ` | `شدد` | `101` | `/0/` | `Cّ` = sakin `0` + vocalized `1` (adds 1 beat). |
| **Madda** (`آ` → `أَا`) | `آمَنَ` | `أامن` | `1011` | `/0//` | Always `10` (hamza + long alif), never `1`. |
| **Tanween mid-line** | `كِتَابٌ` *(no sat)* | `كتابن` | `11010` | `//0/0` | Pronounced as sakin `نْ` (`10`). |
| **Tanween at pause** | `كِتَابٌ` / `ضَاحِكاً` *(sat)* | `كتابو` / `ضاحكا` | `11010` / `10110` | `//0/0` / `/0//0` | At hemistich end: `ٌ→و`, `ٍ→ي`, `ً→ا` (silent `ا` carrier dropped). |
| **Al-Shamsiyyah** (start / `لِلـ`) | `الشَّمْسُ` / `لِلشَّمْسِ` | `أششمس` / `لششمس` | `10101` | `/0/0/` | Solar `ل` drops; solar letter doubles (`01`). |
| **Al-Qamariyyah** (connected) | `وَالْقَمَرِ` | `ولقمر` | `10111` | `/0///` | Hamzat Wasl `ا` drops; lunar `لْ` stays `0`. |
| **Connected Hamzat Wasl** | `وَاسْتَمَعَ` | `وستمع` | `10111` | `/0///` | `ا` in `وَاسْتَمَعَ` / `فَاصْبَحِينَا` / `بِاسْمِ` drops. |
| **Iltiqa' al-Sakinayn (sukun)** | `مِنْ الشَّمْسِ` | `منششمس` | `110101` | `//0/0/` | Sakin before Wasl becomes vocalized (`مِنَ`, `هُمُ`, others `ِ`). |
| **Iltiqa' al-Sakinayn (madd)** | `فِي البَيْتِ` / `عَلَى الأَرْضِ` | `فلبيت` / `عللأرض` | `10101` / `110101` | `/0/0/` / `//0/0/` | Final long vowel (`ي`/`ى`/`ا`/`و`) drops before Wasl (`في` → `فِ`). |
| **Unwritten pronounced alifs** | `هَذَا` / `لَكِنْ` / `اللهُ` | `هاذا` / `لاكن` / `أللاه` | `1010` / `1010` / `10101` | `/0/0` / `/0/0` / `/0/0/` | `بِسْمِ اللهِ الرَّحْمَنِ` → `بسمللاهررحمان` (`1010101010101`). |
| **Silent written letters** | `قَالُوا نَعَمْ` / `أُولَٰئِكَ` / `عَمْرُو بْنُ العَاصِ` | `قالو نعم` / `ألائك` / `عمر بنلعاص` | `1010110` / `11011` / `101010101` | `/0/0//0` / `//0//` / `/0/0/0/0/` | Drops *alif al-tafriq* (`قالوا`), silent `و` (`أولئك`, `عمرو`), silent `ا` (`مائة`). |
| **Pronominal `هاء الضمير`** | `لَهُ دَارٌ` vs `فِيهِ نُورٌ` | `لهو دارن` vs `فيه نورن` | `1101010` vs `1011010` | `//0/0/0` vs `/0//0/0` | Saturates (`هُ→هُو`, `هِ→هِي`) **only** between two vowels; NOT after sakin (`فِيهِ`, `عَلَيْهِ`, `مِنْهُ`) and NOT on root `ه` (`يَكْرَهُ`, `يَنْتَبِهُ`). |
| **Pronoun `أَنَا`** | `أَنَا شَاعِرٌ` | `أن شاعرن` | `1110110` | `///0//0` | Connected `أَنَا` defaults to short `أَنَ` (`11`); `pyarud` falls back to license `110` if needed. |
| **End-of-hemistich *ishba'*** | `قَلَمُ` *(sat)* | `قلمو` | `1110` | `///0` | Final short vowel lengthens (`َ→ا`, `ُ→و`, `ِ→ي`) unless rhyme is `muqayyad` (`--muqayyad`). |

> **Poetic licenses automatically tried on fallback**: `pyarud scan` first checks the faithful primary reading; only if no exact meter matches does it test classical licenses (*ikhtilas* of mid-line `هاء الضمير`, *ishba'* after sakin like `فِيهِي`, and lengthened `أَنَا` `110`).

---

## 3. Qafiyah Quick Reference & Rhyme-Fault Repair Guide

### 3.1 Qafiyah Boundary & 5 Rhythmic Types
Al-Khalil's boundary: **from the last sakin (`0`) back to the preceding sakin (`0`), plus the single mutaharrik (`1`) immediately before it**. Count the mutaharriks (`1`) between the last two sakins:

| Count | Arabic | English | Pattern | Example (`qafiyah_arudi`) |
| :---: | :--- | :--- | :--- | :--- |
| **0** | المترادف | Al-Mutaradif | `100` | `بِالْمَوْتِ يَمُوتْ` (`موت`) |
| **1** | المتواتر | Al-Mutawatir | `1010` | `وَأَيُّ بَنِي آدَمٍ سَعِيدُ` (`عيدو`) |
| **2** | المتدارك | Al-Mutadarak | `10110` | `...الدَّخُولِ فَحَوْمَلِ` (`حوملي`) |
| **3** | المتراكب | Al-Mutarakib | `101110` | `...وَالقِرْطَاسُ وَالقَلَمُ` (`ولقلمو`) |
| **4** | المتكاوس | Al-Mutakawis | `1011110` | `فَعِلَتُنْ` endings (rare, e.g. *Khabal* Rajaz) |

### 3.2 The 6 Letters & 6 Movements of Qafiyah
- **الروي (`rawi`)**: The binding rhyme consonant (e.g. `م` in `وَالقَلَمُ`, `ل` in `فَحَوْمَلِ`).
  - **Rawi eligibility traps**:
    - `ه` is **Wasl** when it is pronominal *ha'* preceded by a **mutaharrik** (`رَسْمُهَا` → `rawi=م, wasl=ه, khuruj=ا`; `فُلْفُلِهِ` → `rawi=ل, wasl=ه, khuruj=ي`).
    - `ه` **IS Rawi** when preceded by a **sakin** (`لَدَيْهِ` → `rawi=ه`; `عُلَاهُ` → `rawi=ه, ridf=ا`) or when it is a **root radical** (`الوَجْهُ` → `rawi=ه`).
    - `و` / `ي` are **Wasl** only as sakin madd letters (`سَأَلُوا` → `rawi=ل, wasl=و`; `تَكَلَّمِي` → `rawi=م, wasl=ي`). Vocalized or geminated `و` / `ي` **IS Rawi** (`العَفْوُ` → `rawi=و`; `العَلِيُّ` → `rawi=ي`).
    - `ة` vocalized (`صَلَاةُ`, `حَيَاةُ`) **IS Rawi** (phonetically equivalent to `ت`); paused `ةْ` after mutaharrik (`مَدْرَسَةْ`) is **Wasl** (`rawi=س, wasl=ه`).
- **الوصل (`wasl`)**: Sakin madd vowel generated by saturating the Rawi (`و`/`ي`/`ا`), OR pronominal/paused `ه`. (`None` when `is_muqayyad=True`).
- **الخروج (`khuruj`)**: Madd vowel following a vocalized `ه` Wasl (`ا` in `رَسْمُهَا`, `و` in `تُقَسِّمُهُ`, `ي` in `فُلْفُلِهِ`).
- **الردف (`ridf`)**: True madd vowel (`ا`, `و` after damma, `ي` after kasra) directly before Rawi in the same word (`سَعِيدُ` → `ي`). Consonantal/geminated `و`/`ي` (`المُتَلَوِّمِ`, `نُوَّمَا`) and diphthongs (`كُلَيْبًا`) are **not** Ridf.
- **التأسيس (`tasees`)** & **الدخيل (`dakhil`)**: Madd `ا` (including inside `آ` like `آمِلِ`) separated from Rawi by **exactly one vocalized letter** (`dakhil`) in the same word (`فَضَائِلُ` → `tasees=ا, dakhil=ئ`).
- **The 6 Movements**:
  - `majra` (**المجرى**): vowel on *mutlaq* Rawi (`damma` in `وَالقَلَمُ`).
  - `nafadh` (**النفاذ**): vowel on vocalized `ه` Wasl (`fatha` in `رَسْمُهَا`).
  - `hadhw` (**الحذو**): vowel before Ridf (`kasra` in `سَعِيدُ`).
  - `ishba` (**الإشباع**): vowel on Dakhil (`kasra` in `فَضَائِلُ`).
  - `rass` (**الرس**): vowel before Ta'sees (always `fatha`).
  - `tawjih` (**التوجيه**): vowel before *muqayyad* Rawi (`fatha` in `هَمَلْ`).
- **Tasri' (`is_tasri` / `has_tasri`)**: Opening verse (المطلع) where Sadr and Ajuz share the same Rawi, Majra, and Wasl (`قِفَا نَبْكِ... وَمَنْزِلِ` / `...فَحَوْمَلِ`).
- **Structural Types (`structural_type_ar` / `structural_type_en`)**: Combine `مطلقة` (*Mutlaqah*, vocalized Rawi) or `مقيدة` (*Muqayyadah*, quiescent Rawi) × modifier (`مجردة` *Mujarradah* / `مردوفة` *Mardufah* / `مؤسسة` *Mu'assasah*) × Wasl (`موصولة بلين` *Madd Wasl* / `موصولة بهاء` *Ha' Wasl* when *Mutlaqah*).

### 3.3 Quick Phonetic & Rhyme CLI Checks

```bash
# Inspect exact Kitabah 'Arudiyyah, binary/classical pattern, and tashkeel_ratio
pyarud arudi --format json "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"

# Inspect verse rhyme (rawi, wasl, khuruj, ridf, tasees, 6 movements, is_tasri)
pyarud qafiyah --format json "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ * بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"

# Check poem-level rhyme faults (الإقواء، الإصراف، الإكفاء، الإجازة، السناد، الإيطاء)
pyarud qafiyah -f poem.txt --format json
```

### 3.4 `pyarud` Rhyme-Fault Repair Guide (`rhyme_faults`)

Run `pyarud qafiyah -f poem.txt --format json` (or `pyarud scan -f poem.txt --strict --format json`) to inspect `rhyme_faults`:

| `fault_type` | Arabic / English | Severity | Cause | Concrete Repair |
| :--- | :--- | :--- | :--- | :--- |
| `iqwa` | الإقواء (Al-Iqwa') | `error` | `majra` alternates between `damma` and `kasra`. | Adjust the offending verse's syntax/case so all verses share one `majra` (e.g. all nominative `ُ` or all genitive `ِ`). |
| `israf` | الإصراف (Al-Israf) | `error` | `majra` mixes `fatha` with `damma` or `kasra`. | Reword the ending to match the poem's dominant `majra`. |
| `ikfa` | الإكفاء (Al-Ikfa') | `error` | `rawi` shifts to a phonetically close consonant (e.g. `د` vs `ط`, `م` vs `ن`). | Replace the rhyme word with one ending in `dominant_rawi`. |
| `ijazah` | الإجازة (Al-Ijazah) | `error` | `rawi` shifts to a distant consonant (e.g. `م` vs `ق`). | Replace the rhyme word with one ending in `dominant_rawi` (note: vocalized `ة` and `ت` validly rhyme). |
| `sinad_ridf` | سناد الردف | `error` | Mixing Ridf vs non-Ridf, or mixing `ا` Ridf with `و`/`ي` Ridf. | Make all verses carry the same Ridf class (`و` and `ي` validly inter-rhyme, e.g. `النُّجُومِ` + `عَظِيمِ`; `ا` cannot mix with `و`/`ي`). |
| `sinad_tasees` | سناد التأسيس | `error` | Mixing verses with `tasees` (`فَضَائِلُ`) and without (`جَبَلُ`). | Ensure every verse has `ا` + 1 vocalized letter before Rawi, or remove `tasees` from the outlier. |
| `sinad_hadhw` | سناد الحذو | `error` | `hadhw` mixes `fatha` with `damma`/`kasra` within the same Ridf class. | Harmonize the vowel before the Ridf across verses. |
| `sinad_ishba` | سناد الإشباع | `error`/`warning` | `ishba` (Dakhil vowel) shifts across `tasees` verses (fatha clash = `error`, damma/kasra = `warning`). | Match the Dakhil vowel (especially avoid mixing `fatha` with `damma`/`kasra`). |
| `sinad_tawjih` | سناد التوجيه | `warning` | `tawjih` (vowel before *muqayyad* Rawi) varies (`هَمَلْ` vs `شُغِلْ`). | Prefer a uniform vowel before quiescent Rawi when strict classical polish is desired. |
| `ita` | الإيطاء (Al-Ita') | `warning` | Same rhyme word repeated within `< 7` verses. | Replace one occurrence with a distinct rhyme word (ignore only if intentional *jinas* / different meanings). |

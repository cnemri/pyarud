---
name: arud
description: Deterministic Arabic prosody (علم العروض) and rhyme (علم القافية) verification, scansion, diagnosis, and repair using the pyarud/arud CLI. Use whenever composing, editing, verifying, scanning, or repairing classical Arabic poetry (الشعر العمودي — all 16 Farahidian meters), muwashshah (الموشحات), shi'r al-taf'ilah (شعر التفعيلة / free verse), or custom user-defined bahrs; checking Arabic meters (البحور), zihafat, 'ilal, kitabah 'arudiyyah (الكتابة العروضية), qafiyah, or poem-level rhyme faults (عيوب القافية).
---

# Arud — Deterministic Arabic Prosody & Rhyme Verification

LLMs tokenize Arabic into subwords and **cannot reliably count individual *harakat* (`1`) and *sakanat* (`0`) by intuition**. Geminated letters (*shaddah*), *tanween*, *hamzat wasl*, unwritten alifs (`هَذَا`, `لَكِنْ`, `اللَّهُ`), and hemistich-final *ishba'* silently shift meter boundaries.

> **Golden Rule**: Never claim an Arabic verse is metrically valid, name its meter/*zihaf*, or certify its *qafiyah* without verifying it through `pyarud` first.

---

## 1. CLI Invocation & Exit Codes

Use whichever invocation is available in your environment:

- `pyarud ...` or `arud ...` (installed console entrypoints)
- `uvx pyarud ...` (zero-install ephemeral run)
- `python -m pyarud ...` (inside a local virtual environment)

| Exit Code | Meaning |
| :--- | :--- |
| `0` | Command succeeded (and all verses/rhymes passed under `--strict`). |
| `1` | Under `--strict`: verse is metrically broken (`is_valid: false`) or poem has error-level `rhyme_faults`. |
| `2` | CLI/input error (missing file, unknown `--meter`, invalid custom TOML/JSON, or `--validate-tashkeel` failure). Errors go to `stderr`; JSON always goes to `stdout`. |

---

## 2. Mandatory 5-Step Workflow (Draft → Vocalize → Verify → Localize → Repair)

Follow this loop for every verse or poem you compose, edit, or audit:

1. **Draft** in a chosen meter (`taweel`, `kamel`, `baseet`, `wafer`, `ramal`, etc. — see [references/meters_zihafs.md](references/meters_zihafs.md), or define a custom/free-verse meter via [references/custom_meters.md](references/custom_meters.md)).
2. **Apply Full Tashkeel**: add internal *harakat*, explicit *shaddah* (especially on solar letters after `ال` and geminated roots), explicit *sukun*, and explicit word-final *i'rab* (crucial on *harakat al-rawi* so `mutlaqah` is not misread as `muqayyadah`). Confirm diacritic density with `pyarud arudi` (`tashkeel_ratio >= 0.4`; see [references/phonetics_qafiyah.md](references/phonetics_qafiyah.md)).
3. **Verify Deterministically**: run `pyarud scan --format json --strict` against the verse or full poem (add `--validate-tashkeel` to catch under-vocalized text early).
4. **Localize the Exact Fault**: inspect `is_valid`, `score`, `sadr`/`ajuz.feet[]`, `errors`, and `rhyme_faults` in JSON output.
5. **Repair & Re-Scan**: apply targeted edits (never rewrite blindly) and re-run `pyarud scan --strict` until exit code is `0` (`is_valid: true`, zero error-level `rhyme_faults`).

---

## 3. Command Cookbook

### Scan a Single Verse (Auto-Detect or Target Meter)

```bash
pyarud scan --sadr "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ" --ajuz "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ" --format json
```

Lock a target meter and enforce strict exit code `0`/`1` (also supports `--format pretty|compact|markdown`, `--lang ar|en`, `--validate-tashkeel`):

```bash
pyarud scan --sadr "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ" --ajuz "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ" --meter taweel --strict --format json
```

### Scan a Full Multi-Verse Poem & Check Rhyme Faults

Place one verse per line (`Sadr ... Ajuz` or `Sadr | Ajuz`; blank lines and `#` comments are ignored; use `-f -` to read from stdin):

```bash
pyarud scan --file poem.txt --poem --strict --format json
```

### Step-by-Step Pedagogical Explanation

Shows normalization, `tashkeel_ratio`, *Kitabah 'Arudiyyah*, binary + classical `/0` pattern, foot-by-foot alignment, `alternatives`, and Qafiyah:

```bash
pyarud explain --sadr "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ" --ajuz "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ" --format json
```

### Check Phonetics (*Kitabah 'Arudiyyah*) & Tashkeel Ratio

Supports `--no-saturate`, `--muqayyad`, and `--notation classical` (`/` and `0`):

```bash
pyarud arudi "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ" --format json
```

### Check Rhyme (*Qafiyah*) & *Tasri'*

```bash
pyarud qafiyah "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ" --format json
```

### Inspect Meters, Muhmal Meters & Zihafs

```bash
pyarud meters --show taweel --format json
pyarud meters --include-muhmal --format json
pyarud zihafs --tafeela مفاعيلن --format json
```

### Scan with Custom User-Defined Bahrs or Free Verse (*Shi'r al-Taf'ilah*)

Pass one or more `.toml` or `.json` files (see [references/custom_meters.md](references/custom_meters.md)):

```bash
pyarud scan --sadr "فَاعِلَاتُنْ فَاعِلَاتُنْ فَاعِلَاتُنْ" --custom-meters custom.toml --prefer-custom --format json
```

---

## 4. Reading JSON Diagnostics & Repairing Faults

### Key Fields in `pyarud scan --format json`

| JSON Path | What It Tells You |
| :--- | :--- |
| `is_valid`, `score` | Overall scansion verdict (`true` & `0.98–1.0` = exact classical/custom match; slight deduction reflects permitted *zihafat*). |
| `meter_key`, `bahr_type` | Matched meter key (e.g., `taweel`) and variation (`tam`, `majzoo`, `mashtoor`, `manhook`, `mukhalla`, `custom`). |
| `is_tasri` | `true` when verse 1 (*المطلع*) has verified rhythmic + rhyme *Tasri'*. |
| `errors` | Explicit pairing/structural failures (e.g., `Incompatible Arudh-Dharb pairing`). |
| `sadr.arudi_text`, `ajuz.arudi_text` | Exact phonetic spelling after shaddah/wasl/ishba' expansion — **check this first** to catch missing *tashkeel*. |
| `sadr.feet[]`, `ajuz.feet[]` | Per-foot breakdown: `foot_index`, `base_tafeela`, `actual_tafeela`, `zihaf_name_en`, `expected_pattern`, `actual_segment`, `arudi_text`, `status`. |
| `alternatives` | Other candidate meters/variations if the verse is ambiguous or near another meter. |
| `qafiyah` | `rawi`, `rawi_haraka`, `wasl`, `ridf`, `tasees`, `dakhil`, `qafiyah_type_ar`, `rhyme_classification` (`mutlaqah`/`muqayyadah`), `is_muqayyad`. |
| `rhyme_faults` *(poem mode)* | List of `{ fault_type, severity, verse_indices, description_en }` (`iqwa`, `israf`, `ikfa`, `ijazah`, `sinad_*`, `ita`). |

### Targeted Repair Playbook (By `feet[].status`)

Always fix the **exact broken foot** using `feet[i].arudi_text`, `expected_pattern`, and `actual_segment`:

1. **`status == "ok"` on every foot, yet `is_valid == false`**:
   - Check `errors` — this is an **Arudh–Dharb pairing mismatch** (e.g., `taweel` using `Hadhf` Arudh with `Qabadh` Dharb, or `khafeef` pairing `Hadhf` Arudh with `Salim` Dharb). Adjust only the final foot of Sadr or Ajuz to a valid pair from [references/meters_zihafs.md](references/meters_zihafs.md).
2. **`status == "broken"`**:
   - First inspect `arudi_text`! Many "breaks" are actually missing *shaddah*, unvocalized solar `ال`, missing final *haraka*, or missing *tanween* (see [references/phonetics_qafiyah.md](references/phonetics_qafiyah.md)).
   - If *tashkeel* is faithful, diff `actual_segment` against `expected_pattern` (`1` = *mutaharrik*, `0` = *sakin*):
     - **Extra `1` in `actual_segment`**: replace with a shorter synonym, elide via *hamzat wasl*, or apply a permitted *zihaf* (e.g., *Idmar* `1110110→1010110` in `kamel`, *Asab* `1101110→1101010` in `wafer`).
     - **Missing `1` or swapped `10`/`01`**: adjust one word inside `feet[i].arudi_text` so its *harakat/sakanat* match `expected_pattern` (or an allowed *zihaf* variant of `base_tafeela`).
3. **`status == "missing"`**:
   - The hemistich is short by the bitstring in `expected_pattern`. Insert a word/phrase whose `pyarud arudi` pattern matches `expected_pattern` (for example, `11010` = `فعولن`, `10110` = `فاعلن`).
4. **`status == "extra_bits"`**:
   - The hemistich overflows at the end by `actual_segment`. Shorten the final phrase or replace a multi-syllable word earlier in the hemistich so total weight contracts by `len(actual_segment)` bits.
5. **Poem-level `rhyme_faults`**:
   - Repair only the verses listed in `verse_indices` using the fault-specific rules in [references/phonetics_qafiyah.md](references/phonetics_qafiyah.md) (e.g., align `rawi_haraka` for `iqwa`/`israf`, match long vowel before Rawi for `sinad_ridf`, keep >= 7 verses between identical rhyme words for `ita`).

### Worked Repair Example

1. **Draft fails `--strict` (exit code `1`)**:
   - Sadr: `قِفَا نَبْكِ مِنْ ذِكْرَى حُبٍّ وَمَنْزِلِ` | Ajuz: `بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ`
   - JSON reports `is_valid: false`, `score: 0.9575`, and pinpoints `sadr.feet[2]`:
     `{ "foot_index": 2, "status": "broken", "base_tafeela": "فعولن", "expected_pattern": "11010", "actual_segment": "1010", "arudi_text": "حببن" }`
2. **Localized edit**: `حُبٍّ` (`1010`) is missing one initial *mutaharrik* (`1`) to match `فعولن` (`11010`). Replace only `حُبٍّ` → `حَبِيبٍ` (`حبيبن` = `11010`).
3. **Re-verify**: `pyarud scan --meter taweel --strict --format json` exits `0` with `is_valid: true`, `is_tasri: true`, `qafiyah.rawi: "ل"`, `qafiyah.rawi_haraka: "kasra"`, `qafiyah.rhyme_classification: "mutlaqah"`.

---

## 5. Detailed Reference Guides

- **All 16 Classical Meters, 10 Taf'ilat, Zihafs, 'Ilal & Constraints**: [references/meters_zihafs.md](references/meters_zihafs.md)
- **Tashkeel Checklist, Kitabah 'Arudiyyah Traps, Qafiyah & Rhyme-Fault Repairs**: [references/phonetics_qafiyah.md](references/phonetics_qafiyah.md)
- **Custom User-Defined Bahrs (TOML/JSON), Free Verse (`repeat_range`) & 6 Muhmal Meters**: [references/custom_meters.md](references/custom_meters.md)

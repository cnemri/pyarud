# Changelog

All notable changes to **PyArud (پَايْعَرُوضْ)** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.0.0] — 2026-11-28

A major architectural, prosodic, and developer-experience release delivering Farahidian accuracy across all 16 classical meters, a complete phonetic & Qafiyah engine rewrite, custom user-defined & free-verse meters, a zero-dependency CLI, and an open-standard AI Agent Skill.

### Breaking Changes

- **Removed prosodically invalid classes**: Removed bogus `Aql` (use `Akal` for *العقل* on `مفاعلتن`), bogus `ThalmAndQasar`, unused `Ziyada`, and unregistered classical stub `MutadarakMashtoor` from top-level public exports.
- **Removed dead shadowed shims**: Deleted unimportable `pyarud/models.py` and `pyarud/qafiyah.py` (which were always shadowed by the `pyarud/models/` and `pyarud/qafiyah/` packages).
- **Strict error signaling**: Passing an unregistered meter key to `forced_meter` / `meter_name` now raises `MeterNotFoundError` instead of silently returning `meter_key="unknown"`.
- **Truthiness semantics**: `FootAnalysis.__bool__` and `VerseAnalysis.__bool__` now evaluate `self.is_valid` (previously returned `True` for broken/missing feet and invalid verses).
- **Strict Arudh–Dharb validation**: Verses matching an incompatible Arudh–Dharb pairing (`is_valid_pair=False`) are no longer marked `is_valid=True` and now report an explicit diagnostic in `VerseAnalysis.errors`.
- **Python 3.12+**: Aligned packaging, CI, docs, and `enum.StrEnum` usage on Python `>=3.12`.

### Classical Prosody Accuracy (`pyarud.meters`)

- **All 16 classical Buhur & 29 authentic sub-meters audited against Farahidian sources** (*الخليل، الكافي للتبريزي، العيون الغامزة، ميزان الذهب*):
  - Fixed `Mustafe_lon` (`مستفعِ لن`) to forbid `Tay` (protecting its Watad Mafruq) and `Mafoolato` to forbid `Kasf` in Hashw.
  - Added missing classical compound `'ilal`: `KhabanAndQasar`, `TatheelAndKhaban`, `TatheelAndTay`, `TasbeeghAndKhaban`.
  - Fixed Arudh–Dharb matrices across `Taweel`, `Madeed`, `BaseetMajzoo`, `Wafer`, `Kamel`/`KamelMajzoo`, `Hazaj`, `Ramal`/`RamalMajzoo`, `Munsareh`, `Khafeef`/`KhafeefMajzoo`, `Mudhare`, `Muqtadheb`, `Mujtath`, `Mutakareb`/`MutakarebMajzoo`, and `Mutadarak`/`MutadarakMajzoo`.
  - Added first-class **Tasri' (*التصريع*)** pairings, **Muraqabah (*المراقبة*)** enforcement in `Mudhare` & `Muqtadheb`, **Mu'aqabah (*المعاقبة*)** enforcement in `Madeed`/`Ramal`/`Khafeef`/`Mujtath`, and **I'timad (*الاعتماد*)** preferences in `Taweel` & `Mutakareb`.
- **Unified Deterministic + Slot-Viterbi Engine**:
  - Replaced hardcoded `3..8` DFS length pruning with exact per-slot suffix `(min_len, max_len)` bounds (fixing length-2 `Batr` and length-9 `Tarfeel`).
  - Replaced the 33,856-pair Cartesian precomputation table and `SequenceMatcher` fallback with **slot-level Levenshtein Viterbi DP** directly over `MeterGrammar` slots—working uniformly across classical, Muhmal, free-verse, and custom meters.
  - Eliminated `PYTHONHASHSEED` non-determinism, clamped scores strictly to `[0.0, 1.0]`, prioritized primary vocalized readings over muqayyad fallbacks, and added authoritative Arabic surface foot names (`actual_tafeela`: e.g. `مفاعلتن + Qataf -> فعولن`, `فاعلاتن + Hadhf -> فاعلن`).
  - Made `Tafeela` immutable and safely hashable with zero `deepcopy` overhead.

### Phonetics & Qafiyah Overhaul (`pyarud.core`, `pyarud.qafiyah`)

- **Strict `1:1` Arudi ↔ Binary Bijection (`ArudiAlignment`)**: Rewrote `ArudiConverter` as an ordered, inflection-preserving compiler with guaranteed `len(arudi_text.replace(" ", "")) == len(pattern)` (verified 0 violations across 2,256 alignments) and exact `slice_arudi()` / `slice_words()` foot spans.
- **Orthography & Connected Speech**: Handled tatweel, punctuation, Lam-Alif & `ﷲ` ligatures, Persian/Urdu (`ی`/`ک`/`ہ`), Uthmani marks (`ۡ`, `ىٰ`, `وٰ`, `أُولَٰئِكَ`), accusative Fathatan irregulars (`إِلَهًا`, `رَحْمَنًا`, `دَاوُدًا`), Solar `ال` & `لِلـ`, connected Hamzat al-Wasl (`وَاسْتَمَعَ`), Iltiqa' al-Sakinayn, safe prefix guards (fixing `لَيْسَ`/`بَالِي`/`وَالِدِي`), pronominal `هاء الضمير`, single-pass `align_hemistich_variants()`, and poetic-license fallback (`أَنَا`, `هاء`).
- **Tashkeel Validation**: Added `tashkeel_ratio()` and `validate_tashkeel(..., raise_on_error=False)`.
- **Complete Classical Qafiyah & Poem-Level Rhyme Faults**:
  - Rewrote `QafiyahAnalyzer` on vocalized phonetic tokens: accurate `mutlaqah` vs `muqayyadah` classification, `wasl` & `khuruj`, strict Rawi eligibility rules (`ه`/`ة`/`و`/`ي`/`ن`), true-madd `ridf`, intra-word `tasees`/`dakhil`, all **6 classical movements** (`majra`, `nafadh`, `hadhw`, `ishba`, `rass`, `tawjih`), 5 rhythmic types, and 9 structural classifications.
  - Added opening-verse `is_tasri_rhyme()` and poem-level `detect_rhyme_faults()` covering all 10 `RhymeFaultType` faults (`iqwa`, `israf`, `ikfa`, `ijazah`, all 5 `sinad_*`, and `ita`).

### Custom User-Defined Bahrs & Opt-In Muhmal Pack (`pyarud.meters.specs`, `registry`, `muhmal`)

- **Immutable Declarative Specs**: Added frozen `ProsodicRule` (with factories `delete_at`, `quiesce_at`, `append_pattern`, `strip_suffix`, `explicit`, `compose`), `TafeelaSpec` (including `TafeelaSpec.from_arabic`), `FootSlotSpec`, `MeterSpec` (`from_tafeelat`, `from_patterns`, `free_verse`, `from_bahr_class`, `from_dict`/`to_dict`, `from_json`/`from_toml`), and fluent `MeterBuilder` raising `InvalidMeterSpecError` on invalid specs.
- **Persistent Scoped `MeterRegistry`**: Zero global mutable state—supports `classical()`, `classical_with_muhmal()`, `empty()`, `from_specs()`, `from_json()`, `from_toml()`, and non-mutating `.with_meters()` / `.without_meters()` / `ArudProcessor.with_meters()`.
- **Opt-In 6 Farahidian Neglected Meters (`MUHMAL_METERS`)**: *المستطيل، الممتد، المتوفر، المتئد، المنسرد، المطرد* via `include_muhmal=True`.
- **Modern Free-Verse (*شعر التفعيلة*) & Asymmetric Meters**: Variable foot-count `repeat_range=(min_feet, max_feet)` and asymmetric Sadr/Ajuz support without compromising classical 16-meter disambiguation.

### Zero-Dependency Arud CLI (`pyarud` / `arud` / `python -m pyarud`)

- Added stdlib-only CLI (`pyarud/cli.py`, `pyarud/__main__.py`, `[project.scripts]` for `pyarud` and `arud`) with 6 subcommands: `scan`, `arudi`, `qafiyah`, `meters`, `zihafs`, `explain`.
- Supports UTF-8 JSON (`ensure_ascii=False`) on stdout, diagnostics on stderr, CI-friendly `--strict` exit codes (`0` valid, `1` broken/rhyme fault, `2` error), stdin/file comment filtering, repeatable `--custom-meters` (`.toml`/`.json`), `--include-muhmal`, `--prefer-custom`, `--validate-tashkeel`, classical `//0` notation, and `pretty`/`compact`/`markdown`/`json` outputs.

### Arud AI Agent Skill (`skills/arud/`)

- Added open-standard Agent Skill at `skills/arud/SKILL.md` with 3 concise prosody/phonetics/custom-meter reference sheets under `skills/arud/references/`, pairing AI agents with the `pyarud` CLI for a verified **Draft → Full Tashkeel → Scan (`--strict --format json`) → Repair** loop (excluded from PyPI wheel to keep runtime packaging zero-bloat).

### API Elegance, Formatters, Docs & Engineering

- Added `ArudProcessor` canonical alias alongside `ArudhProcessor`; fixed `PoemAnalysis.is_homogeneous` (computed pre-consensus) and consensus `PoemAnalysis.bahr_type`; unified all 8 hemistich separators (` * `, ` ... `, `...`, ` | `, `   `, ` # `, ` - `, `\t`) across `scan()`, `analyze_poem()`, and CLI.
- Added `.to_json(ensure_ascii=False)` on all domain models, `RhymeFault` model, `VerseAnalysis.alternatives`, `VerseAnalysis.is_tasri`, `PoemAnalysis.rhyme_faults`, and `PoemAnalysis.has_tasri`.
- Upgraded `format_verse_report` & `format_poem_report` with bilingual `lang="ar"|"en"`, `style="pretty"|"compact"|"markdown"`, `NO_COLOR`/TTY-aware ANSI coloring, and RTL-safe banners.
- Enabled `mypy` `strict = true`, expanded Ruff lint checks, added PEP 735 `[dependency-groups]`, cleaned up all compatibility shims with explicit `__all__`, expanded the test suite to **234 tests** (including CLI & Agent Skill smoke tests), added `examples/custom_meters.py`, and completely refreshed documentation with strict `mkdocs build --strict` CI verification.

---

## [1.0.0]

- Initial zero-dependency release of PyArud for classical Arabic prosody (16 Buhur), Arudi transcription, and Qafiyah analysis.

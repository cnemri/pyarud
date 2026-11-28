# API Reference

Complete auto-generated reference for **PyArud's** strictly typed (`mypy --strict`), zero-dependency public Python API.

!!! tip "Ergonomic Aliases & JSON Serialization"
    `ArudProcessor` is exported as a first-class alias for `ArudhProcessor`. Every analysis dataclass (`VerseAnalysis`, `PoemAnalysis`, `ShatrAnalysis`, `FootAnalysis`, `QafiyahAnalysis`, `RhymeFault`, `MeterMatchCandidate`) supports `.to_dict()` and `.to_json(ensure_ascii=False)`.

## Prosody Processor (`ArudProcessor` / `ArudhProcessor`)

::: pyarud.processor.ArudhProcessor
    options:
      members:
        - analyze_verse
        - analyze_poem
        - process_poem
        - with_meters
        - without_meters
        - list_meters
        - validate_tashkeel

## Top-Level Functional Helpers

::: pyarud
    options:
      members:
        - analyze_verse
        - analyze_poem
        - scan
        - to_arudi
        - get_qafiyah
        - split_verse_string

## Custom Meters & Registry

::: pyarud.meters.registry.MeterRegistry
    options:
      members:
        - classical
        - classical_with_muhmal
        - empty
        - from_specs
        - from_json
        - from_toml
        - with_meters
        - without_meters
        - get
        - get_variants
        - has
        - list_meters

::: pyarud.meters.specs.MeterSpec
::: pyarud.meters.specs.MeterBuilder
::: pyarud.meters.specs.TafeelaSpec
::: pyarud.meters.specs.ProsodicRule

## Formatter Utilities

::: pyarud.formatters.console
    options:
      members:
        - format_verse_report
        - format_poem_report

## Phonetics & Arudi Alignment Engine

::: pyarud.core.phonetics.ArudiConverter
    options:
      members:
        - prepare_text
        - align_pattern
        - align_hemistich_variants
        - prepare_hemistich_variants
        - register_custom_spelling

::: pyarud.core.phonetics.ArudiAlignment

## Qafiyah Analyzer (Rhyme & Rhyme Faults)

::: pyarud.qafiyah.analyzer.QafiyahAnalyzer
    options:
      members:
        - analyze
        - is_tasri_rhyme
        - detect_rhyme_faults

## Domain Models & Enums

::: pyarud.models.analysis.VerseAnalysis
::: pyarud.models.analysis.PoemAnalysis
::: pyarud.models.analysis.ShatrAnalysis
::: pyarud.models.analysis.FootAnalysis
::: pyarud.models.analysis.QafiyahAnalysis
::: pyarud.models.analysis.RhymeFault
::: pyarud.models.analysis.MeterMatchCandidate

::: pyarud.models.enums.MeterKey
::: pyarud.models.enums.MeterVariation
::: pyarud.models.enums.MeterTier
::: pyarud.models.enums.FootStatus
::: pyarud.models.enums.RhymeType
::: pyarud.models.enums.RhymeFaultType

## Exceptions

::: pyarud.exceptions

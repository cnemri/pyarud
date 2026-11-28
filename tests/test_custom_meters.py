"""
Tests for Custom User-Defined Bahrs, Muhmal Circle Meters, Free-Verse Taf'ilah Meters,
Asymmetric Muwashshah Patterns, JSON/TOML Serialization, and Immutable MeterRegistry.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pyarud.core.phonetics import ArudiConverter
from pyarud.exceptions import InvalidMeterSpecError, MeterNotFoundError
from pyarud.meters import (
    EDMAAR,
    FAELATOKA,
    FAWLON,
    HADHF,
    HATHATH,
    MUHMAL_METERS,
    MUMTADD,
    MUNSARID,
    MUSTATEEL,
    MUTAFAELON,
    MUTAWAFFIR,
    MUTTAID,
    MUTTARID,
    QABADH,
    QATAA,
    SALIM,
    MeterBuilder,
    MeterRegistry,
    MeterSpec,
    ProsodicRule,
    TafeelaSpec,
)
from pyarud.models.enums import FootStatus


@pytest.fixture
def converter() -> ArudiConverter:
    return ArudiConverter()


# --- 1. ProsodicRule & TafeelaSpec Factories & Validation ---


def test_prosodic_rule_factories_and_hashability() -> None:
    r_del = ProsodicRule.delete_at("del1", 1, expected="0", name_ar="حذف الثاني", name_en="Del1")
    r_qui = ProsodicRule.quiesce_at("qui1", 1, name_ar="تسكين", name_en="Qui1")
    r_app = ProsodicRule.append_pattern("app10", "10", require_suffix="110")
    r_str = ProsodicRule.strip_suffix("str10", "10", replace_with="0")
    r_exp = ProsodicRule.explicit("exp", {"10110": "1010"})
    r_cmp = ProsodicRule.compose("cmp", r_qui, r_app)

    assert r_del.apply("10110") == "1110"
    assert r_del.apply("11010") is None  # index 1 is '1', expected '0'
    assert r_qui.apply("1110110") == "1010110"
    assert r_qui.apply("1010110") is None
    assert r_app.apply("1110110") == "111011010"
    assert r_app.apply("11010") is None
    assert r_str.apply("11010") == "1100"
    assert r_exp.apply("10110") == "1010"
    assert r_exp.apply("11010") is None
    assert r_cmp.apply("1110110") == "101011010"

    # Must be hashable so rules can be dict keys in arud_darb
    mapping = {SALIM: (SALIM, r_del), r_del: (r_str,)}
    assert mapping[SALIM] == (SALIM, r_del)

    # Validation errors
    with pytest.raises(InvalidMeterSpecError):
        ProsodicRule.delete_at("bad", -1)
    with pytest.raises(InvalidMeterSpecError):
        ProsodicRule.append_pattern("bad", "12a")
    with pytest.raises(InvalidMeterSpecError):
        ProsodicRule.explicit("bad", {})


def test_tafeela_spec_from_arabic_and_validation(converter: ArudiConverter) -> None:
    spec = TafeelaSpec.from_arabic("fawlon_ar", "فَعُولُنْ", allowed_zihafs=(QABADH,), converter=converter)
    assert spec.pattern == "11010"
    assert spec.ending_unit == "sabab_khafif"
    assert spec.apply_rule(QABADH) == "1101"

    maf = TafeelaSpec.from_arabic("mafoolato_ar", "مَفْعُولَاتُ", converter=converter)
    assert maf.pattern == "1010101"
    assert maf.ending_unit == "watad_mafruq"

    with pytest.raises(InvalidMeterSpecError):
        TafeelaSpec(key="bad", name_ar="خطأ", name_en="Bad", pattern="10201")
    with pytest.raises(InvalidMeterSpecError):
        TafeelaSpec(key="short", name_ar="قصير", name_en="Short", pattern="1")


# --- 2. Opt-In Pack: All 6 Neglected Farahidian Circle Meters (البحور المهملة) ---


def test_muhmal_meters_not_in_classical_by_default() -> None:
    classical = MeterRegistry.classical()
    assert len(MUHMAL_METERS) == 6
    for m in MUHMAL_METERS:
        assert m.key not in classical
        assert m.tier == "muhmal"

    with_muhmal = MeterRegistry.classical_with_muhmal()
    for m in MUHMAL_METERS:
        assert m.key in with_muhmal
        assert with_muhmal.get(m.key).key == m.key


@pytest.mark.parametrize(
    ("spec", "sadr_pat", "ajuz_pat"),
    [
        # 1. المستطيل: مفاعيلن فعولن مفاعيلن فعولن
        (MUSTATEEL, "110101011010110101011010", "110101011010110101011010"),
        # 2. الممتد: فاعلن فاعلاتن فاعلن فاعلاتن
        (MUMTADD, "101101011010101101011010", "101101011010101101011010"),
        # 3. المتوفر: فاعلاتُكَ فاعلاتُكَ فاعلن
        (MUTAWAFFIR, "1011011101101110110", "1011011101101110110"),
        # 4. المتئد: فاعلاتن فاعلاتن مستفعِ لن
        (MUTTAID, "101101010110101010110", "101101010110101010110"),
        # 5. المنسرد: مفاعيلن مفاعيلن فاعِ لاتن
        (MUNSARID, "110101011010101011010", "110101011010101011010"),
        # 6. المطرد: فاعِ لاتن مفاعيلن مفاعيلن
        (MUTTARID, "101101011010101101010", "101101011010101101010"),
    ],
)
def test_all_six_muhmal_meters_match_exactly(spec: MeterSpec, sadr_pat: str, ajuz_pat: str) -> None:
    reg = MeterRegistry.classical_with_muhmal()
    eng = reg.create_engine()
    matches = eng.match_verse_detailed([("", sadr_pat)], [("", ajuz_pat)])
    assert matches
    assert matches[0].grammar.meter_key == spec.key
    assert matches[0].grammar.tier == "muhmal"
    assert matches[0].is_valid_pair is True
    assert matches[0].score == 1.0


def test_mutawaffir_arabic_verse(converter: ArudiConverter) -> None:
    # مَا وُقُوفُكَ بِالرَّكَائِبِ فِي الطَّلَلْ ... مَا سُؤَالُكَ عَنْ حَبِيبِكَ قَدْ رَحَلْ
    assert FAELATOKA.pattern == "1011011"
    s = converter.prepare_text("مَا وُقُوفُكَ بِالرَّكَائِبِ فِي الطَّلَلْ", saturate=False)
    a = converter.prepare_text("مَا سُؤَالُكَ عَنْ حَبِيبِكَ قَدْ رَحَلْ", saturate=False)
    eng = MeterRegistry.classical_with_muhmal().create_engine()
    matches = eng.match_verse_detailed([s], [a])
    assert matches
    assert matches[0].grammar.meter_key == "mutawaffir"


# --- 3. Asymmetric Muwashshah, MeterBuilder & Free-Verse Taf'ilah Meters ---


def test_asymmetric_muwashshah_from_patterns() -> None:
    muwashshah = MeterSpec.from_patterns(
        key="my_muwashshah",
        name_ar="موشح أندلسي خاص",
        name_en="Custom Andalusian Muwashshah",
        sadr=["1011010", "10110"],
        ajuz=["1010110", "11010"],
    )
    reg = MeterRegistry.classical().with_meters(muwashshah)
    eng = reg.create_engine()

    matches = eng.match_verse_detailed([("", "101101010110")], [("", "101011011010")])
    assert matches
    assert matches[0].grammar.meter_key == "my_muwashshah"
    assert matches[0].grammar.tier == "custom"
    assert matches[0].is_valid_pair is True


def test_meter_builder_and_validation() -> None:
    spec = (
        MeterBuilder("custom_rhythm", "إيقاع خاص", "Custom Rhythm")
        .variation("custom")
        .priority(12)
        .add_foot("مفاعيلن")
        .add_foot("فعولن")
        .arud_darb(SALIM, [SALIM, HADHF])
        .tasri(HADHF, HADHF)
        .build()
    )
    assert spec.key == "custom_rhythm"
    assert len(spec.sadr_feet) == 2

    eng = MeterRegistry.from_specs([spec]).create_engine()
    # Strict pair: Salim -> Hadhf
    m1 = eng.match_verse_detailed([("", "110101011010")], [("", "1101010110")])
    assert m1 and m1[0].is_valid_pair and not m1[0].is_tasri
    # Tasri' pair: Hadhf -> Hadhf
    m2 = eng.match_verse_detailed([("", "1101010110")], [("", "1101010110")])
    assert m2 and m2[0].is_valid_pair and m2[0].is_tasri

    # Empty feet must raise InvalidMeterSpecError
    with pytest.raises(InvalidMeterSpecError):
        MeterBuilder("empty", "فارغ").build()

    # Unreachable Arud rule must raise InvalidMeterSpecError
    with pytest.raises(InvalidMeterSpecError):
        MeterBuilder("bad_arud", "عروض غير صالحة").add_foot("فعولن").arud_darb(QATAA, [QATAA]).build()


def test_free_verse_tafeela_meter_exact_and_broken() -> None:
    free_kamel = MeterSpec.free_verse(
        key="tafeela_kamel",
        name_ar="تفعيلة الكامل",
        name_en="Free-Verse Kamel",
        foot=MUTAFAELON,
        min_feet=1,
        max_feet=8,
        ending_rules=(SALIM, EDMAAR, QATAA, HATHATH),
    )
    reg = MeterRegistry.from_specs([free_kamel])
    eng = reg.create_engine()

    # 1 foot, 3 feet (with Edmaar + Qataa), and 5 feet must all match cleanly
    for pat, expected_count in [
        ("1110110", 1),
        ("11101101010110111010", 3),
        ("11101101010110111011010101101110", 5),
    ]:
        matches = eng.match_verse_detailed([("", pat)], [("", "")])
        assert matches, f"Free-verse failed on {expected_count} feet ({pat})"
        assert matches[0].grammar.meter_key == "tafeela_kamel"
        assert len(matches[0].sadr_deriv.feet) == expected_count

    # 9 feet exceeds max_feet=8 -> must NOT exact-match
    nine_feet = "1110110" * 9
    assert eng.match_verse_detailed([("", nine_feet)], [("", "")]) == []

    # Broken 4-foot free-verse line aligns cleanly via Viterbi DP
    broken_line = "1110110" + "1010110" + "111110" + "1110110"
    broken = eng.match_broken_verse([("", broken_line)], [("", "")])
    assert broken
    assert broken[0].grammar.meter_key == "tafeela_kamel"
    assert broken[0].sadr_alignment.feet[2].status == FootStatus.BROKEN


# --- 4. Disambiguation Fairness (Custom Meters Not Hijacked by Kamel / Wafer) ---


def test_custom_meter_containing_kamel_foot_not_hijacked() -> None:
    # A 4-foot custom meter using متفاعلن (1110110) + فعولن (11010)
    hybrid = MeterSpec.from_tafeelat(
        key="hybrid_kamel",
        name_ar="بحر هجين",
        name_en="Hybrid Kamel",
        feet=(MUTAFAELON, FAWLON, MUTAFAELON),
        arud_darb={SALIM: (SALIM,)},
    )
    reg = MeterRegistry.classical().with_meters(hybrid)
    eng = reg.create_engine()

    pat = "1110110110101110110"
    matches = eng.match_verse_detailed([("", pat)], [("", pat)])
    assert matches
    assert matches[0].grammar.meter_key == "hybrid_kamel"

    # Even when a custom meter has identical pattern to classical Kamel, prefer_custom=True lets custom win
    custom_kamel = MeterSpec.from_tafeelat(
        key="my_kamel_override",
        name_ar="كاملي الخاص",
        name_en="My Kamel Override",
        feet=(MUTAFAELON, MUTAFAELON, MUTAFAELON),
        arud_darb={SALIM: (SALIM,)},
    )
    reg2 = MeterRegistry.classical().with_meters(custom_kamel)
    eng_default = reg2.create_engine(prefer_custom=False)
    eng_prefer = reg2.create_engine(prefer_custom=True)

    kpat = "111011011101101110110"
    assert eng_default.match_verse_detailed([("", kpat)], [("", kpat)])[0].grammar.meter_key == "kamel"
    assert eng_prefer.match_verse_detailed([("", kpat)], [("", kpat)])[0].grammar.meter_key == "my_kamel_override"


# --- 5. JSON & TOML Serialization and Immutable MeterRegistry ---


def test_json_and_toml_roundtrip_and_registry_isolation(tmp_path: Path) -> None:
    custom_rule = ProsodicRule.delete_at(
        "drop_last",
        4,
        expected="0",
        name_ar="حذف الأخير",
        name_en="Drop Last",
    )
    custom_foot = TafeelaSpec(
        key="my_foot",
        name_ar="فعولن مخصص",
        name_en="MyFoot",
        pattern="11010",
        allowed_zihafs=(custom_rule,),
    )
    spec = MeterSpec.from_tafeelat(
        key="custom_json_meter",
        name_ar="بحر مخصص",
        name_en="Custom JSON Meter",
        feet=(custom_foot, custom_foot),
        arud_darb={SALIM: (SALIM, custom_rule)},
    )

    # JSON round-trip via file
    json_path = tmp_path / "meters.json"
    json_path.write_text(json.dumps({"meters": [spec.to_dict()]}, ensure_ascii=False), encoding="utf-8")
    reg_json = MeterRegistry.from_json(json_path)
    assert "custom_json_meter" in reg_json
    eng_j = reg_json.create_engine()
    m_j = eng_j.match_verse_detailed([("", "1101011010")], [("", "110101101")])
    assert m_j and m_j[0].grammar.meter_key == "custom_json_meter" and m_j[0].is_valid_pair

    # TOML loading via string & file
    toml_str = """
[[meters]]
key = "toml_free"
name_ar = "تفعيلة تومل"
name_en = "TOML Free Verse"
variation = "tafeela"
single_shatr = true
repeat_range = [1, 6]
sadr_feet = ["فعولن"]
arud_darb_rules = ["NoZehafNorEllah", "Qabadh", "Hadhf"]
"""
    toml_path = tmp_path / "custom.toml"
    toml_path.write_text(toml_str, encoding="utf-8")
    reg_toml = MeterRegistry.from_toml(toml_path)
    assert "toml_free" in reg_toml
    eng_t = reg_toml.create_engine()
    m_t = eng_t.match_verse_detailed([("", "1101011010110")], [("", "")])
    assert m_t and m_t[0].grammar.meter_key == "toml_free"

    # Persistent immutability: deriving registries must NEVER mutate MeterRegistry.classical()
    base = MeterRegistry.classical()
    base_len = len(base)
    extended = base.with_meters(spec)
    reduced = base.without_meters("mudhare")
    assert len(base) == base_len
    assert "custom_json_meter" not in base
    assert "custom_json_meter" in extended
    assert "mudhare" in base
    assert "mudhare" not in reduced

    # Unknown meter raises MeterNotFoundError
    with pytest.raises(MeterNotFoundError):
        base.get("nonexistent_bahr")
    with pytest.raises(MeterNotFoundError):
        base.grammars_for("nonexistent_bahr")


def test_composed_custom_rules_to_dict_from_dict_roundtrip() -> None:
    r1 = ProsodicRule.strip_suffix("my_hadhf", "10", name_ar="حذف مخصص", name_en="MyHadhf")
    r2 = ProsodicRule.delete_at("my_khaban", 1, expected="0", name_ar="خبن مخصص", name_en="MyKhaban")
    rc = ProsodicRule.compose("my_comp", r1, r2, name_ar="مركب مخصص", name_en="MyComp")

    spec = (
        MeterBuilder("composed_custom", "بحر مركب", "Composed Custom")
        .add_foot("فاعلاتن")
        .add_foot("فاعلاتن")
        .arud_darb(rc, [rc])
        .build()
    )
    payload = spec.to_dict()
    reloaded = MeterSpec.from_dict(payload)
    eng = MeterRegistry.from_specs([reloaded]).create_engine()
    # فاعلاتن (1011010) + rc (strip 10 -> 10110, delete idx 1 -> 1110)
    m = eng.match_verse_detailed([("", "10110101110")], [("", "10110101110")])
    assert m and m[0].grammar.meter_key == "composed_custom" and m[0].is_valid_pair

    # Out-of-order custom_rules in hand-crafted dict (composed rule listed BEFORE dependencies) must also work
    reversed_payload = dict(payload)
    reversed_payload["custom_rules"] = list(reversed(payload["custom_rules"]))
    reloaded_rev = MeterSpec.from_dict(reversed_payload)
    assert reloaded_rev.key == "composed_custom"

    # Genuine missing dependency inside compose rule still raises InvalidMeterSpecError
    bad_payload = dict(payload)
    bad_payload["custom_rules"] = [r for r in payload["custom_rules"] if r["key"] != "my_hadhf"]
    with pytest.raises(InvalidMeterSpecError):
        MeterSpec.from_dict(bad_payload)


def test_custom_meter_same_key_as_kamel_prefer_custom_not_demoted() -> None:
    # A custom meter overriding key="kamel" with prefer_custom=True must NOT be demoted by classical tiebreaks
    custom_override = MeterSpec.from_tafeelat(
        key="kamel",
        name_ar="كامل مخصص",
        name_en="Custom Kamel",
        feet=("مستفعلن", "مستفعلن"),
        arud_darb={SALIM: (SALIM,)},
        variation="custom",
        tier="custom",
    )
    reg = MeterRegistry.classical().with_meters(custom_override)
    eng = reg.create_engine(prefer_custom=True)
    # 1010110 1010110: equal cost=0 with classical RajazMajzoo (and classical KamelMajzoo also matches with Edmaar)
    matches = eng.match_verse_detailed([("", "10101101010110")], [("", "10101101010110")])
    assert matches
    assert matches[0].grammar.tier == "custom"
    assert matches[0].grammar.bahr_type == "custom"

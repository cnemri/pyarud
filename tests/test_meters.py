"""
Comprehensive Classical Arabic Prosody (علم العروض) Tests for PyArud.

Covers all 16 classical meters, authentic sub-meters, Farahidian Zihafat & 'Ilal
preconditions, Muraqabah (المراقبة), Mu'aqabah (المعاقبة), I'timad (الاعتماد),
Tasri' (التصريع), surface actual_tafeela naming, score normalization,
determinism across PYTHONHASHSEED, and Viterbi broken-verse alignment.
"""

from __future__ import annotations

import pytest

from pyarud.core.phonetics import ArudiConverter
from pyarud.meters import (
    ZIHAF_COST_MAP,
    Akal,
    BaseetMajzoo,
    Batr,
    DeterministicProsodyEngine,
    Faelaton,
    Faelon,
    Fawlon,
    Hadhf,
    Kamel,
    KamelMajzoo,
    Kasf,
    Khaban,
    KhabanAndQasar,
    Khafeef,
    KhafeefMajzoo,
    Khazal,
    Madeed,
    Mafaelaton,
    Mafoolato,
    MeterRegistry,
    Mudhare,
    Mujtath,
    Munsareh,
    Muqtadheb,
    Mustafe_lon,
    Mustafelon,
    MutadarakMajzoo,
    Mutafaelon,
    Mutakareb,
    MutakarebMajzoo,
    Nakas,
    Qabadh,
    Qasar,
    Qataa,
    Qataf,
    Ramal,
    TatheelAndKhaban,
    Tay,
    Wafer,
    Waqas,
    build_meter_grammar,
)
from pyarud.models.enums import FootStatus
from pyarud.processor import ArudhProcessor


@pytest.fixture
def processor() -> ArudhProcessor:
    return ArudhProcessor()


@pytest.fixture
def engine() -> DeterministicProsodyEngine:
    return MeterRegistry.classical().create_engine()


@pytest.fixture
def converter() -> ArudiConverter:
    return ArudiConverter()


# --- 1. Standard 16 Meters (Mnemonic Detection) ---


def test_standard_meters(processor: ArudhProcessor) -> None:
    examples = [
        ("taweel", "طَوِيلٌ لَهُ دُونَ البُحُورِ فَضَائِلُ", "فَعُولُنْ مَفَاعِيلُنْ فَعُولُنْ مَفَاعِلُ"),
        ("madeed", "لِمَدِيدِ الشِّعْرِ عِنْدِي صِفَاتُ", "فَاعِلَاتُنْ فَاعِلُنْ فَاعِلَاتُ"),
        ("baseet", "إِنَّ البَسِيطَ لَدَيهِ يُبْسَطُ الأَمَلُ", "مُسْتَفْعِلُنْ فَاعِلُنْ مُسْتَفْعِلُنْ فَعِلُ"),
        ("wafer", "بُحُورُ الشِّعْرِ وَافِرُهَا جَمِيلُ", "مُفَاعَلَتُنْ مُفَاعَلَتُنْ فَعُولُ"),
        ("kamel", "كَمُلَ الجَمَالُ مِنَ البُحُورِ الكَامِلُ", "مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُ"),
        ("hazaj", "عَلَى الأَهْزَاجِ تَسْهِيلُ", "مَفَاعِيلُنْ مَفَاعِيلُ"),
        ("rajaz", "فِي أَبْحُرِ الأَرْجَازِ بَحْرٌ يَسْهُلُ", "مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ مُسْتَفْعِلُ"),
        ("ramal", "رَمَلُ الأَبْحُرِ تَرْوِيهِ الثِّقَاتُ", "فَاعِلَاتُنْ فَاعِلَاتُنْ فَاعِلَاتُ"),
        ("saree", "بَحْرٌ سَرِيعٌ مَا لَهُ سَاحِلُ", "مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ فَاعِلُ"),
        ("munsareh", "مُنْسَرِحٌ فِيهِ يُضْرَبُ المَثَلُ", "مُسْتَفْعِلُنْ مَفْعُولَاتُ مُفْتَعِلُ"),
        ("khafeef", "يَا خَفِيفاً خَفَّتْ بِهِ الحَرَكَاتُ", "فَاعِلَاتُنْ مُسْتَفْعِلُنْ فَاعِلَاتُ"),
        ("mudhare", "تُعَدُّ المُضَارِعَاتُ", "مَفَاعِيلُ فَاعِلَاتُ"),
        ("muqtadheb", "اِقْتَضِبْ كَمَا سَأَلُوا", "مَفْعُلَاتُ مُفْتَعِلُ"),
        ("mujtath", "إِنْ جُثَّتِ الحَرَكَاتُ", "مُسْتَفْعِلُنْ فَاعِلَاتُ"),
        ("mutakareb", "عَنِ المُتَقَارِبِ قَالَ الخَلِيلُ", "فَعُولُنْ فَعُولُنْ فَعُولُنْ فَعُولُ"),
        ("mutadarak", "حَرَكَاتُ المُحْدَثِ تَنْتَقِلُ", "فَعِلُنْ فَعِلُنْ فَعِلُنْ فَعِلُ"),
    ]

    for meter, sadr, ajuz in examples:
        result = processor.process_poem([(sadr, ajuz)])
        assert result["meter"] == meter, f"Failed to detect {meter}"
        assert 0.95 <= result["verses"][0]["score"] <= 1.0, (
            f"Score out of [0.95, 1.0] for {meter}: {result['verses'][0]['score']}"
        )


# --- 2. Forced Analysis & Granular Debugging ---


def test_forced_meter_broken_ajuz(processor: ArudhProcessor) -> None:
    sadr = "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى"
    ajuz = "وَهَذَا كَلامٌ ثَقِيلٌ جِدًّا"

    result = processor.process_poem([(sadr, ajuz)], meter_name="mutakareb")
    assert result["meter"] == "mutakareb"
    verse = result["verses"][0]

    assert verse["sadr_analysis"][0]["status"] == "ok"
    assert verse["sadr_analysis"][1]["status"] == "ok"

    ajuz_feet = verse["ajuz_analysis"]
    assert ajuz_feet[0]["status"] == "ok"
    assert ajuz_feet[1]["status"] == "ok"
    assert ajuz_feet[2]["status"] == "ok"
    assert ajuz_feet[3]["status"] == "broken"
    assert verse["is_valid"] is False


def test_forced_meter_valid_zihaf(processor: ArudhProcessor) -> None:
    sadr = "يَا صَاحِبِي قِفْ وَاسْتَمِعْ قَوْلِي لَكَا"
    result = processor.process_poem([(sadr, "")], meter_name="kamel")

    assert result["meter"] == "kamel"
    feet = result["verses"][0]["sadr_analysis"]
    assert all(f["status"] == "ok" for f in feet)


# --- 3. Single Shatr Support ---


def test_single_shatr(processor: ArudhProcessor) -> None:
    sadr = "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى"
    result = processor.process_poem([(sadr, "")])

    assert result["meter"] == "mutakareb"
    assert result["verses"][0]["ajuz_analysis"] is None


def test_single_shatr_mutadarak_majzoo_not_hijacked_by_spurious_mashtoor(
    engine: DeterministicProsodyEngine, converter: ArudiConverter
) -> None:
    cand = converter.prepare_text("قِفْ عَلَى دَارِهِمْ وَابْكِيَنْ", saturate=False)
    matches = engine.match_verse_detailed([cand], [("", "")])
    assert matches
    assert matches[0].grammar.meter_key == "mutadarak"
    assert matches[0].grammar.bahr_type == "majzoo"


# --- 4. Ambiguity Resolution ---


def test_ambiguity_priority(processor: ArudhProcessor) -> None:
    sadr = "بَحْرٌ سَرِيعٌ مَا لَهُ سَاحِلُ"
    ajuz = "مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ فَاعِلُنْ"

    result = processor.process_poem([(sadr, ajuz)])
    assert result["meter"] == "saree"


# --- 5. Farahidian Tafeela & Zihaf/Illah Preconditions ---


def test_tafeela_immutability_and_allowed_zehafs() -> None:
    # Mustafe_lon must NOT allow Tay (4th letter is inside Watad Mafruq)
    assert Tay not in Mustafe_lon.allowed_zehafs
    # Mafoolato must NOT allow Kasf in Hashw (Kasf is strictly an 'Ilah)
    assert Kasf not in Mafoolato.allowed_zehafs
    # Faelon must NOT globally allow Tasheeth or Qataa
    assert Faelon.allowed_zehafs == (Khaban,)

    # Immutability & stable hash
    f1 = Fawlon()
    h1 = hash(f1)
    f2 = Qabadh(f1).modified_tafeela
    assert f1.pattern_str == "11010"
    assert f2.pattern_str == "1101"
    assert hash(f1) == h1
    assert f1 != f2


def test_zihaf_and_illah_preconditions() -> None:
    # Khaban requires sakin (0) at index 1 — must reject Fawlon (11010) where index 1 is '1'
    with pytest.raises(AssertionError):
        _ = Khaban(Fawlon()).modified_tafeela

    # Qataa requires Watad Majmu' — must reject Faelaton, Fawlon, and Mustafe_lon (all end in Sabab Khafif)
    for sabab_foot in (Faelaton(), Fawlon(), Mustafe_lon()):
        with pytest.raises(AssertionError):
            _ = Qataa(sabab_foot).modified_tafeela

    # Qasar requires Sabab Khafif — must reject Mustafelon, Mutafaelon, Faelon (end in Watad Majmu')
    for watad_foot in (Mustafelon(), Mutafaelon(), Faelon()):
        with pytest.raises(AssertionError):
            _ = Qasar(watad_foot).modified_tafeela

    # Compound rules produce exact Farahidian patterns and real Arabic surface names
    assert KhabanAndQasar(Faelaton()).modified_tafeela.pattern_str == "11100"
    assert KhabanAndQasar(Mustafe_lon()).modified_tafeela.pattern_str == "11010"
    assert KhabanAndQasar(Mustafe_lon()).modified_tafeela.actual_name == "فعولن"
    assert TatheelAndKhaban(Faelon()).modified_tafeela.pattern_str == "11100"
    assert TatheelAndKhaban(Mustafelon()).modified_tafeela.pattern_str == "1101100"
    assert Qataf(Mafaelaton()).modified_tafeela.actual_name == "فعولن"
    assert Hadhf(Faelaton()).modified_tafeela.actual_name == "فاعلن"
    assert Tay(Mustafelon()).modified_tafeela.actual_name == "مفتعلن"
    assert Batr(Fawlon()).modified_tafeela.pattern_str == "10"
    assert Batr(Fawlon()).modified_tafeela.actual_name == "فَعْ"


def test_zihaf_cost_map_fixes() -> None:
    assert ZIHAF_COST_MAP["Waqas"] == 2
    assert ZIHAF_COST_MAP["Akal"] == 2
    assert ZIHAF_COST_MAP["Khazal"] == 3
    assert ZIHAF_COST_MAP["Nakas"] == 3
    assert ZIHAF_COST_MAP[Waqas.__name__] == 2
    assert ZIHAF_COST_MAP[Akal.__name__] == 2
    assert ZIHAF_COST_MAP[Khazal.__name__] == 3
    assert ZIHAF_COST_MAP[Nakas.__name__] == 3


# --- 6. Classical Meter Accuracy & Previously Broken Forms ---


def test_mutakareb_batr_length_2_exact_match(engine: DeterministicProsodyEngine) -> None:
    # Mutakareb Tam with Abtar Darb (فَعْ = 10): فعولن فعولن فعولن فعولن / فعولن فعولن فعولن فعْ
    sadr = "11010110101101011010"
    ajuz = "11010110101101010"
    matches = engine.match_verse_detailed([("", sadr)], [("", ajuz)], target_meter="mutakareb")
    assert matches
    top = matches[0]
    assert top.grammar.bahr_cls is Mutakareb
    assert top.is_valid_pair is True
    assert top.ajuz_deriv is not None
    assert top.ajuz_deriv.feet[-1].rule_key == "Batr"
    assert top.ajuz_deriv.feet[-1].actual_tafeela == "فَعْ"
    assert 0.0 < top.score <= 1.0

    # Mutakareb Majzoo with Abtar Darb: فعولن فعولن فعو / فعولن فعولن فعْ
    m_maj = engine.match_verse_detailed([("", "1101011010110")], [("", "110101101010")], target_meter="mutakareb")
    assert m_maj and m_maj[0].grammar.bahr_cls is MutakarebMajzoo and m_maj[0].is_valid_pair


def test_kamel_majzoo_tarfeel_length_9_exact_match(engine: DeterministicProsodyEngine) -> None:
    # Majzoo al-Kamil Muraffal (متفاعلن متفاعلن / متفاعلن متفاعلاتن [len 9])
    matches = engine.match_verse_detailed(
        [("", "11101101110110")],
        [("", "1110110111011010")],
        target_meter="kamel",
    )
    assert matches
    top = matches[0]
    assert top.grammar.bahr_cls is KamelMajzoo
    assert top.is_valid_pair is True
    assert top.ajuz_deriv is not None
    assert top.ajuz_deriv.feet[-1].rule_key == "Tarfeel"
    assert top.ajuz_deriv.feet[-1].actual_tafeela == "متفاعلاتن"

    # Muraffal Mudmar (TarfeelAndEdmaar, len 9)
    matches_ed = engine.match_verse_detailed(
        [("", "11101101110110")],
        [("", "1110110101011010")],
        target_meter="kamel",
    )
    assert matches_ed
    assert matches_ed[0].ajuz_deriv is not None
    assert matches_ed[0].ajuz_deriv.feet[-1].rule_key == "TarfeelAndEdmaar"


def test_taweel_tasri_imru_al_qays(
    engine: DeterministicProsodyEngine, converter: ArudiConverter
) -> None:
    s_cands = [converter.prepare_text("أَلَا عِمْ صَبَاحًا أَيُّهَا الطَّلَلُ البَالِي", saturate=True)]
    a_cands = [converter.prepare_text("وَهَلْ يَعِمَنْ مَنْ كَانَ فِي العُصُرِ الخَالِي", saturate=True)]
    matches = engine.match_verse_detailed(s_cands, a_cands)
    assert matches
    top = matches[0]
    assert top.grammar.meter_key == "taweel"
    assert top.is_valid_pair is True
    assert top.is_tasri is True
    assert 0.95 <= top.score <= 1.0


def test_madeed_qasar_and_hadhf_khaban_batr(
    engine: DeterministicProsodyEngine, converter: ArudiConverter
) -> None:
    # 1. Madeed with Qasar Darb (فاعلاتْ 101100): لا يغرن امرأ عيشه ... كل عيش صائر للزوال
    s1 = [
        converter.prepare_text("لَا يَغُرَّنَّ امْرَأً عَيْشُهُ", saturate=True),
        converter.prepare_text("لَا يَغُرَّنَّ امْرَأً عَيْشُهُ", saturate=False),
    ]
    a1 = [
        converter.prepare_text("كُلُّ عَيْشٍ صَائِرٌ لِلزَّوَالْ", saturate=True),
        converter.prepare_text("كُلُّ عَيْشٍ صَائِرٌ لِلزَّوَالْ", saturate=False, muqayyad=True),
    ]
    m1 = engine.match_verse_detailed(s1, a1)
    assert m1 and m1[0].grammar.bahr_cls is Madeed and m1[0].is_valid_pair is True
    assert m1[0].ajuz_deriv is not None
    assert m1[0].ajuz_deriv.feet[-1].rule_key == "Qasar"

    # 2. Madeed with HadhfAndKhaban Arud + Batr Darb: رب نار بت أرمقها ... تقضم الهندي والغارا
    s2 = [converter.prepare_text("رُبَّ نَارٍ بِتُّ أَرْمُقُهَا", saturate=True)]
    a2 = [converter.prepare_text("تَقْضَمُ الهِنْدِيَّ وَالغَارَا", saturate=True)]
    m2 = engine.match_verse_detailed(s2, a2)
    assert m2 and m2[0].grammar.bahr_cls is Madeed and m2[0].is_valid_pair is True


def test_baseet_majzoo_qataa_pair(engine: DeterministicProsodyEngine) -> None:
    # BaseetMajzoo 3rd Arud (Qataa) must pair with Qataa, NOT NoZehafNorEllah
    m_valid = engine.match_verse_detailed(
        [("", "101011010110101010")],
        [("", "101011010110101010")],
        target_meter="baseet",
    )
    assert m_valid and m_valid[0].grammar.bahr_cls is BaseetMajzoo and m_valid[0].is_valid_pair is True

    m_invalid = engine.match_verse_detailed(
        [("", "101011010110101010")],
        [("", "1010110101101010110")],
        target_meter="baseet",
    )
    assert not any(m.grammar.bahr_cls is BaseetMajzoo and m.is_valid_pair for m in m_invalid)


def test_wafer_tam_only_qataf_no_bogus_aql(engine: DeterministicProsodyEngine) -> None:
    g = build_meter_grammar(Wafer)
    assert g.valid_dharb_keys == ("Qataf",)
    # Bogus '1010' ending must not match Wafer Tam
    m = engine.match_verse_detailed(
        [("", "1101110110111011010")],
        [("", "110111011011101010")],
        target_meter="wafer",
    )
    assert not m


def test_munsareh_salima_arud_and_no_hashw_kasf(
    engine: DeterministicProsodyEngine, converter: ArudiConverter
) -> None:
    # Al-Khalil's exemplar with Salima Arud (مستفعلن) + Maqtu' Darb (مفعولن)
    s = [converter.prepare_text("إِنَّ ابْنَ زَيْدٍ لَا زَالَ مُسْتَعْمِلًا", saturate=True)]
    a = [converter.prepare_text("لِلْخَيْرِ يُفْشِي فِي مِصْرِهِ العُرْفَا", saturate=True)]
    m = engine.match_verse_detailed(s, a)
    assert m and m[0].grammar.bahr_cls is Munsareh and m[0].is_valid_pair is True
    assert m[0].sadr_deriv.feet[-1].rule_key == "NoZehafNorEllah"

    # Kasf (101010) in Hashw slot 1 must be strictly forbidden
    g = build_meter_grammar(Munsareh)
    assert all(fv.rule_key != "Kasf" for fv in g.sadr_foot_slots[1])


def test_khafeef_mahdhuf_not_stolen_by_mutadarak(
    engine: DeterministicProsodyEngine, converter: ArudiConverter
) -> None:
    s = [converter.prepare_text("فَاعِلَاتُنْ مُسْتَفْعِلُنْ فَاعِلُنْ", saturate=True)]
    a = [converter.prepare_text("فَاعِلَاتُنْ مُسْتَفْعِلُنْ فَاعِلُنْ", saturate=True)]
    m = engine.match_verse_detailed(s, a)
    assert m
    assert m[0].grammar.bahr_cls is Khafeef
    assert m[0].is_valid_pair is True

    # Khafeef Hadhf Arud must NOT pair with Salima Darb (فاعلاتن)
    g = build_meter_grammar(Khafeef)
    assert ("Hadhf", "NoZehafNorEllah") not in g.valid_arudh_dharb_pairs
    assert ("Hadhf", "Hadhf") in g.valid_arudh_dharb_pairs

    # KhafeefMajzoo uses KhabanAndQasar (مقصورة مخبونة), NOT KhabanAndQataa
    g_maj = build_meter_grammar(KhafeefMajzoo)
    assert "KhabanAndQasar" in g_maj.valid_dharb_keys
    assert "KhabanAndQataa" not in g_maj.valid_dharb_keys


def test_mudhare_and_muqtadheb_muraqabah_and_itimad(
    engine: DeterministicProsodyEngine, converter: ArudiConverter
) -> None:
    # Mudhare slot 0 MUST NOT allow NoZehafNorEllah (1101010)
    g_mud = build_meter_grammar(Mudhare)
    assert {fv.rule_key for fv in g_mud.sadr_foot_slots[0]} == {"Qabadh", "Kaff"}

    # Muqtadheb slot 0 MUST ONLY allow Khaban or Tay (no Salim, no Khabal, no Kasf)
    g_muq = build_meter_grammar(Muqtadheb)
    assert {fv.rule_key for fv in g_muq.sadr_foot_slots[0]} == {"Khaban", "Tay"}
    assert g_muq.valid_arudh_keys == ("Tay",)

    # Muqtadheb with Khaban (110101 101110) must win over MutakarebMajzoo (I'timad penalty)
    s = [converter.prepare_text("أَتَانَا مُبَشِّرُنَا", saturate=True)]
    a = [converter.prepare_text("أَتَانَا مُبَشِّرُنَا", saturate=True)]
    m = engine.match_verse_detailed(s, a)
    assert m
    assert m[0].grammar.bahr_cls is Muqtadheb


def test_muaqabah_forbids_kaff_before_khaban(engine: DeterministicProsodyEngine) -> None:
    # Ramal: Kaff (101101) followed immediately by Khaban (111010) violates المعاقبة
    g_ram = build_meter_grammar(Ramal)
    derivs = engine.parse_shatr_exact(
        "10110111101010110",
        g_ram.sadr_foot_slots,
        "ramal",
        "tam",
        constraints=g_ram.adjacent_constraints,
    )
    assert derivs == []

    # Kaff followed by Salim (1011010) IS allowed
    derivs_ok = engine.parse_shatr_exact(
        "101101101101010110",
        g_ram.sadr_foot_slots,
        "ramal",
        "tam",
        constraints=g_ram.adjacent_constraints,
    )
    assert len(derivs_ok) == 1

    # Mujtath: Kaff is allowed before Salim, forbidden before Khaban
    g_muj = build_meter_grammar(Mujtath)
    assert any(fv.rule_key == "Kaff" for fv in g_muj.sadr_foot_slots[0])
    assert all(fv.rule_key != "Tay" for fv in g_muj.sadr_foot_slots[0])
    assert (
        engine.parse_shatr_exact(
            "101011111010",
            g_muj.sadr_foot_slots,
            "mujtath",
            "majzoo",
            constraints=g_muj.adjacent_constraints,
        )
        == []
    )


def test_ramal_and_mutakareb_deterministic_qasar_only() -> None:
    # Ramal & Mutakareb must use Qasar (never Qataa), eliminating PYTHONHASHSEED non-determinism
    g_ram = build_meter_grammar(Ramal)
    ram_101100 = [fv.rule_key for fv in g_ram.ajuz_foot_slots[2] if fv.pattern == "101100"]
    assert ram_101100 == ["Qasar"]
    assert "Qataa" not in g_ram.valid_dharb_keys
    assert "KhabanAndQataa" not in g_ram.valid_dharb_keys
    assert "KhabanAndQasar" in g_ram.valid_dharb_keys

    g_mut = build_meter_grammar(Mutakareb)
    mut_1100 = [fv.rule_key for fv in g_mut.ajuz_foot_slots[3] if fv.pattern == "1100"]
    assert mut_1100 == ["Qasar"]
    assert "Qataa" not in g_mut.valid_dharb_keys
    assert "ThalmAndQasar" not in g_mut.valid_dharb_keys


def test_mutadarak_majzoo_tarfeel_and_tatheel_khaban(engine: DeterministicProsodyEngine) -> None:
    # Tarfeel (فاعلاتن = 1011010)
    m1 = engine.match_verse_detailed(
        [("", "101101011010110")],
        [("", "10110101101011010")],
        target_meter="mutadarak",
    )
    assert m1 and m1[0].grammar.bahr_cls is MutadarakMajzoo and m1[0].is_valid_pair
    assert m1[0].ajuz_deriv is not None
    assert m1[0].ajuz_deriv.feet[-1].rule_key == "Tarfeel"

    # TatheelAndKhaban (فَعِلَانْ = 11100)
    m2 = engine.match_verse_detailed(
        [("", "111011101110")],
        [("", "1110111011100")],
        target_meter="mutadarak",
    )
    assert m2 and m2[0].grammar.bahr_cls is MutadarakMajzoo and m2[0].is_valid_pair
    assert m2[0].ajuz_deriv is not None
    assert m2[0].ajuz_deriv.feet[-1].rule_key == "TatheelAndKhaban"


def test_kamel_hathath_edmaar_arud_and_score_clamping(engine: DeterministicProsodyEngine) -> None:
    # Kamel with HathathAndEdmaar Arud + Hathath Darb
    m = engine.match_verse_detailed(
        [("", "111011011101101010")],
        [("", "111011011101101110")],
        target_meter="kamel",
    )
    assert m and m[0].grammar.bahr_cls is Kamel and m[0].is_valid_pair is True
    assert 0.0 <= m[0].score <= 1.0

    # 100% sound Taweel & Kamel scores must NEVER exceed 1.0
    m_taw = engine.match_verse_detailed(
        [("", "11010110101011010110110")],
        [("", "110101101010110101101010")],
        target_meter="taweel",
    )
    assert m_taw and 0.99 <= m_taw[0].score <= 1.0

    m_kam = engine.match_verse_detailed(
        [("", "111011011101101110110")],
        [("", "111011011101101110110")],
        target_meter="kamel",
    )
    assert m_kam and m_kam[0].score == 1.0


# --- 7. Slot-Level Viterbi DP Broken-Verse Alignment ---


def test_viterbi_broken_verse_alignment(engine: DeterministicProsodyEngine) -> None:
    g_mut = build_meter_grammar(Mutakareb)
    # 3 sound Fawlon + 1 broken last foot ('1010' instead of '11010')
    aln = engine.align_broken_shatr("1101011010110101010", g_mut, is_ajuz=True)
    assert aln.is_valid is False
    assert 0.5 < aln.score < 1.0
    assert [f.status for f in aln.feet] == [
        FootStatus.OK,
        FootStatus.OK,
        FootStatus.OK,
        FootStatus.BROKEN,
    ]
    assert aln.feet[0].span == (0, 5)
    assert aln.feet[3].span == (15, 19)

    # Full match_broken_verse ranks Mutakareb at the top
    broken_matches = engine.match_broken_verse(
        [("", "11010110101101011010")],
        [("", "1101011010110101010")],
    )
    assert broken_matches
    assert broken_matches[0].grammar.meter_key == "mutakareb"
    assert 0.0 <= broken_matches[0].score <= 1.0


def test_taweel_preserves_primary_mutlaqah_qabadh_over_muqayyad_hadhf(
    processor: ArudhProcessor,
) -> None:
    # Imru' al-Qays Mu'allaqah: explicit kasra on فَحَوْمَلِ must pick primary Qabadh (مطلقة), NOT forged-sukun Hadhf
    v = processor.analyze_verse(
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ",
        "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ",
    )
    assert v.meter_key == "taweel"
    assert v.is_valid is True
    assert v.ajuz is not None
    assert v.ajuz.feet[-1].zihaf_name_en == "Qabadh"
    assert v.ajuz.feet[-1].actual_tafeela == "مفاعلن"
    assert v.qafiyah is not None
    assert v.qafiyah.is_muqayyad is False
    assert v.qafiyah.rhyme_classification == "mutlaqah"
    assert v.qafiyah.rawi_haraka == "kasra"

    # IQWA detection between kasra (فَحَوْمَلِ) and damma (فَحَوْمَلُ) must trigger cleanly
    poem = processor.analyze_poem(
        [
            ("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ", "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"),
            ("فَتُوضِحَ فَالْمِقْرَاةِ لَمْ يَعْفُ رَسْمُهَا", "لِمَا نَسَجَتْهَا مِنْ جَنُوبٍ وَشَمْأَلُ"),
        ]
    )
    assert any(f.fault_type == "iqwa" for f in poem.rhyme_faults)

    # Broken-sadr Taweel (Viterbi DP path) must also preserve primary vocalized Ajuz Qabadh (مطلقة)
    v_broken = processor.analyze_verse(
        "نُطَالِبُ فِي الحَقِّ وَلِلحَيَاةِ وَسَائِلٌ",
        "وَمَهْمَا يَطُولُ الظُلْمُ فَالحَقُّ وَاقِعُ",
    )
    assert v_broken.meter_key == "taweel"
    assert v_broken.ajuz is not None
    assert v_broken.ajuz.feet[-1].zihaf_name_en == "Qabadh"
    assert v_broken.qafiyah is not None
    assert v_broken.qafiyah.is_muqayyad is False
    assert v_broken.qafiyah.rawi_haraka == "damma"

    # Truly muqayyad Taweel (explicit sukun / Hadhf Darb فعولن 11010) must still match cleanly
    v_muq = processor.analyze_verse(
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ",
        "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلْ",
    )
    assert v_muq.meter_key == "taweel"
    assert v_muq.is_valid is True
    assert v_muq.ajuz is not None
    assert v_muq.ajuz.feet[-1].zihaf_name_en == "Hadhf"
    assert v_muq.qafiyah is not None
    assert v_muq.qafiyah.is_muqayyad is True

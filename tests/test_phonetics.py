"""
Unit & Regression Tests for Arudi Phonetic Converter (الكتابة العروضية).
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from pyarud.core.phonetics import ArudiConverter


@pytest.fixture
def converter() -> ArudiConverter:
    return ArudiConverter()


def test_tanween_conversion(converter: ArudiConverter) -> None:
    # كِتَابٌ -> كتابن (11010) when unsaturated; كتابو (11010) when saturated
    arudi, pattern = converter.prepare_text("كِتَابٌ", saturate=False)
    assert arudi.endswith("ن")
    assert pattern == "11010"

    arudi_sat, pat_sat = converter.prepare_text("كِتَابٌ", saturate=True)
    assert arudi_sat == "كتابو"
    assert pat_sat == "11010"

    # Fathatan at pause saturates to Alif (ضاحكا), not Noon
    arudi_f, pat_f = converter.prepare_text("يَخْتَالُ ضَاحِكاً", saturate=True)
    assert arudi_f == "يختال ضاحكا"
    assert pat_f == "1010110110"

    # Tanween Fath mid-line must NOT swallow following space
    arudi_sp, _ = converter.prepare_text("وَعِمِي صَبَاحاً دَارَ عَبْلَةَ", saturate=False)
    assert "صباحن دار" in arudi_sp

    # Alef Maksura Tanween (هُدًى / فَتَىً)
    arudi_huda, pat_huda = converter.prepare_text("هُدًى لِلنَّاسِ", saturate=False)
    assert arudi_huda == "هدن لنناس"
    assert pat_huda == "11010101"

    arudi_fata, pat_fata = converter.prepare_text("فَتَىً كَرِيمٌ", saturate=False)
    assert arudi_fata == "فتن كريمن"
    assert pat_fata == "11011010"


def test_shadda_expansion(converter: ArudiConverter) -> None:
    # شَدَّ -> شدد (101)
    arudi, pattern = converter.prepare_text("شَدَّ", saturate=False)
    assert arudi == "شدد"
    assert pattern == "101"


def test_madda_expansion(converter: ArudiConverter) -> None:
    # آمَنَ -> أامن (1011)
    arudi, pattern = converter.prepare_text("آمَنَ", saturate=False)
    assert pattern == "1011"
    assert len(arudi) == len(pattern)

    # Lam-Alef-Madda ligature (\ufef5)
    arudi_lig, pat_lig = converter.prepare_text("\ufef5لَامِ", saturate=False)
    assert pat_lig == "110101"
    assert len(arudi_lig) == len(pat_lig)


def test_solar_and_lunar_lam(converter: ArudiConverter) -> None:
    # Mid-hemistich solar: وَالشَّمْسِ -> وششمس (10101)
    arudi, pattern = converter.prepare_text("وَالشَّمْسِ", saturate=False)
    assert "ل" not in arudi
    assert "شش" in arudi
    assert pattern == "10101"

    # Start-of-hemistich solar: الشَّمْسُ -> أششمس (10101, no spurious ل!)
    arudi_st, pat_st = converter.prepare_text("الشَّمْسُ طَالِعَةٌ", saturate=False)
    assert arudi_st == "أششمس طالعتن"
    assert pat_st == "10101101110"

    # لِلـ + solar: لِلشَّمْسِ -> لششمس (10101)
    arudi_lil, pat_lil = converter.prepare_text("لِلشَّمْسِ نُورٌ", saturate=False)
    assert arudi_lil == "لششمس نورن"
    assert pat_lil == "101011010"

    # Double prefix + solar/lunar: وَبِالشَّمْسِ / وَبِالْقَمَرِ
    arudi_dp, pat_dp = converter.prepare_text("وَبِالشَّمْسِ", saturate=False)
    assert arudi_dp == "وبششمس"
    assert pat_dp == "110101"

    arudi_dpl, pat_dpl = converter.prepare_text("وَبِالْقَمَرِ", saturate=False)
    assert arudi_dpl == "وبلقمر"
    assert pat_dpl == "110111"

    # Mid-hemistich lunar: وَالْقَمَرِ -> ولقمر (10111)
    arudi_l, pattern_l = converter.prepare_text("وَالْقَمَرِ", saturate=False)
    assert arudi_l == "ولقمر"
    assert pattern_l == "10111"


def test_non_al_prefix_words_not_corrupted(converter: ArudiConverter) -> None:
    # Words starting with بال/وال/فال/كال/تال must keep their root long Alif!
    for word, exp_arudi, exp_pat in [
        ("بَالِي حَزِينٌ", "بالي حزينن", "101011010"),
        ("وَالِدِي كَرِيمٌ", "والدي كريمن", "1011011010"),
        ("بَالِغٌ قَوْلُهُ", "بالغن قوله", "101101011"),
        ("فَالِقُ الإِصْبَاحِ", "فالقلإصباح", "1011010101"),
        ("كَالَ الطَّعَامَ", "كالططعام", "10101101"),
        ("تَالِي الكِتَابِ", "تاللكتاب", "10101101"),
    ]:
        arudi, pat = converter.prepare_text(word, saturate=False)
        assert arudi == exp_arudi, f"{word}: expected {exp_arudi!r}, got {arudi!r}"
        assert pat == exp_pat, f"{word}: expected {exp_pat!r}, got {pat!r}"


def test_wasl_and_iltiqa_al_sakinayn(converter: ArudiConverter) -> None:
    # Long vowel + Wasl (with and without explicit sukun on long vowel)
    for phrase, exp_arudi, exp_pat in [
        ("فِي البَيْتِ", "فلبيت", "10101"),
        ("فِيْ الْبَيْتِ", "فلبيت", "10101"),
        ("فِيْ الشَّمْسِ", "فششمس", "10101"),
        ("ذُوْ الْعِلْمِ", "ذلعلم", "10101"),
        ("عَلَى الأَرْضِ", "عللأرض", "110101"),
        ("عَلَى\u0670 البَيْتِ", "عللبيت", "110101"),
        # Sakin consonant before solar ال & non-ال Wasl
        ("مِنْ الشَّمْسِ", "منششمس", "110101"),
        ("عَنْ النَّاسِ", "عننناس", "110101"),
        ("هَلْ الدَّارُ", "هلددار", "110101"),
        ("مَنْ احْتَاجَ", "منحتاج", "110101"),
        ("عَلَيْكُمْ السَّلَامُ", "عليكمسسلام", "1101101101"),
        # Diphthong Waw before Wasl (not deleted!)
        ("رَمَوْا القَوْمَ", "رمولقوم", "1110101"),
        ("أَوْ البَيْتِ", "أولبيت", "110101"),
        # Tanween before Wasl (نْ -> نِ)
        ("صَبَاحاً الْخَيْرُ", "صباحنلخير", "110110101"),
        ("رَجُلٌ الشَّمْسُ", "رجلنششمس", "11110101"),
        # Connected non-ال Hamzat Wasl
        ("وَاسْتَمَعَ", "وستمع", "10111"),
        ("فَاصْبَحِينَا", "فصبحينا", "1011010"),
        ("بِاسْمِ اللهِ", "بسمللاه", "1010101"),
        ("وَاسلَمي", "وسلمي", "10110"),
    ]:
        arudi, pat = converter.prepare_text(phrase, saturate=False)
        assert arudi == exp_arudi, f"{phrase}: expected {exp_arudi!r}, got {arudi!r}"
        assert pat == exp_pat, f"{phrase}: expected {exp_pat!r}, got {pat!r}"


def test_allah_rahman_and_irregular_words(converter: ArudiConverter) -> None:
    for phrase, exp_arudi, exp_pat in [
        ("هَذَا", "هاذا", "1010"),
        ("لَكِنْ", "لاكن", "1010"),
        ("لَكِنِ الْحَقُّ", "لاكنلحقق", "10110101"),
        ("لَكِنِّي أَرَى", "لاكنني أرى", "101010110"),
        ("لَكِنَّنِي أَرَى", "لاكننني أرى", "1010110110"),
        ("هَذِي الدِّيَارُ", "هاذدديار", "10101101"),
        ("هَكَذَا القَوْلُ", "هاكذلقول", "10110101"),
        ("أَنَا شَاعِرٌ", "أن شاعرن", "1110110"),
        ("اللهُ أَكْبَرُ", "أللاه أكبر", "101011011"),
        ("أَبَى اللَّهُ إِلَّا", "أبللاه إللا", "1101011010"),
        ("بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ", "بسمللاهررحمانررحيم", "101010101010101101"),
        ("بِسْمِ اللَّـهِ الرَّحْمَـٰنِ الرَّحِيمِ", "بسمللاهررحمانررحيم", "101010101010101101"),
        ("وَاللهِ مَا قُلْتُ", "وللاه ما قلت", "1010110101"),
        ("بِاللهِ قُلْ لِي", "بللاه قل لي", "101011010"),
        ("لِلَّهِ دَرُّكَ", "لللاه دررك", "101011011"),
        ("عَلَى اللَّهِ الْكَرِيمِ", "علللاهلكريم", "11010101101"),
        ("إِلَهٌ وَاحِدٌ", "إلاهن واحدن", "1101010110"),
        ("إِلَهًا كَرِيمًا", "إلاهن كريمن", "1101011010"),
        ("رَحْمَنًا", "رحمانن", "101010"),
        ("دَاوُدًا", "داوودن", "101010"),
        ("طَاوُسًا", "طاووسن", "101010"),
        ("إِسْحَقًا", "إسحاقن", "101010"),
        ("أُولَ\u0670ئِكَ", "ألائك", "11011"),
        ("وَأُولَ\u0670ئِكُمْ", "وألائكم", "1110110"),
        ("مِائَةٌ", "مئتن", "1110"),
        ("رَحْمَنٌ", "رحمانن", "101010"),
        ("عَمرُو كَرِيمٌ", "عمر كريمن", "10111010"),
        ("قَالُواْ الْحَقَّ", "قاللحقق", "1010101"),
    ]:
        arudi, pat = converter.prepare_text(phrase, saturate=False)
        assert arudi == exp_arudi, f"{phrase}: expected {exp_arudi!r}, got {arudi!r}"
        assert pat == exp_pat, f"{phrase}: expected {exp_pat!r}, got {pat!r}"


def test_no_prefix_false_positive_collisions(converter: ArudiConverter) -> None:
    # لَيْسَ / وَلَيْسَ / فَلَيْسَ / كِيسٌ must NEVER become لياسين / كياسين!
    arudi, pat = converter.prepare_text("لَيْسَ القَمَرُ", saturate=False)
    assert arudi == "ليسلقمر"
    assert pat == "1010111"

    arudi2, pat2 = converter.prepare_text("وَلَيْسَ القَمَرُ", saturate=False)
    assert arudi2 == "وليسلقمر"
    assert pat2 == "11010111"

    arudi3, pat3 = converter.prepare_text("كِيسٌ كَبِيرٌ", saturate=False)
    assert arudi3 == "كيسن كبيرن"
    assert pat3 == "101011010"

    # لَكُنَّ (for you fem.) != لَاكِنَّ; أَوَّلِي != أُلِي
    arudi4, pat4 = converter.prepare_text("لَكُنَّ الدَّارُ", saturate=False)
    assert arudi4 == "لكننددار"
    assert pat4 == "11010101"

    arudi5, pat5 = converter.prepare_text("أَوَّلِي دَارٌ", saturate=False)
    assert arudi5 == "أوولي دارن"
    assert pat5 == "101101010"


def test_ishba_and_ha_al_damir(converter: ArudiConverter) -> None:
    # End saturation
    arudi_sat, pat_sat = converter.prepare_text("قَلَمُ", saturate=True)
    assert arudi_sat == "قلمو"
    assert pat_sat == "1110"

    arudi_unsat, pat_unsat = converter.prepare_text("قَلَمُ", saturate=False)
    assert arudi_unsat == "قلم"
    assert pat_unsat == "111"

    # Must NEVER duplicate trailing long vowels when saturate=True
    for word, exp_arudi, exp_pat in [
        ("تَكَلَّمِي", "تكللمي", "110110"),
        ("يَتَكَلَّمَا", "يتكللما", "1110110"),
        ("مَضَى", "مضى", "110"),
        ("هَذِهِ", "هاذهي", "10110"),
    ]:
        a, p = converter.prepare_text(word, saturate=True)
        assert a == exp_arudi
        assert p == exp_pat

    # Mid-line Ha' al-Damir saturates between 2 mutaharriks EVEN when muqayyad=True
    a_muq, p_muq = converter.prepare_text("لَهُ قَلْبٌ هَمَلْ", saturate=False, muqayyad=True)
    assert a_muq == "لهو قلبن همل"
    assert p_muq == "1101010110"

    # Root ه verbs/nouns must NOT saturate mid-line
    a_root, p_root = converter.prepare_text("يَكْرَهُ قَلْبِي", saturate=False)
    assert a_root == "يكره قلبي"
    assert p_root == "10111010"

    a_root2, p_root2 = converter.prepare_text("يَنْتَبِهُ قَلْبِي", saturate=False)
    assert a_root2 == "ينتبه قلبي"
    assert p_root2 == "101111010"


def test_punctuation_and_tatweel_resilience(converter: ArudiConverter) -> None:
    assert converter.prepare_text("هَذَا، قَلَمٌ", saturate=False) == ("هاذا قلمن", "10101110")
    assert converter.prepare_text("قَالُوا، نَعَمْ", saturate=False) == ("قالو نعم", "1010110")
    assert converter.prepare_text("فِي، البَيْتِ", saturate=False) == ("فلبيت", "10101")
    # Unmarked glide (ي/و) before long Alif must be vocalized (1), never swallowed as sakin (0)
    assert converter.prepare_text("أَيا لَيلُ لا اِنقَضَيت", saturate=True) == ("أيا ليل لنقضيتا", "1101011011010")
    assert converter.prepare_text("وَيا صُبحُ لا أَتَيت", saturate=True) == ("ويا صبح لا أتيتا", "1101011011010")
    assert converter.prepare_text("شَرواهُما", saturate=False) == ("شرواهما", "1010110")
    assert converter.prepare_text("الدُّنيا", saturate=False) == ("أددنيا", "101010")


def test_alignment_and_hemistich_variants(converter: ArudiConverter) -> None:
    aln = converter.align_pattern("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ", saturate=True)
    assert len(aln.arudi_text.replace(" ", "")) == len(aln.pattern)
    assert aln.slice_arudi(0, 5) == "قفا نب"
    assert aln.slice_words(len(aln.pattern) - 5, len(aln.pattern)) == "وَمَنْزِلِ"

    # Variants with poetic licenses
    ana_vars = converter.prepare_hemistich_variants("أَنَا شَاعِرٌ", include_licenses=True)
    ana_pats = [p for _, p in ana_vars]
    assert "1110110" in ana_pats
    assert "11010110" in ana_pats

    ha_vars = converter.prepare_hemistich_variants("عَلَيْهِ سَلَامٌ", include_licenses=True)
    ha_pats = [p for _, p in ha_vars]
    assert "110111010" in ha_pats
    assert "1101011010" in ha_pats


    # Accusative irregulars at pause (saturate=True) & Uthmani أُولَٰئِكَ
    assert converter.prepare_text("إِلَهًا", saturate=True) == ("إلاها", "11010")
    assert converter.prepare_text("رَحْمَنًا", saturate=True) == ("رحمانا", "101010")
    assert converter.prepare_text("دَاوُدًا", saturate=True) == ("داوودا", "101010")
    assert converter.prepare_text("طَاوُسًا", saturate=True) == ("طاووسا", "101010")
    assert converter.prepare_text("إِسْحَقًا", saturate=True) == ("إسحاقا", "101010")
    assert converter.prepare_text("أُولَ\u0670ئِكَ", saturate=True) == ("ألائكا", "110110")

    # ArudiAlignment.is_muqayyad accuracy across variants (incl. أَنَا-license on long-vowel ending!)
    alns_bal = converter.align_hemistich_variants(
        "وَقَالَتْ أَنَا مِنْكُمْ فَعُولُنْ وَقَدْ بَالِي", muqayyad=True, include_licenses=True
    )
    assert len(alns_bal) >= 2
    assert all(aln.is_muqayyad is False for aln in alns_bal)

    alns_haw = converter.align_hemistich_variants(
        "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ", muqayyad=True
    )
    assert alns_haw[0].is_muqayyad is False
    assert alns_haw[1].is_muqayyad is True

    alns_hamal = converter.align_hemistich_variants(
        "جَادَكَ الغَيْثُ إِذَا الغَيْثُ هَمَلْ", muqayyad=True
    )
    assert alns_hamal[0].is_muqayyad is True


def test_register_custom_spelling(converter: ArudiConverter) -> None:
    converter.register_custom_spelling("موسى", "مُوسَا")
    arudi, pat = converter.prepare_text("مُوسَى", saturate=False)
    assert arudi == "موسا"
    assert pat == "1010"


def test_strict_one_to_one_bijection_on_80_unseen_poems(converter: ArudiConverter) -> None:
    """Every hemistich across all 80 unseen real-world poems must obey strict 1:1 bijection."""
    dataset_path = Path(__file__).parent / "test_unseen_dataset.py"
    tree = ast.parse(dataset_path.read_text(encoding="utf-8"))
    aldiwan_80 = next(
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "ALDIWAN_80_POEMS" for t in node.targets)
    )

    checked = 0
    for poems in aldiwan_80.values():
        for poem in poems:
            for sadr, ajuz in poem["verses"]:
                for shatr in (sadr, ajuz):
                    if not shatr.strip():
                        continue
                    for sat, muq in ((True, False), (False, False), (False, True)):
                        aln = converter.align_pattern(shatr, saturate=sat, muqayyad=muq)
                        assert len(aln.arudi_text.replace(" ", "")) == len(aln.pattern), (
                            f"1:1 bijection violated for {shatr!r} (sat={sat}, muq={muq}): "
                            f"{aln.arudi_text!r} vs {aln.pattern!r}"
                        )
                        assert len(aln.arudi_positions) == len(aln.pattern)
                        assert len(aln.word_indices) == len(aln.pattern)
                        checked += 1
    assert checked > 900

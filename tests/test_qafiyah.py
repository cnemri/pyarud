"""
Unit & Regression Tests for Qafiyah and Rhyme Analyzer (علم القافية).
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from pyarud.models.enums import RhymeFaultType, RhymeType
from pyarud.qafiyah.analyzer import QafiyahAnalyzer


@pytest.fixture
def analyzer() -> QafiyahAnalyzer:
    return QafiyahAnalyzer()


def test_qafiyah_rawi_and_mutlaqah_detection(analyzer: QafiyahAnalyzer) -> None:
    # Al-Mutanabbi: القلمُ -> Rawi م, Majra damma, Wasl و, Mutlaqah!
    q = analyzer.analyze("وَالسَّيْفُ وَالرُّمْحُ وَالقِرْطَاسُ وَالقَلَمُ")
    assert q.rawi == "م"
    assert q.rawi_haraka == "damma"
    assert q.majra == "damma"
    assert q.wasl == "و"
    assert q.khuruj is None
    assert q.rhyme_classification == RhymeType.MUTLAQAH
    assert q.is_muqayyad is False
    assert q.qafiyah_type_ar == "المتراكب"
    assert q.qafiyah_text == "وَالقَلَمُ"
    assert q.qafiyah_arudi == "ولقلمو"
    assert q.qafiyah_pattern == "101110"
    assert "مطلقة" in q.structural_type_ar


def test_qafiyah_muqayyadah(analyzer: QafiyahAnalyzer) -> None:
    q = analyzer.analyze("جَادَكَ الغَيْثُ إِذَا الغَيْثُ هَمَلْ", is_muqayyad=True)
    assert q.rawi == "ل"
    assert q.rawi_haraka == "sukun"
    assert q.wasl is None
    assert q.tawjih == "fatha"
    assert q.rhyme_classification == RhymeType.MUQAYYADAH
    assert q.is_muqayyad is True
    assert q.qafiyah_text == "الغَيْثُ هَمَلْ"
    assert q.qafiyah_arudi == "غيث همل"
    assert q.structural_type_ar == "مقيدة مجردة"


def test_qafiyah_wasl_and_khuruj(analyzer: QafiyahAnalyzer) -> None:
    # Ha' Wasl with kasra -> Khuruj ي
    q1 = analyzer.analyze("كَأَنَّهُ حَبُّ فُلْفُلِهِ")
    assert q1.rawi == "ل"
    assert q1.rawi_haraka == "kasra"
    assert q1.majra == "kasra"
    assert q1.wasl == "ه"
    assert q1.khuruj == "ي"
    assert q1.nafadh == "kasra"
    assert q1.rhyme_classification == RhymeType.MUTLAQAH

    # Ha' Wasl with damma -> Khuruj و
    q2 = analyzer.analyze("وَحَيْرَانٌ تُقَسِّمُهُ")
    assert q2.rawi == "م"
    assert q2.wasl == "ه"
    assert q2.khuruj == "و"
    assert q2.nafadh == "damma"

    # Ha' Wasl + explicit Alif Khuruj (رَسْمُهَا / مَنَازِلُهَا)
    q3 = analyzer.analyze("فَتُوضِحَ فَالْمِقْرَاةِ لَمْ يَعْفُ رَسْمُهَا")
    assert q3.rawi == "م"
    assert q3.rawi_haraka == "damma"
    assert q3.wasl == "ه"
    assert q3.khuruj == "ا"
    assert q3.nafadh == "fatha"

    q4 = analyzer.analyze("يَا قَوْمُ مَنَازِلُهَا")
    assert q4.rawi == "ل"
    assert q4.wasl == "ه"
    assert q4.khuruj == "ا"
    assert q4.tasees == "ا"
    assert q4.dakhil == "ز"
    assert q4.ishba == "kasra"
    assert q4.rass == "fatha"

    # Same letter Rawi and Wasl (وَجْهَهُ -> Rawi ه with fatha, Wasl ه with damma, Khuruj و)
    q5 = analyzer.analyze("رَأَيْتُ وَجْهَهُ")
    assert q5.rawi == "ه"
    assert q5.rawi_haraka == "fatha"
    assert q5.wasl == "ه"
    assert q5.khuruj == "و"
    assert q5.nafadh == "damma"


def test_qafiyah_rawi_exceptions(analyzer: QafiyahAnalyzer) -> None:
    # Ha' preceded by sakin -> Ha' IS Rawi
    q_laday = analyzer.analyze("مَا دَامَ يُرْجَى مَا لَدَيْهِ")
    assert q_laday.rawi == "ه"
    assert q_laday.rawi_haraka == "kasra"
    assert q_laday.wasl == "ي"

    q_ula = analyzer.analyze("وَفِيهِ عَيْبٌ أَرَى عُلَاهُ")
    assert q_ula.rawi == "ه"
    assert q_ula.ridf == "ا"
    assert q_ula.wasl == "و"

    q_qatal = analyzer.analyze("يَا قَوْمُ قَتَلُوهُ")
    assert q_qatal.rawi == "ه"
    assert q_qatal.ridf == "و"
    assert q_qatal.wasl == "و"

    q_wajh = analyzer.analyze("أَشْرَقَ الوَجْهُ")
    assert q_wajh.rawi == "ه"
    assert q_wajh.ridf is None
    assert q_wajh.wasl == "و"

    # Vocalized / shadda'd Waw & Yeh -> Rawi (NOT Wasl!)
    q_afw = analyzer.analyze("جَادَ بِالعَفْوُ")
    assert q_afw.rawi == "و"
    assert q_afw.rawi_haraka == "damma"
    assert q_afw.wasl == "و"

    q_ali = analyzer.analyze("هُوَ العَلِيُّ")
    assert q_ali.rawi == "ي"
    assert q_ali.rawi_haraka == "damma"
    assert q_ali.wasl == "و"

    # Plural Waw + silent Alif (سَأَلُوا -> Rawi ل, Wasl و)
    q_saal = analyzer.analyze("اقْتَضِبْ كَمَا سَأَلُوا")
    assert q_saal.rawi == "ل"
    assert q_saal.wasl == "و"

    # Real Noon with Tanween (شَجَنٍ / زَمَانٌ -> Rawi ن!)
    q_shaj = analyzer.analyze("أَمَا تَرْثِي لِذِي شَجَنٍ")
    assert q_shaj.rawi == "ن"
    assert q_shaj.rawi_haraka == "kasra"

    q_zam = analyzer.analyze("هَذَا زَمَانٌ")
    assert q_zam.rawi == "ن"
    assert q_zam.ridf == "ا"

    # Paused Ta Marbuta after mutaharrik (مَدْرَسَةْ -> Rawi س, Wasl ه)
    q_mad = analyzer.analyze("جَمِيلَةٌ مَدْرَسَةْ", is_muqayyad=True)
    assert q_mad.rawi == "س"
    assert q_mad.wasl == "ه"


def test_qafiyah_ridf_accuracy(analyzer: QafiyahAnalyzer) -> None:
    # True madd Ridf (ي / ا including inside آ)
    q = analyzer.analyze("وَأَيُّ بَنِي آدَمٍ سَعِيدُ")
    assert q.rawi == "د"
    assert q.ridf == "ي"
    assert q.hadhw == "kasra"

    q_aram = analyzer.analyze("تَرَى بَعَرَ الأَرْآمِ")
    assert q_aram.rawi == "م"
    assert q_aram.ridf == "ا"
    assert q_aram.hadhw == "fatha"

    # Consonantal/shadda'd و and diphthongs MUST NOT be flagged as Ridf!
    q_mut = analyzer.analyze("فَدَنٌ لِأَقْضِيَ حَاجَةَ المُتَلَوِّمِ")
    assert q_mut.rawi == "م"
    assert q_mut.ridf is None

    q_nuw = analyzer.analyze("أَوَائِلَ وَرْدٍ كُنَّ بِالأَمْسِ نُوَّمَا")
    assert q_nuw.rawi == "م"
    assert q_nuw.ridf is None

    q_kul = analyzer.analyze("يَا لَبَكْرٍ أَنْشِرُوا لِي كُلَيْبًا")
    assert q_kul.rawi == "ب"
    assert q_kul.ridf is None


def test_qafiyah_tasees_and_dakhil_accuracy(analyzer: QafiyahAnalyzer) -> None:
    q = analyzer.analyze("طَوِيلٌ لَهُ دُونَ البُحُورِ فَضَائِلُ")
    assert q.rawi == "ل"
    assert q.tasees == "ا"
    assert q.dakhil == "ئ"
    assert q.ishba == "kasra"
    assert q.rass == "fatha"
    assert q.qafiyah_text == "فَضَائِلُ"

    # Ta'sees inside Madda (بِآمِلِ -> أَامِلِ)
    q_am = analyzer.analyze("مَا أَنَا بِآمِلِ")
    assert q_am.rawi == "ل"
    assert q_am.tasees == "ا"
    assert q_am.dakhil == "م"

    # Alif + Fathatan ordering (ضَاحِكاً)
    q_dah = analyzer.analyze("أَتَاكَ الرَّبِيعُ الطَّلْقُ يَخْتَالُ ضَاحِكاً")
    assert q_dah.rawi == "ك"
    assert q_dah.rawi_haraka == "fatha"
    assert q_dah.wasl == "ا"
    assert q_dah.tasees == "ا"
    assert q_dah.dakhil == "ح"

    # Must NOT trigger across word boundaries, Hamzat Wasl, or shadda!
    assert analyzer.analyze("لَا فَمُ").tasees is None
    assert analyzer.analyze("قَدْ قَالَ لِي").tasees is None
    assert analyzer.analyze("جَاءَ ابْنُ").tasees is None
    assert analyzer.analyze("رَحْمَةٌ عَامَّةُ").tasees is None


def test_qafiyah_precomputed_alignment_and_rhythmic_types(analyzer: QafiyahAnalyzer) -> None:
    text = "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"
    aln = analyzer.converter.align_pattern(text, saturate=True)
    q_from_aln = analyzer.analyze(text, alignment=aln)
    q_from_str = analyzer.analyze(text, arudi_text=aln.arudi_text, pattern=aln.pattern)
    assert q_from_aln.rawi == "ل"
    assert q_from_aln.qafiyah_type_en == "Al-Mutadarak"
    assert q_from_aln.qafiyah_text == "فَحَوْمَلِ"
    assert q_from_aln.qafiyah_arudi == "حوملي"
    assert q_from_str.qafiyah_arudi == "حوملي"
    assert q_from_str.qafiyah_pattern == q_from_aln.qafiyah_pattern


def test_is_tasri_rhyme(analyzer: QafiyahAnalyzer) -> None:
    assert analyzer.is_tasri_rhyme(
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ",
        "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ",
    )
    assert not analyzer.is_tasri_rhyme(
        "الخَيْلُ وَاللَّيْلُ وَالبَيْدَاءُ تَعْرِفُنِي",
        "وَالسَّيْفُ وَالرُّمْحُ وَالقِرْطَاسُ وَالقَلَمُ",
    )
    assert analyzer.is_tasri_rhyme(
        "يَا غَزَالاً زَانَهُ لِينُ الغَزَلْ",
        "جَادَكَ الغَيْثُ إِذَا الغَيْثُ هَمَلْ",
    )


def test_detect_rhyme_faults(analyzer: QafiyahAnalyzer) -> None:
    # Valid و/ي Ridf inter-rhyming produces NO faults
    assert (
        analyzer.detect_rhyme_faults(
            [
                analyzer.analyze("فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ"),
                analyzer.analyze("كَطَعْمِ المَوْتِ فِي أَمْرٍ عَظِيمِ"),
            ]
        )
        == []
    )

    # Valid ت/ة Rawi equivalence produces NO faults
    assert (
        analyzer.detect_rhyme_faults(
            [
                analyzer.analyze("لِمَدِيدِ الشِّعْرِ عِنْدِي صِفَاتُ"),
                analyzer.analyze("إِنَّمَا الدُّنْيَا حَيَاةُ"),
            ]
        )
        == []
    )

    # الإقواء (damma vs kasra)
    iqwa = analyzer.detect_rhyme_faults(
        [analyzer.analyze("وَالقَلَمُ"), analyzer.analyze("وَالأَكَمُ"), analyzer.analyze("وَالعَلَمِ")]
    )
    assert any(f.fault_type == RhymeFaultType.IQWA and f.verse_indices == [2] for f in iqwa)

    # الإصراف (fatha vs damma)
    israf = analyzer.detect_rhyme_faults(
        [analyzer.analyze("وَالقَلَمُ"), analyzer.analyze("وَالأَكَمُ"), analyzer.analyze("وَالعَلَمَ")]
    )
    assert any(f.fault_type == RhymeFaultType.ISRAF and f.verse_indices == [2] for f in israf)

    # الإكفاء (close makharij د vs ط) & الإجازة (distant makharij م vs ق)
    ikfa = analyzer.detect_rhyme_faults(
        [analyzer.analyze("بَائِدُ"), analyzer.analyze("خَالِدُ"), analyzer.analyze("سَاقِطُ")]
    )
    assert any(f.fault_type == RhymeFaultType.IKFA and f.verse_indices == [2] for f in ikfa)

    ijazah = analyzer.detect_rhyme_faults(
        [analyzer.analyze("القَلَمُ"), analyzer.analyze("العَدَمُ"), analyzer.analyze("الأُفُقُ")]
    )
    assert any(f.fault_type == RhymeFaultType.IJAZAH and f.verse_indices == [2] for f in ijazah)

    # سناد الردف (alef vs yeh) & سناد التأسيس (tasees vs non-tasees)
    s_ridf = analyzer.detect_rhyme_faults(
        [analyzer.analyze("سَلَامُ"), analyzer.analyze("كَلَامُ"), analyzer.analyze("عَظِيمُ")]
    )
    assert any(f.fault_type == RhymeFaultType.SINAD_RIDF for f in s_ridf)

    s_tas = analyzer.detect_rhyme_faults(
        [analyzer.analyze("فَضَائِلُ"), analyzer.analyze("مَنَازِلُ"), analyzer.analyze("جَبَلُ")]
    )
    assert any(f.fault_type == RhymeFaultType.SINAD_TASEES for f in s_tas)

    # سناد التوجيه (Ibn Zaydun: هَمَلْ [fatha] vs شُغِلْ [kasra])
    s_taw = analyzer.detect_rhyme_faults(
        [
            analyzer.analyze("إِذَا الغَيْثُ هَمَلْ", is_muqayyad=True),
            analyzer.analyze("بِهَوَاهُ قَدْ شُغِلْ", is_muqayyad=True),
        ]
    )
    assert any(f.fault_type == RhymeFaultType.SINAD_TAWJIH for f in s_taw)

    # الإيطاء (same rhyme word repeated within < 7 verses)
    ita = analyzer.detect_rhyme_faults(
        [analyzer.analyze("وَالقَلَمُ"), analyzer.analyze("وَالعَدَمُ"), analyzer.analyze("وَالقَلَمُ")]
    )
    assert any(f.fault_type == RhymeFaultType.ITA and f.verse_indices == [0, 2] for f in ita)


def test_zero_mutlaqah_misclassifications_on_80_unseen_poems(analyzer: QafiyahAnalyzer) -> None:
    """No vocalized Rawi in ALDIWAN_80_POEMS should ever be misclassified as muqayyadah."""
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
            for _sadr, ajuz in poem["verses"]:
                if not ajuz.strip():
                    continue
                q = analyzer.analyze(ajuz)
                checked += 1
                if q.rawi_haraka in ("fatha", "damma", "kasra"):
                    assert q.rhyme_classification == RhymeType.MUTLAQAH
    assert checked > 150

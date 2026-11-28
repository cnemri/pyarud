"""
Comprehensive tests for the zero-dependency PyArud CLI (`pyarud` / `arud` / `python -m pyarud`).
"""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from pyarud import __version__
from pyarud.cli import EXIT_BROKEN, EXIT_ERROR, EXIT_OK, main


def test_version_and_module_entrypoint(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["--version"])
    assert rc == EXIT_OK
    captured = capsys.readouterr()
    assert f"pyarud {__version__}" in captured.out
    assert captured.err == ""

    proc = subprocess.run(
        [sys.executable, "-m", "pyarud", "-V"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == EXIT_OK
    assert f"pyarud {__version__}" in proc.stdout


def test_scan_single_verse_json_pretty_compact_markdown(capsys: pytest.CaptureFixture[str]) -> None:
    verse = "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ ... بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"

    # JSON output (UTF-8 Arabic preserved, zero stderr)
    rc = main(["scan", verse, "--format", "json", "--strict"])
    assert rc == EXIT_OK
    out = capsys.readouterr()
    assert out.err == ""
    assert "بحر الطويل" in out.out
    data = json.loads(out.out)
    assert data["meter_key"] == "taweel"
    assert data["is_valid"] is True
    assert data["is_tasri"] is True
    assert data["qafiyah"]["rawi"] == "ل"
    assert data["qafiyah"]["rhyme_classification"] == "mutlaqah"

    # Explicit --sadr / --ajuz + English compact + --no-color
    rc2 = main(
        [
            "scan",
            "--sadr",
            "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى",
            "--ajuz",
            "فَحَقَّ الْجِهَادُ وَحَقَّ الْفِدَا",
            "--format",
            "compact",
            "--lang",
            "en",
            "--no-color",
        ]
    )
    assert rc2 == EXIT_OK
    out2 = capsys.readouterr()
    assert "Al-Mutakareb" in out2.out
    assert "\033[" not in out2.out

    # Markdown output is strictly ANSI-free even with --color
    rc3 = main(["scan", verse, "--format", "markdown", "--lang", "ar"])
    assert rc3 == EXIT_OK
    out3 = capsys.readouterr()
    assert "### البيت 1:" in out3.out
    assert "\033[" not in out3.out


def test_scan_strict_exit_codes_broken_and_rhyme_fault(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # 1. Broken verse with --strict -> exit 1
    rc = main(
        [
            "scan",
            "--sadr",
            "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى",
            "--ajuz",
            "وَهَذَا كَلامٌ ثَقِيلٌ جِدًّا",
            "-m",
            "mutakareb",
            "--format",
            "json",
            "--strict",
        ]
    )
    assert rc == EXIT_BROKEN
    out = capsys.readouterr()
    assert out.err == ""
    data = json.loads(out.out)
    assert data["is_valid"] is False

    # Same broken verse WITHOUT --strict -> exit 0
    rc_nonstrict = main(
        [
            "scan",
            "--sadr",
            "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى",
            "--ajuz",
            "وَهَذَا كَلامٌ ثَقِيلٌ جِدًّا",
            "-m",
            "mutakareb",
            "--format",
            "json",
        ]
    )
    assert rc_nonstrict == EXIT_OK
    capsys.readouterr()

    # 2. Metrically sound poem with IQWA error-severity rhyme fault + --strict -> exit 1
    poem_file = tmp_path / "iqwa_poem.txt"
    poem_file.write_text(
        "# Comment line should be ignored\n\n"
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ ... بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ\n"
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلُ ... بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلُ\n",
        encoding="utf-8",
    )
    rc_poem = main(["scan", "-f", str(poem_file), "--format", "json", "--strict"])
    assert rc_poem == EXIT_BROKEN
    poem_data = json.loads(capsys.readouterr().out)
    assert poem_data["total_verses"] == 2
    assert poem_data["valid_verses_count"] == 2
    assert any(f["fault_type"] == "iqwa" for f in poem_data["rhyme_faults"])


def test_scan_stdin_poem_mode_and_validate_tashkeel(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Single line piped via stdin with --poem
    monkeypatch.setattr(
        sys,
        "stdin",
        io.StringIO(
            "# header comment\n"
            "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ ... بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ\n"
        ),
    )
    rc = main(["scan", "-", "--poem", "--format", "json"])
    assert rc == EXIT_OK
    data = json.loads(capsys.readouterr().out)
    assert data["total_verses"] == 1
    assert data["meter_key"] == "taweel"

    # --validate-tashkeel on unvocalized text -> exit 2 + error on stderr only
    rc_tash = main(["scan", "قفا نبك من ذكرى حبيب ومنزل", "--validate-tashkeel"])
    assert rc_tash == EXIT_ERROR
    err_cap = capsys.readouterr()
    assert err_cap.out == ""
    assert "error:" in err_cap.err


def test_scan_muhmal_and_repeatable_custom_meters_toml_and_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # 1. --include-muhmal detects Al-Mustateel
    rc_m = main(
        [
            "scan",
            "--sadr",
            "لَقَدْ هَاجَ اشْتِيَاقِي غَزَالٌ فِي المَرَاعِي",
            "--ajuz",
            "أَمِيرُ الحُسْنِ يَزْهُو عَلَى كُلِّ البِقَاعِ",
            "--include-muhmal",
            "--format",
            "json",
            "--strict",
        ]
    )
    assert rc_m == EXIT_OK
    m_data = json.loads(capsys.readouterr().out)
    assert m_data["meter_key"] == "mustateel"
    assert m_data["is_valid"] is True

    # 2. Repeatable --custom-meters (.toml + .json) + --prefer-custom
    toml_file = tmp_path / "m1.toml"
    toml_file.write_text(
        """
[[meters]]
key = "toml_duo"
name_ar = "وزن تومل"
name_en = "TOML Duo"
variation = "custom"
sadr_feet = ["مفاعيلن", "فعولن"]
""",
        encoding="utf-8",
    )
    json_file = tmp_path / "m2.json"
    json_file.write_text(
        json.dumps(
            {
                "meters": [
                    {
                        "key": "json_muwashshah",
                        "name_ar": "موشح جيسون",
                        "name_en": "JSON Muwashshah",
                        "variation": "custom",
                        "sadr_feet": ["فاعلاتن", "فاعلن"],
                        "ajuz_feet": ["مستفعلن", "فاعلن"],
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    rc_c = main(
        [
            "scan",
            "--sadr",
            "فَاعِلَاتُنْ فَاعِلُنْ",
            "--ajuz",
            "مُسْتَفْعِلُنْ فَاعِلُنْ",
            "--custom-meters",
            str(toml_file),
            "--custom-meters",
            str(json_file),
            "--prefer-custom",
            "--format",
            "json",
            "--strict",
        ]
    )
    assert rc_c == EXIT_OK
    c_data = json.loads(capsys.readouterr().out)
    assert c_data["meter_key"] == "json_muwashshah"
    assert c_data["is_valid"] is True


def test_arudi_subcommand_binary_classical_json_and_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    rc = main(["arudi", "فَعُولُنْ مَفَاعِيلُ", "--format", "json"])
    assert rc == EXIT_OK
    data = json.loads(capsys.readouterr().out)
    assert set(data.keys()) == {
        "original_text",
        "arudi_text",
        "pattern",
        "classical_pattern",
        "tashkeel_ratio",
        "is_muqayyad",
        "words",
    }
    assert data["pattern"] == "110101101010"
    assert data["classical_pattern"] == "//0/0//0/0/0"
    assert data["tashkeel_ratio"] > 0.5
    assert data["is_muqayyad"] is False

    # Classical notation + stdin + --muqayyad
    monkeypatch.setattr(sys, "stdin", io.StringIO("إِذَا الْغَيْثُ هَمَلْ\n"))
    rc2 = main(["arudi", "-", "--muqayyad", "--notation", "classical"])
    assert rc2 == EXIT_OK
    out2 = capsys.readouterr().out
    assert "/" in out2
    assert "classical" in out2
    assert "Muqayyad: True" in out2


def test_qafiyah_subcommand_single_verse_and_poem_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Full verse -> extracts Ajuz + checks is_tasri against Sadr
    verse = "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ ... بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"
    rc = main(["qafiyah", verse, "--format", "json"])
    assert rc == EXIT_OK
    q_data = json.loads(capsys.readouterr().out)
    assert q_data["rawi"] == "ل"
    assert q_data["rawi_haraka"] == "kasra"
    assert q_data["rhyme_classification"] == "mutlaqah"
    assert q_data["is_tasri"] is True

    # Single hemistich pretty EN
    rc_en = main(["qafiyah", "وَالسَّيْفُ وَالرُّمْحُ وَالقِرْطَاسُ وَالقَلَمُ", "--lang", "en"])
    assert rc_en == EXIT_OK
    assert "Rawi: م" in capsys.readouterr().out

    # Multi-line poem file -> dominant_rawi, has_tasri, rhyme_faults, verses
    f = tmp_path / "poem.txt"
    f.write_text(
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ ... بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ\n"
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلُ ... بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلُ\n",
        encoding="utf-8",
    )
    rc_p = main(["qafiyah", "-f", str(f), "--format", "json"])
    assert rc_p == EXIT_OK
    p_data = json.loads(capsys.readouterr().out)
    assert p_data["dominant_rawi"] == "ل"
    assert p_data["has_tasri"] is True
    assert len(p_data["verses"]) == 2
    assert any(fl["fault_type"] == "iqwa" for fl in p_data["rhyme_faults"])


def test_meters_and_zihafs_subcommands(capsys: pytest.CaptureFixture[str]) -> None:
    # meters --list JSON (16 classical vs 22 with --include-muhmal)
    rc = main(["meters", "--list", "--format", "json"])
    assert rc == EXIT_OK
    m_list = json.loads(capsys.readouterr().out)
    assert m_list["count"] == 16

    rc_m = main(["meters", "--include-muhmal", "--format", "json"])
    assert rc_m == EXIT_OK
    m_muhmal = json.loads(capsys.readouterr().out)
    assert m_muhmal["count"] == 22

    # meters --show taweel
    rc_show = main(["meters", "--show", "taweel", "--format", "json"])
    assert rc_show == EXIT_OK
    show_data = json.loads(capsys.readouterr().out)
    assert show_data["meter_key"] == "taweel"
    assert len(show_data["variants"]) == 1
    assert show_data["variants"][0]["tasri_pairs"]

    # meters --show unknown -> exit 2
    rc_bad = main(["meters", "--show", "no_such_meter"])
    assert rc_bad == EXIT_ERROR
    err_cap = capsys.readouterr()
    assert err_cap.out == ""
    assert "error:" in err_cap.err

    # zihafs --list JSON
    rc_z = main(["zihafs", "--list", "--format", "json"])
    assert rc_z == EXIT_OK
    z_list = json.loads(capsys.readouterr().out)
    assert z_list["count"] >= 30

    # zihafs --tafeela (Arabic vocalized and English key both resolve!)
    rc_t1 = main(["zihafs", "--tafeela", "فَعُولُنْ", "--format", "json"])
    assert rc_t1 == EXIT_OK
    t_data = json.loads(capsys.readouterr().out)
    assert t_data["tafeela"]["key"] == "fawlon"
    assert any(z["key"] == "Qabadh" for z in t_data["hashw_zihafs"])
    assert any(c["key"] == "Hadhf" for c in t_data["cadence_ilal"])

    rc_t2 = main(["zihafs", "--tafeela", "mustafe_lon", "--lang", "en"])
    assert rc_t2 == EXIT_OK
    t2_out = capsys.readouterr().out
    assert "Mustafe_lon" in t2_out
    assert "Tay" not in t2_out  # Tay is strictly forbidden on Mustafe_lon!

    # Unknown tafeela -> exit 2
    rc_t_bad = main(["zihafs", "--tafeela", "not_a_tafeela"])
    assert rc_t_bad == EXIT_ERROR
    assert "error:" in capsys.readouterr().err


def test_explain_subcommand_pretty_json_markdown(capsys: pytest.CaptureFixture[str]) -> None:
    verse = "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى ... فَحَقَّ الْجِهَادُ وَحَقَّ الْفِدَا"

    rc = main(["explain", verse, "--format", "json"])
    assert rc == EXIT_OK
    data = json.loads(capsys.readouterr().out)
    assert data["input"]["sadr_tashkeel_ratio"] > 0.5
    assert "/" in data["arudi"]["sadr"]["classical_pattern"]
    assert data["analysis"]["meter_key"] == "mutakareb"

    rc_md = main(["explain", verse, "--format", "markdown", "--lang", "en"])
    assert rc_md == EXIT_OK
    md_out = capsys.readouterr().out
    assert "## Step-by-Step Prosodic Explanation" in md_out
    assert "\033[" not in md_out

    rc_ar = main(["explain", verse, "--lang", "ar", "--no-color"])
    assert rc_ar == EXIT_OK
    ar_out = capsys.readouterr().out
    assert "شرح التقطيع العروضي خطوة بخطوة" in ar_out
    assert "\033[" not in ar_out


def test_cli_error_exit_codes_and_clean_stderr(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # Unknown forced meter -> exit 2
    assert main(["scan", "قِفَا نَبْكِ", "-m", "does_not_exist"]) == EXIT_ERROR
    c1 = capsys.readouterr()
    assert c1.out == "" and "error:" in c1.err

    # Missing file -> exit 2
    assert main(["scan", "-f", str(tmp_path / "missing.txt")]) == EXIT_ERROR
    c2 = capsys.readouterr()
    assert c2.out == "" and "error:" in c2.err

    # Malformed custom meters TOML -> exit 2
    bad_toml = tmp_path / "bad.toml"
    bad_toml.write_text("not valid = [ toml", encoding="utf-8")
    assert main(["scan", "قِفَا نَبْكِ", "--custom-meters", str(bad_toml)]) == EXIT_ERROR
    c3 = capsys.readouterr()
    assert c3.out == "" and "error:" in c3.err

    # Invalid CLI flag -> exit 2
    assert main(["scan", "--nonexistent-flag"]) == EXIT_ERROR
    capsys.readouterr()

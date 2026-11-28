"""CI smoke tests for the bundled Arud Agent Skill (`skills/arud/`)."""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path

import pytest

from pyarud import ArudProcessor, MeterRegistry

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "arud"
SKILL_MD = SKILL_DIR / "SKILL.md"
CUSTOM_METERS_MD = SKILL_DIR / "references" / "custom_meters.md"


def _parse_frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    assert match is not None, "SKILL.md must begin with YAML frontmatter delimited by ---"
    result: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        assert sep == ":", f"Invalid YAML frontmatter line: {line!r}"
        result[key.strip()] = value.strip().strip('"').strip("'")
    return result


def _extract_fenced_blocks(text: str, lang: str) -> list[str]:
    return re.findall(rf"```{re.escape(lang)}\n(.*?)```", text, flags=re.S)


def test_skill_frontmatter_and_references_exist() -> None:
    assert SKILL_MD.is_file(), f"Missing {SKILL_MD}"
    content = SKILL_MD.read_text(encoding="utf-8")

    fm = _parse_frontmatter(content)
    assert fm.get("name") == "arud"
    assert len(fm.get("description", "")) >= 40

    # Verify all relative markdown links resolve to non-empty files
    links = re.findall(r"\[[^\]]+\]\((references/[^)]+)\)", content)
    assert len(links) >= 3
    for rel_path in links:
        target = SKILL_DIR / rel_path
        assert target.is_file(), f"Referenced skill file does not exist: {target}"
        assert target.read_text(encoding="utf-8").strip(), f"Referenced skill file is empty: {target}"

    for expected_ref in (
        "references/meters_zihafs.md",
        "references/phonetics_qafiyah.md",
        "references/custom_meters.md",
    ):
        assert expected_ref in links, f"SKILL.md must link to {expected_ref}"


def test_custom_meters_reference_toml_and_json_snippets_valid() -> None:
    content = CUSTOM_METERS_MD.read_text(encoding="utf-8")
    toml_blocks = _extract_fenced_blocks(content, "toml")
    json_blocks = _extract_fenced_blocks(content, "json")

    assert len(toml_blocks) >= 3, "Expected TOML recipes in custom_meters.md"
    assert len(json_blocks) >= 1, "Expected JSON recipe in custom_meters.md"

    specs = []
    for block in toml_blocks:
        reg = MeterRegistry.from_toml(block)
        assert len(reg) >= 1
        specs.extend(reg.list_meters())

    for block in json_blocks:
        reg = MeterRegistry.from_json(block)
        assert len(reg) >= 1
        specs.extend(reg.list_meters())

    proc = ArudProcessor().with_meters(*specs, prefer_custom=True)
    assert proc.analyze_verse("فَاعِلَاتُنْ فَاعِلَاتُنْ فَاعِلَاتُنْ", None, forced_meter="hurr_ramal").is_valid
    assert proc.analyze_verse("فَاعِلَاتُنْ فَاعِلُنْ", "مُسْتَفْعِلُنْ فَاعِلُنْ", forced_meter="muwashshah_andalus").is_valid
    assert proc.analyze_verse("فَاعِلَاتُنْ فَاعِلَاتُنْ", "فَاعِلَاتُنْ فَعِلُنْ", forced_meter="bahr_al_nahar").is_valid
    assert proc.analyze_verse(
        "مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ فَاعِلُنْ",
        "مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ فَاعِلُنْ",
        forced_meter="dubayt_custom",
    ).is_valid


def test_skill_cli_examples_execute_cleanly(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from pyarud.cli import main

    # Prepare fixtures for placeholder file paths referenced across skills/arud/**/*.md
    poem_file = tmp_path / "poem.txt"
    poem_file.write_text(
        "# Imru' al-Qays Mu'allaqah (Taweel)\n"
        "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ ... بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ\n"
        "فَتُوضِحَ فَالْمِقْرَاةِ لَمْ يَعْفُ رَسْمُهَا ... لِمَا نَسَجَتْهَا مِنْ جَنُوبٍ وَشَمْأَلِ\n",
        encoding="utf-8",
    )
    toml_blocks = _extract_fenced_blocks(CUSTOM_METERS_MD.read_text(encoding="utf-8"), "toml")
    custom_toml = tmp_path / "custom.toml"
    custom_toml.write_text(toml_blocks[0], encoding="utf-8")
    custom_meters_toml = tmp_path / "custom_meters.toml"
    custom_meters_toml.write_text("\n\n".join(toml_blocks), encoding="utf-8")
    free_verse_toml = tmp_path / "free_verse.toml"
    free_verse_toml.write_text(toml_blocks[0], encoding="utf-8")

    path_map = {
        "poem.txt": str(poem_file),
        "custom.toml": str(custom_toml),
        "custom_meters.toml": str(custom_meters_toml),
        "free_verse.toml": str(free_verse_toml),
    }

    executed = 0
    for md_path in sorted(SKILL_DIR.rglob("*.md")):
        content = md_path.read_text(encoding="utf-8")
        for block in _extract_fenced_blocks(content, "bash"):
            for raw_line in block.splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                tokens = shlex.split(line)
                if not tokens or tokens[0] not in ("pyarud", "arud"):
                    continue
                argv = [path_map.get(tok, tok) for tok in tokens[1:]]
                exit_code = main(argv)
                captured = capsys.readouterr()
                assert exit_code == 0, f"CLI example failed ({exit_code}) in {md_path.name}: {line}\n{captured.err}"
                assert captured.err == "", f"Unexpected stderr in {md_path.name} for {line}: {captured.err}"
                if "--format" in argv and argv[argv.index("--format") + 1] == "json":
                    payload = json.loads(captured.out)
                    assert payload, f"Empty JSON output in {md_path.name} for {line}"
                executed += 1

    assert executed >= 14, f"Expected at least 14 runnable CLI examples across skills/arud/, executed {executed}"


def test_skill_worked_repair_example_via_cli(capsys: pytest.CaptureFixture[str]) -> None:
    from pyarud.cli import main

    # Broken draft must exit 1 under --strict and flag sadr foot 2 as broken
    bad_rc = main(
        [
            "scan",
            "--sadr",
            "قِفَا نَبْكِ مِنْ ذِكْرَى حُبٍّ وَمَنْزِلِ",
            "--ajuz",
            "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ",
            "--meter",
            "taweel",
            "--strict",
            "--format",
            "json",
        ]
    )
    bad_out = json.loads(capsys.readouterr().out)
    assert bad_rc == 1
    assert bad_out["is_valid"] is False
    assert bad_out["sadr"]["feet"][2]["status"] == "broken"
    assert bad_out["sadr"]["feet"][2]["expected_pattern"] == "11010"
    assert bad_out["sadr"]["feet"][2]["actual_segment"] == "1010"

    # Repaired verse must exit 0 under --strict
    good_rc = main(
        [
            "scan",
            "--sadr",
            "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ",
            "--ajuz",
            "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ",
            "--meter",
            "taweel",
            "--strict",
            "--format",
            "json",
        ]
    )
    good_out = json.loads(capsys.readouterr().out)
    assert good_rc == 0
    assert good_out["is_valid"] is True
    assert good_out["is_tasri"] is True
    assert good_out["qafiyah"]["rawi"] == "ل"
    assert good_out["qafiyah"]["rawi_haraka"] == "kasra"
    assert good_out["qafiyah"]["rhyme_classification"] == "mutlaqah"

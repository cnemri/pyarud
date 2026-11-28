"""
Modern PyArud usage showcase: classical verse & poem scansion, broken-verse
diagnostics, Qafiyah & rhyme-fault detection, formatters, and UTF-8 JSON export.
"""

from __future__ import annotations

from pyarud import (
    ArudProcessor,
    format_poem_report,
    format_verse_report,
)


def main() -> None:
    processor = ArudProcessor()
    print("PyArud Processor Initialized (16 classical meters).")
    print("=" * 64)

    # 1. Sound Classical Verses (Auto-detection)
    sound_examples = [
        (
            "1. Mutakareb (Sound)",
            "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى",
            "فَحَقَّ الْجِهَادُ وَحَقَّ الْفِدَا",
        ),
        (
            "2. Taweel (Sound, opening-verse Tasri')",
            "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ",
            "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ",
        ),
        (
            "3. Saree (Sound)",
            "بَحْرٌ سَرِيعٌ مَا لَهُ سَاحِلُ",
            "مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ فَاعِلُنْ",
        ),
    ]

    for title, sadr, ajuz in sound_examples:
        print(f"\n--- {title} ---")
        analysis = processor.analyze_verse(sadr, ajuz)
        print(format_verse_report(analysis, lang="ar", style="pretty", color=False))

    # 2. Broken Verse Diagnostics (Forced Meter + Slot-Viterbi DP)
    broken_examples = [
        (
            "4. Broken Mutakareb (Broken final foot in Ajuz)",
            "أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى",
            "وَهَذَا كَلامٌ ثَقِيلٌ جِدًّا",
            "mutakareb",
        ),
        (
            "5. Broken Wafer (Missing final foot in Ajuz)",
            "بُحُورُ الشِّعْرِ وَافِرُهَا جَمِيلُ",
            "مُفَاعَلَتُنْ مُفَاعَلَتُنْ",
            "wafer",
        ),
        (
            "6. Broken Baseet (Truncated Sadr)",
            "إِنَّ الْبَسِيطَ لَدَيْهِ",
            "مُسْتَفْعِلُنْ فَاعِلُنْ مُسْتَفْعِلُنْ فَعِلُنْ",
            "baseet",
        ),
    ]

    for title, sadr, ajuz, forced in broken_examples:
        print(f"\n--- {title} (forced={forced}) ---")
        analysis = processor.analyze_verse(sadr, ajuz, forced_meter=forced)
        print(format_verse_report(analysis, lang="en", style="compact", color=False))

    # 3. Full Poem Analysis (Homogeneity, Tasri', Dominant Rawi, Rhyme Faults)
    print("\n--- 7. Multi-Verse Poem Analysis (Al-Taweel) ---")
    poem_verses = [
        ("قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ", "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ"),
        ("فَتُوضِحَ فَالْمِقْرَاةِ لَمْ يَعْفُ رَسْمُهَا", "لِمَا نَسَجَتْهَا مِنْ جَنُوبٍ وَشَمْأَلِ"),
    ]
    poem_report = processor.analyze_poem(poem_verses)
    print(format_poem_report(poem_report, lang="ar", style="compact", color=False))

    # 4. UTF-8 JSON Export
    print("\n--- 8. UTF-8 JSON Export (Excerpt) ---")
    json_str = poem_report.verses[0].to_json(indent=2)
    print("\n".join(json_str.splitlines()[:18]))


if __name__ == "__main__":
    main()

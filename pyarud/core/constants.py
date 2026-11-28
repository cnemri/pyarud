"""
Arabic Unicode Constants for PyArud.

Zero-dependency definitions for all Arabic letters, diacritics, Hamza variants,
Quranic/Uthmani marks, and phonetic / Qafiyah classification categories.
"""

from __future__ import annotations

# Base Letters
HAMZA = "\u0621"  # ء
ALEF_MADDA = "\u0622"  # آ
ALEF_HAMZA_ABOVE = "\u0623"  # أ
WAW_HAMZA = "\u0624"  # ؤ
ALEF_HAMZA_BELOW = "\u0625"  # إ
YEH_HAMZA = "\u0626"  # ئ
ALEF = "\u0627"  # ا
BEH = "\u0628"  # ب
TEH_MARBUTA = "\u0629"  # ة
TEH = "\u062a"  # ت
THEH = "\u062b"  # ث
JEEM = "\u062c"  # ج
HAH = "\u062d"  # ح
KHAH = "\u062e"  # خ
DAL = "\u062f"  # د
THAL = "\u0630"  # ذ
REH = "\u0631"  # ر
ZAIN = "\u0632"  # ز
SEEN = "\u0633"  # س
SHEEN = "\u0634"  # ش
SAD = "\u0635"  # ص
DAD = "\u0636"  # ض
TAH = "\u0637"  # ط
ZAH = "\u0638"  # ظ
AIN = "\u0639"  # ع
GHAIN = "\u063a"  # غ
TATWEEL = "\u0640"  # ـ
FEH = "\u0641"  # ف
QAF = "\u0642"  # ق
KAF = "\u0643"  # ك
LAM = "\u0644"  # ل
MEEM = "\u0645"  # م
NOON = "\u0646"  # ن
HEH = "\u0647"  # ه
HAA = HEH  # ه
HA = HEH  # ه
WAW = "\u0648"  # و
ALEF_MAKSURA = "\u0649"  # ى
YEH = "\u064a"  # ي
WASLA = "\u0671"  # ٱ
DAGGER_ALEF = "\u0670"  # ٰ (superscript / dagger alif)

# Diacritics (Harakat, Tanween & Uthmani Marks)
FATHATAN = "\u064b"  # ً
DAMMATAN = "\u064c"  # ٌ
KASRATAN = "\u064d"  # ٍ
FATHA = "\u064e"  # َ
DAMMA = "\u064f"  # ُ
KASRA = "\u0650"  # ِ
SHADDA = "\u0651"  # ّ
SUKUN = "\u0652"  # ْ
MADDA_ABOVE = "\u0653"  # ٓ
HAMZA_ABOVE = "\u0654"  # ٔ
HAMZA_BELOW = "\u0655"  # ٕ
SUBSCRIPT_ALEF = "\u0656"  # ٖ
INVERTED_DAMMA = "\u0657"  # ٗ

# Quranic / Uthmani & Keyboard Variant Characters
SMALL_HIGH_ROUNDED_ZERO = "\u06df"  # ۟
SMALL_HIGH_UPRIGHT_ZERO = "\u06e0"  # ۠
UTHMANI_SUKUN = "\u06e1"  # ۡ (small high dotless head of khah)
SMALL_WAW = "\u06e5"  # ۥ
SMALL_YEH = "\u06e6"  # ۦ
QURANIC_ANNOTATION_MARKS = (
    "\u06d6\u06d7\u06d8\u06d9\u06da\u06db\u06dc\u06dd\u06de"
    "\u06df\u06e0\u06e2\u06e3\u06e4\u06e7\u06e8\u06e9\u06ea\u06eb\u06ec\u06ed"
)
ZERO_WIDTH_CHARS = "\u200b\u200c\u200d\u200e\u200f\ufeff"

FARSI_YEH = "\u06cc"  # ی
FARSI_KAF = "\u06a9"  # ک
HEH_GOAL = "\u06c1"  # ہ
ALLAH_LIGATURE = "\ufdf2"  # ﷲ

# Character Groupings
HARAKAT = (FATHA, DAMMA, KASRA)
TANWEEN = (FATHATAN, DAMMATAN, KASRATAN)
SHORT_VOWELS = HARAKAT
LONG_VOWELS = (ALEF, WAW, YEH, ALEF_MAKSURA, DAGGER_ALEF)
TASHKEEL = (
    FATHATAN,
    DAMMATAN,
    KASRATAN,
    FATHA,
    DAMMA,
    KASRA,
    SHADDA,
    SUKUN,
    MADDA_ABOVE,
    HAMZA_ABOVE,
    HAMZA_BELOW,
    SUBSCRIPT_ALEF,
    INVERTED_DAMMA,
    DAGGER_ALEF,
    UTHMANI_SUKUN,
    SMALL_WAW,
    SMALL_YEH,
)

ALPHABETIC_LETTERS = (
    ALEF,
    BEH,
    TEH,
    THEH,
    JEEM,
    HAH,
    KHAH,
    DAL,
    THAL,
    REH,
    ZAIN,
    SEEN,
    SHEEN,
    SAD,
    DAD,
    TAH,
    ZAH,
    AIN,
    GHAIN,
    FEH,
    QAF,
    KAF,
    LAM,
    MEEM,
    NOON,
    HEH,
    WAW,
    YEH,
)

HAMZAT = (
    HAMZA,
    ALEF_MADDA,
    ALEF_HAMZA_ABOVE,
    ALEF_HAMZA_BELOW,
    WAW_HAMZA,
    YEH_HAMZA,
    WASLA,
)

LETTERS = "".join(ALPHABETIC_LETTERS + HAMZAT + (ALEF_MAKSURA, TEH_MARBUTA))

# 14 Solar letters (الحروف الشمسية) and 14 Lunar letters (الحروف القمرية + أشكال الهمزة)
SUN_LETTERS = "تثدذرزسشصضطظلن"
MOON_LETTERS = "ءأإآؤئابجحخعغفقكمهوي"

ARABIC_PUNCTUATION = "،؛؟«»؍٪٫٬۔"
UNICODE_PUNCTUATION = "…—–“”‘’•·‹›„‚"
ALL_PUNCTUATION = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~" + ARABIC_PUNCTUATION + UNICODE_PUNCTUATION

# Fast lookup sets for O(1) membership testing
HARAKAT_SET = frozenset(HARAKAT)
TANWEEN_SET = frozenset(TANWEEN)
TASHKEEL_SET = frozenset(TASHKEEL)
SUN_LETTERS_SET = frozenset(SUN_LETTERS)
MOON_LETTERS_SET = frozenset(MOON_LETTERS)
LONG_VOWELS_SET = frozenset(LONG_VOWELS)
LETTERS_SET = frozenset(LETTERS)
CONSONANTS_NON_ALEF_SET = frozenset(c for c in LETTERS if c not in (ALEF, ALEF_MAKSURA))

# Phonetic & Qafiyah Mappings
HARAKA_NAMES: dict[str, str] = {
    FATHA: "fatha",
    DAMMA: "damma",
    KASRA: "kasra",
    FATHATAN: "fatha",
    DAMMATAN: "damma",
    KASRATAN: "kasra",
    SUKUN: "sukun",
}

HARAKA_TO_LONG_VOWEL: dict[str, str] = {
    FATHA: ALEF,
    DAMMA: WAW,
    KASRA: YEH,
    FATHATAN: ALEF,
    DAMMATAN: WAW,
    KASRATAN: YEH,
}

TANWEEN_TO_HARAKA: dict[str, str] = {
    FATHATAN: FATHA,
    DAMMATAN: DAMMA,
    KASRATAN: KASRA,
}

LONG_VOWEL_TO_HARAKA: dict[str, str] = {
    ALEF: FATHA,
    ALEF_MAKSURA: FATHA,
    WAW: DAMMA,
    YEH: KASRA,
}

# Classical articulatory proximity groups (مخارج الحروف المتقاربة) for Ikfa' vs Ijazah
PHONETIC_PROXIMITY_GROUPS: tuple[frozenset[str], ...] = (
    frozenset({"ط", "د", "ت", "ة"}),
    frozenset({"ظ", "ذ", "ث"}),
    frozenset({"ص", "س", "ز"}),
    frozenset({"ض", "ظ", "د", "ط"}),
    frozenset({"ن", "ل", "ر"}),
    frozenset({"م", "ن"}),
    frozenset({"ب", "م", "ف", "و"}),
    frozenset({"ق", "ك"}),
    frozenset({"ج", "ش", "ي"}),
    frozenset({"ع", "ح", "ه", "ء"}),
    frozenset({"خ", "غ", "ح", "ق"}),
)

# Deterministic meter priority weights for classical Farahidian ranking (single source of truth)
METER_PRIORITY: dict[str, int] = {
    "taweel": 30,
    "hazaj": 25,
    "rajaz": 25,
    "saree": 25,
    "kamel": 20,
    "baseet": 20,
    "ramal": 20,
    "khafeef": 20,
    "mutakareb": 20,
    "mutadarak": 20,
    "wafer": 10,
    "munsareh": 15,
    "madeed": 15,
    "mujtath": 10,
    "mudhare": 10,
    "muqtadheb": 10,
}

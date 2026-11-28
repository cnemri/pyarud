"""
Classical Zihafat (Poetic Variations) and 'Ilal (Cadence Modifications) for PyArud.

In classical Farahidian Arabic prosody (علم العروض الخليلي):
- Zihaf (زحاف): A non-binding modification affecting the second letter of a Sabab
  (deleting a Sakin or deleting/quieting a Mutaharrik). Divided into:
  - Single Zihaf (الزحاف المفرد): الخبن، الطي، الوقص، القبض، الكف، العقل، الإضمار، العصب.
  - Compound/Double Zihaf (الزحاف المزدوج): الخبل، الخزل، الشكل، النقص.
- 'Ilah (علة): A binding cadence modification occurring in the Arud (hemistich end)
  or Darb (verse end), divided into:
  - 'Ilal by Addition (علل الزيادة): الترفيل، التذييل، التسبيغ.
  - 'Ilal by Deletion (علل النقص): الحذف، القطف، القطع، القصر، البتر، الحذذ، الصلم، الكسف، الوقف.
- Ma Yajri Majra al-Illah / Zihaf (ما يجري مجرى العلة أو الزحاف): التشعيث والخرم (الثلم، الثرم).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

if TYPE_CHECKING:
    from .tafeela import Tafeela


class BaseEllahZehaf:
    """Base class for all Zihaf (prosodic variations) and 'Ilal (cadence defects)."""

    name_ar: ClassVar[str] = "سالمة"
    name_en: ClassVar[str] = "Salim"
    description_ar: ClassVar[str] = "خالية من التغيير"
    kind: ClassVar[str] = "salim"
    cost: ClassVar[int] = 0
    is_illah: ClassVar[bool] = False

    def __init__(self, tafeela: Tafeela) -> None:
        self.tafeela: Tafeela = tafeela.clone()
        self._modified: bool = False

    def modify_tafeela(self) -> None:
        """Apply this prosodic transformation to ``self.tafeela``."""

    @property
    def modified_tafeela(self) -> Tafeela:
        if self._modified:
            return self.tafeela

        self.modify_tafeela()
        self.tafeela = self.tafeela.with_applied_rule(self.__class__)
        self._modified = True
        return self.tafeela


class NoZehafNorEllah(BaseEllahZehaf):
    """Represents a sound, unmodified foot (سالم / صحيح)."""

    name_ar = "سالمة (صحيحة)"
    name_en = "Salim / Sahih"
    description_ar = "تفعيلة سالمة من الزحاف والعلة"
    kind = "salim"
    cost = 0
    is_illah = False

    @property
    def modified_tafeela(self) -> Tafeela:
        if not self._modified:
            self.tafeela = self.tafeela.with_applied_rule(None)
            self._modified = True
        return self.tafeela


class BaseSingleHazfZehaf(BaseEllahZehaf):
    """Removes a specific Sakin (0) or Mutaharrik (1) letter at ``affected_index``."""

    affected_index: ClassVar[int] = 0
    expected_bit: ClassVar[int | None] = None
    kind = "zihaf"
    cost = 1

    def modify_tafeela(self) -> None:
        idx = self.affected_index
        pat = self.tafeela.pattern
        if idx < 0 or idx >= len(pat):
            raise AssertionError(
                f"{self.__class__.__name__}: index {idx} out of range for {self.tafeela.pattern_str}"
            )
        if self.expected_bit is not None and pat[idx] != self.expected_bit:
            raise AssertionError(
                f"{self.__class__.__name__}: expected bit {self.expected_bit} at index {idx}, "
                f"got {pat[idx]} in {self.tafeela.pattern_str}"
            )
        self.tafeela = self.tafeela.with_deleted(idx)


class BaseSingleTaskeenZehaf(BaseEllahZehaf):
    """Changes a Mutaharrik (1) to Sakin (0) at ``affected_index``."""

    affected_index: ClassVar[int] = 0
    kind = "zihaf"
    cost = 1

    def modify_tafeela(self) -> None:
        idx = self.affected_index
        pat = self.tafeela.pattern
        if idx < 0 or idx >= len(pat):
            raise AssertionError(
                f"{self.__class__.__name__}: index {idx} out of range for {self.tafeela.pattern_str}"
            )
        if pat[idx] != 1:
            raise AssertionError(
                f"{self.__class__.__name__}: expected mutaharrik (1) at index {idx}, "
                f"got {pat[idx]} in {self.tafeela.pattern_str}"
            )
        self.tafeela = self.tafeela.with_edited(idx, 0)


# ==========================================
# 1. Single Zihafat (الزحاف المفرد - 8)
# ==========================================


class Khaban(BaseSingleHazfZehaf):
    """Khabn (الخبن): Deletion of the 2nd Sakin letter (e.g. فاعلن -> فَعِلُنْ، مستفعلن -> مفاعلن)."""

    name_ar = "مخبونة (الخبن)"
    name_en = "Khaban"
    description_ar = "حذف الثاني الساكن"
    affected_index = 1
    expected_bit = 0
    cost = 1


class Tay(BaseSingleHazfZehaf):
    """Tayy (الطي): Deletion of the 4th Sakin letter (e.g. مستفعلن -> مفتعلن، مفعولاتُ -> فاعلاتُ)."""

    name_ar = "مطوية (الطي)"
    name_en = "Tay"
    description_ar = "حذف الرابع الساكن"
    affected_index = 3
    expected_bit = 0
    cost = 1


class Waqas(BaseSingleHazfZehaf):
    """Waqs (الوقص): Deletion of the 2nd Mutaharrik letter (متفاعلن -> مفاعلن)."""

    name_ar = "موقوصة (الوقص)"
    name_en = "Waqas"
    description_ar = "حذف الثاني المتحرك"
    affected_index = 1
    expected_bit = 1
    cost = 2


class Qabadh(BaseSingleHazfZehaf):
    """Qabdh (القبض): Deletion of the 5th Sakin letter (فعولن -> فعولُ، مفاعيلن -> مفاعلن)."""

    name_ar = "مقبوضة (القبض)"
    name_en = "Qabadh"
    description_ar = "حذف الخامس الساكن"
    affected_index = 4
    expected_bit = 0
    cost = 1


class Kaff(BaseSingleHazfZehaf):
    """Kaff (الكف): Deletion of the 7th Sakin letter (مفاعيلن -> مفاعيلُ، فاعلاتن -> فاعلاتُ)."""

    name_ar = "مكفوفة (الكف)"
    name_en = "Kaff"
    description_ar = "حذف السابع الساكن"
    affected_index = 6
    expected_bit = 0
    cost = 2


class Akal(BaseSingleHazfZehaf):
    """'Aql (العقل): Deletion of the 5th Mutaharrik letter (مفاعلتن -> مفاعتن / مفاعلن)."""

    name_ar = "معقولة (العقل)"
    name_en = "Aql"
    description_ar = "حذف الخامس المتحرك"
    affected_index = 4
    expected_bit = 1
    cost = 2


class Edmaar(BaseSingleTaskeenZehaf):
    """Idmar (الإضمار): Quiescence of the 2nd Mutaharrik (متفاعلن -> مُتْفاعلن / مستفعلن)."""

    name_ar = "مضمرة (الإضمار)"
    name_en = "Edmaar"
    description_ar = "تسكين الثاني المتحرك"
    affected_index = 1
    cost = 1


class Asab(BaseSingleTaskeenZehaf):
    """'Asb (العصب): Quiescence of the 5th Mutaharrik (مفاعلتن -> مُفَاعَلْتُنْ / مفاعيلن)."""

    name_ar = "معصوبة (العصب)"
    name_en = "Asab"
    description_ar = "تسكين الخامس المتحرك"
    affected_index = 4
    cost = 1


# ==========================================
# 2. Compound/Doubled Zihafat (الزحاف المزدوج - 4)
# ==========================================


class BaseDoubledZehaf(BaseEllahZehaf):
    """Base class for compound Zihafat combining two single modifications.

    Applies Taskeen (quieting) BEFORE Hazf (deletions in strictly descending index order),
    ensuring original indices remain valid regardless of relative position.
    """

    zehafs: ClassVar[tuple[type[BaseEllahZehaf], ...]] = ()
    kind = "doubled_zihaf"
    cost = 3

    def modify_tafeela(self) -> None:
        taskeen = [z for z in self.zehafs if issubclass(z, BaseSingleTaskeenZehaf)]
        hazf = [z for z in self.zehafs if issubclass(z, BaseSingleHazfZehaf)]

        # 1. Taskeen first (indices are unshifted)
        for t_cls in taskeen:
            self.tafeela = t_cls(self.tafeela).modified_tafeela

        # 2. Hazf from highest index to lowest so earlier indices never shift
        for h_cls in sorted(hazf, key=lambda cls: cls.affected_index, reverse=True):
            self.tafeela = h_cls(self.tafeela).modified_tafeela


class Khabal(BaseDoubledZehaf):
    """Khabal (الخبل): Khabn + Tayy (حذف الثاني والرابع الساكنين)."""

    name_ar = "مخبولة (الخبل)"
    name_en = "Khabal"
    description_ar = "اجتماع الخبن والطي (حذف الثاني والرابع الساكنين)"
    zehafs = (Khaban, Tay)
    cost = 3


class Khazal(BaseDoubledZehaf):
    """Khazal (الخزل): Idmar + Tayy (تسكين الثاني وحذف الرابع الساكن)."""

    name_ar = "مخزولة (الخزل)"
    name_en = "Khazal"
    description_ar = "اجتماع الإضمار والطي (تسكين الثاني وحذف الرابع)"
    zehafs = (Edmaar, Tay)
    cost = 3


class Shakal(BaseDoubledZehaf):
    """Shakal (الشكل): Khabn + Kaff (حذف الثاني والسابع الساكنين)."""

    name_ar = "مشكولة (الشكل)"
    name_en = "Shakal"
    description_ar = "اجتماع الخبن والكف (حذف الثاني والسابع الساكنين)"
    zehafs = (Khaban, Kaff)
    cost = 3


class Nakas(BaseDoubledZehaf):
    """Naqs (النقص): 'Asb + Kaff (تسكين الخامس وحذف السابع الساكن)."""

    name_ar = "منقوصة (النقص)"
    name_en = "Nakas"
    description_ar = "اجتماع العصب والكف (تسكين الخامس وحذف السابع)"
    zehafs = (Asab, Kaff)
    cost = 3


# ==========================================
# 3. Ma Yajri Majra al-Illah (التشعيث والخرم)
# ==========================================


class Tasheeth(BaseSingleHazfZehaf):
    """Tasheeth (التشعيث): Deletion of the 1st letter of Watad Majmu' (فاعلاتن -> فالاتن / مفعولن)."""

    name_ar = "مشعثة (التشعيث)"
    name_en = "Tasheeth"
    description_ar = "حذف أول الوتد المجموع"
    kind = "ma_yajri_majra_al_illah"
    affected_index = 2
    expected_bit = 1
    cost = 1
    is_illah = True


class Thalm(BaseSingleHazfZehaf):
    """Thalm (الثلم): Kharm of Fawlon — deletion of 1st letter of Watad Majmu' at verse start."""

    name_ar = "أثلم (الثلم)"
    name_en = "Thalm"
    description_ar = "حذف أول الوتد المجموع في أول البيت (الخرم)"
    kind = "kharm"
    affected_index = 0
    expected_bit = 1
    cost = 2
    is_illah = False


class Tharm(BaseDoubledZehaf):
    """Tharm (الثرم): Kharm + Qabdh on Fawlon at verse start (فعولن -> فَعْلُ)."""

    name_ar = "أثرم (الثرم)"
    name_en = "Tharm"
    description_ar = "اجتماع الثلم والقبض في أول البيت"
    kind = "kharm"
    zehafs = (Thalm, Qabadh)
    cost = 3
    is_illah = False


# ==========================================
# 4. 'Ilal by Addition (علل الزيادة - 3 + compounds)
# ==========================================


class Tarfeel(BaseEllahZehaf):
    """Tarfeel (الترفيل): Addition of a Sabab Khafif (10) after a Watad Majmu' (110)."""

    name_ar = "مرفلة (الترفيل)"
    name_en = "Tarfeel"
    description_ar = "زيادة سبب خفيف على ما آخره وتد مجموع"
    kind = "illah_ziyada"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 3 or pat[-3:] != (1, 1, 0) or self.tafeela.ending_unit != "watad_majmu":
            raise AssertionError(
                f"Tarfeel requires a foot ending in Watad Majmu' (110), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        self.tafeela = self.tafeela.with_appended((1, 0), ending_unit="sabab_khafif")


class Tatheel(BaseEllahZehaf):
    """Tatheel (التذييل): Addition of a Sakin (0) after a Watad Majmu' (110)."""

    name_ar = "مذيلة (التذييل)"
    name_en = "Tatheel"
    description_ar = "زيادة حرف ساكن على ما آخره وتد مجموع"
    kind = "illah_ziyada"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 3 or pat[-3:] != (1, 1, 0) or self.tafeela.ending_unit != "watad_majmu":
            raise AssertionError(
                f"Tatheel requires a foot ending in Watad Majmu' (110), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        self.tafeela = self.tafeela.with_appended((0,), ending_unit="other")


class Tasbeegh(BaseEllahZehaf):
    """Tasbeegh (التسبيغ): Addition of a Sakin (0) after a Sabab Khafif (10)."""

    name_ar = "مسبغة (التسبيغ)"
    name_en = "Tasbeegh"
    description_ar = "زيادة حرف ساكن على ما آخره سبب خفيف"
    kind = "illah_ziyada"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 2 or pat[-2:] != (1, 0) or self.tafeela.ending_unit != "sabab_khafif":
            raise AssertionError(
                f"Tasbeegh requires a foot ending in Sabab Khafif (10), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        self.tafeela = self.tafeela.with_appended((0,), ending_unit="other")


class TatheelAndEdmaar(BaseEllahZehaf):
    """Tatheel + Idmar (التذييل والإضمار): متفاعلن -> مُتْفاعلانْ (10101100)."""

    name_ar = "مذيلة مضمرة"
    name_en = "Tatheel and Edmaar"
    description_ar = "اجتماع التذييل والإضمار"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Edmaar(self.tafeela).modified_tafeela
        self.tafeela = Tatheel(self.tafeela).modified_tafeela


class TatheelAndKhaban(BaseEllahZehaf):
    """Tatheel + Khabn (التذييل والخبن): فاعلن -> فَعِلَانْ (11100)، مستفعلن -> مُتَفْعِلَانْ (1101100)."""

    name_ar = "مذيلة مخبونة"
    name_en = "Tatheel and Khaban"
    description_ar = "اجتماع التذييل والخبن"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Khaban(self.tafeela).modified_tafeela
        self.tafeela = Tatheel(self.tafeela).modified_tafeela


class TatheelAndTay(BaseEllahZehaf):
    """Tatheel + Tayy (التذييل والطي): مستفعلن -> مُفْتَعِلَانْ (1011100)."""

    name_ar = "مذيلة مطوية"
    name_en = "Tatheel and Tay"
    description_ar = "اجتماع التذييل والطي"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Tay(self.tafeela).modified_tafeela
        self.tafeela = Tatheel(self.tafeela).modified_tafeela


class TarfeelAndEdmaar(BaseEllahZehaf):
    """Tarfeel + Idmar (الترفيل والإضمار): متفاعلن -> مُتْفاعلاتن (101011010)."""

    name_ar = "مرفلة مضمرة"
    name_en = "Tarfeel and Edmaar"
    description_ar = "اجتماع الترفيل والإضمار"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Edmaar(self.tafeela).modified_tafeela
        self.tafeela = Tarfeel(self.tafeela).modified_tafeela


class TarfeelAndKhaban(BaseEllahZehaf):
    """Tarfeel + Khabn (الترفيل والخبن): فاعلن -> فَعِلَاتُنْ (111010)."""

    name_ar = "مرفلة مخبونة"
    name_en = "Tarfeel and Khaban"
    description_ar = "اجتماع الترفيل والخبن"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Khaban(self.tafeela).modified_tafeela
        self.tafeela = Tarfeel(self.tafeela).modified_tafeela


class TasbeeghAndKhaban(BaseEllahZehaf):
    """Tasbeegh + Khabn (التسبيغ والخبن): فاعلاتن -> فَعِلَاتَانْ (1110100)."""

    name_ar = "مسبغة مخبونة"
    name_en = "Tasbeegh and Khaban"
    description_ar = "اجتماع التسبيغ والخبن"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Khaban(self.tafeela).modified_tafeela
        self.tafeela = Tasbeegh(self.tafeela).modified_tafeela


# ==========================================
# 5. 'Ilal by Deletion (علل النقص - 9 + compounds)
# ==========================================


class Hadhf(BaseEllahZehaf):
    """Hadhf (الحذف): Removal of the final Sabab Khafif (10) from the foot."""

    name_ar = "محذوفة (الحذف)"
    name_en = "Hadhf"
    description_ar = "إسقاط السبب الخفيف من آخر التفعيلة"
    kind = "illah_naqs"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 2 or pat[-2:] != (1, 0) or self.tafeela.ending_unit != "sabab_khafif":
            raise AssertionError(
                f"Hadhf requires a foot ending in Sabab Khafif (10), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        remaining = pat[:-2]
        # After dropping the final Sabab Khafif:
        # - فعولن (11010) -> فعو (110, watad_majmu)
        # - فاعلاتن (1011010) -> فاعلا (10110, watad_majmu)
        # - مفاعيلن (1101010) -> مفاعي (11010, sabab_khafif)
        # - مفاعلتن (1101110) -> مفاعلَ (11011, other/sabab_thaqil)
        if len(remaining) >= 3 and remaining[-3:] == (1, 1, 0):
            next_unit = "watad_majmu"
        elif len(remaining) >= 2 and remaining[-2:] == (1, 0):
            next_unit = "sabab_khafif"
        else:
            next_unit = "other"
        self.tafeela = self.tafeela.with_pattern(remaining, ending_unit=next_unit)


class HadhfAndKhaban(BaseEllahZehaf):
    """Hadhf + Khabn (الحذف والخبن): فاعلاتن -> فَعِلُنْ (1110)."""

    name_ar = "محذوفة مخبونة"
    name_en = "Hadhf and Khaban"
    description_ar = "اجتماع الحذف والخبن"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Hadhf(self.tafeela).modified_tafeela
        self.tafeela = Khaban(self.tafeela).modified_tafeela


class Qataf(BaseEllahZehaf):
    """Qataf (القطف): Hadhf of final Sabab Khafif + 'Asb (مفاعلتن -> مفاعلْ / فعولن 11010)."""

    name_ar = "مقطوفة (القطف)"
    name_en = "Qataf"
    description_ar = "حذف السبب الخفيف وتسكين ما قبله في مفاعلتن"
    kind = "illah_naqs"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Hadhf(self.tafeela).modified_tafeela
        self.tafeela = Asab(self.tafeela).modified_tafeela


class Qataa(BaseEllahZehaf):
    """Qat' (القطع): Removal of the Sakin of Watad Majmu' and quiescence of the preceding letter."""

    name_ar = "مقطوعة (القطع)"
    name_en = "Qataa"
    description_ar = "حذف ساكن الوتد المجموع وتسكين ما قبله"
    kind = "illah_naqs"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 3 or pat[-3:] != (1, 1, 0) or self.tafeela.ending_unit != "watad_majmu":
            raise AssertionError(
                f"Qataa requires a foot ending in Watad Majmu' (110), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        new_pat = pat[:-2] + (0,)
        self.tafeela = self.tafeela.with_pattern(new_pat, ending_unit="sabab_khafif")


class KhabanAndQataa(BaseEllahZehaf):
    """Qat' + Khabn (القطع والخبن): مستفعلن -> مُتَفْعِلْ / فعولن (11010)."""

    name_ar = "مقطوعة مخبونة"
    name_en = "Khaban and Qataa"
    description_ar = "اجتماع القطع والخبن"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Qataa(self.tafeela).modified_tafeela
        self.tafeela = Khaban(self.tafeela).modified_tafeela


class QataaAndEdmaar(BaseEllahZehaf):
    """Qat' + Idmar (القطع والإضمار): متفاعلن -> مُتْفَاعِلْ / مفعولن (101010)."""

    name_ar = "مقطوعة مضمرة"
    name_en = "Qataa and Edmaar"
    description_ar = "اجتماع القطع والإضمار"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Qataa(self.tafeela).modified_tafeela
        self.tafeela = Edmaar(self.tafeela).modified_tafeela


class Qasar(BaseEllahZehaf):
    """Qasr (القصر): Removal of the Sakin of Sabab Khafif and quiescence of its preceding letter."""

    name_ar = "مقصورة (القصر)"
    name_en = "Qasar"
    description_ar = "حذف ساكن السبب الخفيف وتسكين متحركه"
    kind = "illah_naqs"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 2 or pat[-2:] != (1, 0) or self.tafeela.ending_unit != "sabab_khafif":
            raise AssertionError(
                f"Qasar requires a foot ending in Sabab Khafif (10), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        new_pat = pat[:-2] + (0,)
        self.tafeela = self.tafeela.with_pattern(new_pat, ending_unit="other")


class KhabanAndQasar(BaseEllahZehaf):
    """Qasr + Khabn (القصر والخبن): فاعلاتن -> فَعِلَاتْ (11100)، مستفعِ لن -> مُتَفْعِ لْ / فعولن (11010)."""

    name_ar = "مقصورة مخبونة"
    name_en = "Khaban and Qasar"
    description_ar = "اجتماع القصر والخبن"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Qasar(self.tafeela).modified_tafeela
        self.tafeela = Khaban(self.tafeela).modified_tafeela


class Batr(BaseEllahZehaf):
    """Batr (البتر): Hadhf + Qat' (فعولن -> فَعْ 10، فاعلاتن -> فَعْلُنْ 1010)."""

    name_ar = "أبتر (البتر)"
    name_en = "Batr"
    description_ar = "اجتماع الحذف والقطع"
    kind = "illah_naqs"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Hadhf(self.tafeela).modified_tafeela
        self.tafeela = Qataa(self.tafeela).modified_tafeela


class Hathath(BaseEllahZehaf):
    """Hathath (الحذذ): Removal of the entire Watad Majmu' (110) from the end of Mutafaelon."""

    name_ar = "حذاء (الحذذ)"
    name_en = "Hathath"
    description_ar = "حذف الوتد المجموع كاملاً من آخر التفعيلة"
    kind = "illah_naqs"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 3 or pat[-3:] != (1, 1, 0) or self.tafeela.ending_unit != "watad_majmu":
            raise AssertionError(
                f"Hathath requires a foot ending in Watad Majmu' (110), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        self.tafeela = self.tafeela.with_pattern(pat[:-3], ending_unit="other")


class HathathAndEdmaar(BaseEllahZehaf):
    """Hathath + Idmar (الحذذ والإضمار): متفاعلن -> فَعْلُنْ (1010)."""

    name_ar = "حذاء مضمرة"
    name_en = "Hathath and Edmaar"
    description_ar = "اجتماع الحذذ والإضمار"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Hathath(self.tafeela).modified_tafeela
        self.tafeela = Edmaar(self.tafeela).modified_tafeela


class Salam(BaseEllahZehaf):
    """Salam (الصلم): Removal of the entire Watad Mafruq (101) from the end of Mafoolato."""

    name_ar = "أصلم (الصلم)"
    name_en = "Salam"
    description_ar = "حذف الوتد المفروق كاملاً من آخر التفعيلة"
    kind = "illah_naqs"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 3 or pat[-3:] != (1, 0, 1) or self.tafeela.ending_unit != "watad_mafruq":
            raise AssertionError(
                f"Salam requires a foot ending in Watad Mafruq (101), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        self.tafeela = self.tafeela.with_pattern(pat[:-3], ending_unit="sabab_khafif")


class Kasf(BaseEllahZehaf):
    """Kasf / Kashf (الكسف / الكشف): Removal of the 7th Mutaharrik of Watad Mafruq (مفعولاتُ -> مفعولن 101010)."""

    name_ar = "مكسوفة (الكسف)"
    name_en = "Kasf"
    description_ar = "حذف السابع المتحرك من الوتد المفروق"
    kind = "illah_naqs"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 3 or pat[-3:] != (1, 0, 1) or self.tafeela.ending_unit != "watad_mafruq":
            raise AssertionError(
                f"Kasf requires a foot ending in Watad Mafruq (101), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        self.tafeela = self.tafeela.with_pattern(pat[:-1], ending_unit="sabab_khafif")


class Waqf(BaseEllahZehaf):
    """Waqf (الوقف): Quiescence of the 7th Mutaharrik of Watad Mafruq (مفعولاتُ -> مفعولاتْ 1010100)."""

    name_ar = "موقوفة (الوقف)"
    name_en = "Waqf"
    description_ar = "تسكين السابع المتحرك في الوتد المفروق"
    kind = "illah_naqs"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        pat = self.tafeela.pattern
        if len(pat) < 3 or pat[-3:] != (1, 0, 1) or self.tafeela.ending_unit != "watad_mafruq":
            raise AssertionError(
                f"Waqf requires a foot ending in Watad Mafruq (101), got "
                f"{self.tafeela.name} ({self.tafeela.pattern_str}, {self.tafeela.ending_unit})"
            )
        self.tafeela = self.tafeela.with_edited(len(pat) - 1, 0, ending_unit="other")


class WaqfAndTay(BaseEllahZehaf):
    """Waqf + Tayy (الوقف والطي): مفعولاتُ -> مَفْعُلَاتْ / فاعلانْ (101100)."""

    name_ar = "موقوفة مطوية"
    name_en = "Waqf and Tay"
    description_ar = "اجتماع الوقف والطي في مفعولات"
    kind = "illah_compound"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Tay(self.tafeela).modified_tafeela
        self.tafeela = Waqf(self.tafeela).modified_tafeela


class TayAndKasf(BaseEllahZehaf):
    """Tayy + Kasf (الطي والكسف): مفعولاتُ -> مفعُلا / فاعلن (10110) in Al-Saree."""

    name_ar = "مطوية مكسوفة"
    name_en = "Tay and Kasf"
    description_ar = "اجتماع الطي والكسف في مفعولات"
    kind = "illah_compound"
    cost = 0
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Tay(self.tafeela).modified_tafeela
        self.tafeela = Kasf(self.tafeela).modified_tafeela


class KhabalAndKasf(BaseEllahZehaf):
    """Khabal + Kasf (الخبل والكسف): مفعولاتُ -> معُلا / فَعِلُنْ (1110) in Al-Saree."""

    name_ar = "مخبولة مكسوفة"
    name_en = "Khabal and Kasf"
    description_ar = "اجتماع الخبل والكسف في مفعولات"
    kind = "illah_compound"
    cost = 1
    is_illah = True

    def modify_tafeela(self) -> None:
        self.tafeela = Khabal(self.tafeela).modified_tafeela
        self.tafeela = Kasf(self.tafeela).modified_tafeela

# Modifications: Zihafs and 'Ilal (الزحافات والعلل)

In classical Arabic prosody, the 10 base feet (*Taf'ilat*) serve as ideal templates. Real verses apply well-defined phonetic variations strictly classified into **Zihafat (*الزحافات*)** and **'Ilal (*العلل*)**.

!!! note "Zihaf vs. 'Ilah at a Glance"
    - **Zihaf (`الزحاف`)**: Affects only the **2nd letter of a Sabab** (never an *Awtad* peg); occurs in *Hashw* (and permitted endings); **non-binding (*غير لازم*)** across verses (except under *المراقبة*).
    - **'Ilah (`العلة`)**: Structural addition or deletion at the **ending** (*Arudh* and *Dharb* only, except *العلل الجارية مجرى الزحاف*); **binding (*لازم*)** throughout the poem once adopted in verse 1.

In the tables below, syllabic bit chips highlight <span class="bits-mono"><span class="bit-1">1</span></span> (*mutaharrik*), <span class="bits-mono"><span class="bit-0">0</span></span> (*sakin*), and <span class="bits-mono"><span class="bit-del">0</span></span> (deleted/modified beat).

---

## Complete Farahidian Reference Tables

=== "Single Zihafs (8)"

    | Arabic | English (`pyarud` Key) | Rule (1-indexed) | Visual Binary Change | Canonical Example |
    | :--- | :--- | :--- | :--- | :--- |
    | **الإِضْمَار** | **Idmar** (`Edmaar`) | Quiesce 2nd Mutaharrik | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-del">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُتَفَاعِلُنْ → مُتْفَاعِلُنْ</span> |
    | **الْخَبْن** | **Khaban** (`Khaban`) | Delete 2nd Sakin | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-del">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُسْتَفْعِلُنْ → مَفَاعِلُنْ</span> · <span class="arabic-inline" dir="rtl">فَاعِلُنْ → فَعِلُنْ</span> |
    | **الْوَقْص** | **Waqas** (`Waqas`) | Delete 2nd Mutaharrik | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-del">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُتَفَاعِلُنْ → مَفَاعِلُنْ</span> |
    | **الطَّي** | **Tay** (`Tay`) | Delete 4th Sakin | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-del">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُسْتَفْعِلُنْ → مُفْتَعِلُنْ</span> |
    | **الْعَصْب** | **Asab** (`Asab`) | Quiesce 5th Mutaharrik | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-del">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُفَاعَلَتُنْ → مَفَاعِيلُنْ</span> |
    | **الْقَبْض** | **Qabadh** (`Qabadh`) | Delete 5th Sakin | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span></span> | <span class="arabic-inline" dir="rtl">فَعُولُنْ → فَعُولُ</span> · <span class="arabic-inline" dir="rtl">مَفَاعِيلُنْ → مَفَاعِلُنْ</span> |
    | **الْعَقْل** | **Akal** (`Akal`) | Delete 5th Mutaharrik | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-del">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُفَاعَلَتُنْ → مَفَاعَتُنْ</span> |
    | **الْكَف** | **Kaff** (`Kaff`) | Delete 7th Sakin | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span></span> | <span class="arabic-inline" dir="rtl">فَاعِلَاتُنْ → فَاعِلَاتُ</span> |

=== "Double Zihafs (4)"

    | Arabic | English (`pyarud` Key) | Combination | Visual Binary Change | Canonical Example |
    | :--- | :--- | :--- | :--- | :--- |
    | **الْخَبْل** | **Khabal** (`Khabal`) | `Khaban` + `Tay` (drop 2nd & 4th Sakin) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-del">0</span><span class="bit-1">1</span><span class="bit-del">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُسْتَفْعِلُنْ → فَعَلَتُنْ</span> |
    | **الْخَزْل** | **Khazal** (`Khazal`) | `Edmaar` + `Tay` (quiesce 2nd, drop 4th) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-del">1</span><span class="bit-1">1</span><span class="bit-del">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُتَفَاعِلُنْ → مُتْفَعِلُنْ</span> |
    | **الشَّكْل** | **Shakal** (`Shakal`) | `Khaban` + `Kaff` (drop 2nd & 7th Sakin) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-del">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span></span> | <span class="arabic-inline" dir="rtl">فَاعِلَاتُنْ → فَعِلَاتُ</span> |
    | **النَّقْص** | **Nakas** (`Nakas`) | `Asab` + `Kaff` (quiesce 5th, drop 7th) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-del">1</span><span class="bit-1">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span></span> | <span class="arabic-inline" dir="rtl">مُفَاعَلَتُنْ → مَفَاعِيلُ</span> |

=== "'Ilal of Addition (3)"

    Applied exclusively to *Majzoo* meter cadences (*علل الزيادة*):

    | Arabic | English (`pyarud` Key) | Definition | Visual Binary Change | Canonical Example |
    | :--- | :--- | :--- | :--- | :--- |
    | **التَّرْفِيل** | **Tarfeel** (`Tarfeel`) | Append Sabab Khafif (`+10`) to ending Watad Majmu' | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُتَفَاعِلُنْ → مُتَفَاعِلَاتُنْ</span> · <span class="arabic-inline" dir="rtl">فَاعِلُنْ → فَاعِلَاتُنْ</span> |
    | **التَّذْيِيل** | **Tatheel** (`Tatheel`) | Append Sakin (`+0`) to ending Watad Majmu' | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُسْتَفْعِلُنْ → مُسْتَفْعِلَانْ</span> · <span class="arabic-inline" dir="rtl">مُتَفَاعِلُنْ → مُتَفَاعِلَانْ</span> |
    | **التَّسْبِيغ** | **Tasbeegh** (`Tasbeegh`) | Append Sakin (`+0`) to ending Sabab Khafif | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">فَاعِلَاتُنْ → فَاعِلَاتَانْ</span> |

=== "'Ilal of Deletion (9)"

    Structural shortening rules (*علل النقص*):

    | Arabic | English (`pyarud` Key) | Definition | Visual Binary Change | Canonical Example |
    | :--- | :--- | :--- | :--- | :--- |
    | **الْحَذْف** | **Hadhf** (`Hadhf`) | Drop final Sabab Khafif (`-10`) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-del">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">فَعُولُنْ → فَعَلْ</span> · <span class="arabic-inline" dir="rtl">فَاعِلَاتُنْ → فَاعِلُنْ</span> |
    | **الْقَطْف** | **Qataf** (`Qataf`) | `Hadhf` + `Asab` on `مُفَاعَلَتُنْ` | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-del">1</span><span class="bit-del">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُفَاعَلَتُنْ → فَعُولُنْ</span> |
    | **الْقَطْع** | **Qataa** (`Qataa`) | Drop Watad Majmu' Sakin & quiesce predecessor (`110 → 10`) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-del">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُسْتَفْعِلُنْ → مَفْعُولُنْ</span> · <span class="arabic-inline" dir="rtl">فَاعِلُنْ → فَعْلُنْ</span> |
    | **الْبَتْر** | **Batr** (`Batr`) | `Hadhf` + `Qataa` | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-del">1</span><span class="bit-del">0</span><span class="bit-del">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">فَعُولُنْ → فَعْ</span> · <span class="arabic-inline" dir="rtl">فَاعِلَاتُنْ → فَعْلُنْ</span> |
    | **الْقَصْر** | **Qasar** (`Qasar`) | Drop final Sabab Sakin & quiesce mover (`10 → 0`) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-del">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">فَعُولُنْ → فَعُولْ</span> · <span class="arabic-inline" dir="rtl">فَاعِلَاتُنْ → فَاعِلَاتْ</span> |
    | **الْحَذَذ** | **Hathath** (`Hathath`) | Drop final Watad Majmu' (`-110`) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-del">1</span><span class="bit-del">1</span><span class="bit-del">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مُتَفَاعِلُنْ → فَعِلُنْ</span> |
    | **الصَّلْم** | **Salam** (`Salam`) | Drop final Watad Mafruq (`-101`) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-del">1</span><span class="bit-del">0</span><span class="bit-del">1</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مَفْعُولَاتُ → فَعْلُنْ</span> |
    | **الْكَسْف** | **Kasf** (`Kasf`) | Drop 7th Mutaharrik of Watad Mafruq (`101 → 10`) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-del">1</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مَفْعُولَاتُ → مَفْعُولُنْ</span> |
    | **الْوَقْف** | **Waqf** (`Waqf`) | Quiesce 7th Mutaharrik of Watad Mafruq (`101 → 100`) | <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-del">1</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-0">0</span></span> | <span class="arabic-inline" dir="rtl">مَفْعُولَاتُ → مَفْعُولَاتْ</span> |

=== "Compound 'Ilal & Kharm"

    **Quasi-'Ilal Running as Zihaf (*العلل الجارية مجرى الزحاف*)**:

    - **التشعيث (`Tasheeth`)**: Drops the 1st moving letter of the medial Watad Majmu' in `فَاعِلَاتُنْ` (<span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-del">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → <span class="bits-mono"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>, `مَفْعُولُنْ`), occurring optionally in *Al-Khafeef* and *Al-Mujtath* Darbs.
    - **الخرم (`Thalm` & `Tharm`)**: Drops the opening Mutaharrik of a verse-initial `فَعُولُنْ` (<span class="bits-mono"><span class="bit-del">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span> → `1010` *Thalm*, or with Qabadh `101` *Tharm*), permitted only at foot 1 of the Sadr in *Al-Taweel* and *Al-Mutakareb*.

    **Compound 'Ilah + Zihaf Endings Supported in `pyarud`**:

    | Compound Key | Transformation | Compound Key | Transformation |
    | :--- | :--- | :--- | :--- |
    | `HadhfAndKhaban` | `فاعلاتن` → `فَعِلُنْ` (`1110`) | `TatheelAndTay` | `مستفعلن` → `مُفْتَعِلَانْ` (`1011100`) |
    | `KhabanAndQasar` | `فاعلاتن` → `فَعِلَاتْ` (`11100`), `مستفعِ لن` → `فَعُولُنْ` (`11010`) | `TarfeelAndKhaban` | `فاعلن` → `فَعِلَاتُنْ` (`111010`) |
    | `KhabanAndQataa` | `مستفعلن` → `فَعُولُنْ` (`11010`) | `TarfeelAndEdmaar` | `متفاعلن` → `مُتْفَاعِلَاتُنْ` (`101011010`) |
    | `QataaAndEdmaar` | `متفاعلن` → `مُتْفَاعِلْ` (`101010`) | `TasbeeghAndKhaban` | `فاعلاتن` → `فَعِلَاتَانْ` (`1110100`) |
    | `HathathAndEdmaar` | `متفاعلن` → `فَعْلُنْ` (`1010`) | `TayAndKasf` | `مفعولاتُ` → `فَاعِلُنْ` (`10110`) |
    | `TatheelAndKhaban` | `مستفعلن` → `مُتَفْعِلَانْ` (`1101100`), `فاعلن` → `فَعِلَانْ` (`11100`) | `KhabalAndKasf` | `مفعولاتُ` → `فَعِلُنْ` (`1110`) |
    | `TatheelAndEdmaar` | `متفاعلن` → `مُتْفَاعِلَانْ` (`10101100`) | `WaqfAndTay` | `مفعولاتُ` → `فَاعِلَانْ` (`101100`) |

---

## How PyArud Enforces Modifications

Each foot (`Tafeela` / `TafeelaSpec`) declares its exact permitted Hashw Zihafs (`ProsodicRule`), while each meter (`Bahr` / `MeterSpec`) enforces per-slot Hashw restrictions, cross-foot constraints (*المراقبة* & *المعاقبة*), and exact **Arudh ↔ Dharb** pairings (plus *Tasri'*).

For example, `Mustafelon` (<span class="arabic-inline" dir="rtl">مُسْتَفْعِلُنْ</span>) permits four forms in Hashw while restricting `Qataa` strictly to Arudh/Dharb cadences:

<div class="foot-strip" dir="rtl">
  <div class="foot-chip foot-chip--salim">
    <span class="foot-ar">مُسْتَفْعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">Salim · سالمة (Hashw)</span>
  </div>
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">مَفَاعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">Khaban · الخبن (Hashw)</span>
  </div>
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">مُفْتَعِلُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">Tay · الطي (Hashw)</span>
  </div>
  <div class="foot-chip foot-chip--zihaf">
    <span class="foot-ar">فَعَلَتُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">Khabal · الخبل (Hashw)</span>
  </div>
  <div class="foot-chip foot-chip--illah">
    <span class="foot-ar">مَفْعُولُنْ</span>
    <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
    <span class="foot-meta">Qataa · القطع (Cadence Only)</span>
  </div>
</div>

When a verse matches, every `FootAnalysis` records both `base_tafeela` and `actual_tafeela` along with exact Arabic and English rule names (`zihaf_name_ar`, `zihaf_name_en`). You can also query rules interactively from the terminal via `pyarud zihafs --tafeela مستفعلن`.

# Classical Arabic Meters, Taf'ilat, Zihafs & 'Ilal Reference

Authoritative Farahidian reference aligned 1-to-1 with `pyarud` keys, binary patterns (`1` = *mutaharrik* / متحرك, `0` = *sakin* / ساكن; classical `/` and `0`), and engine constraints.

---

## 1. The 10 Basic Taf'ilat (التفعيلات العشر)

> Note the two prosodically distinct pairs that share a raw bitstring but have different internal *watad* boundaries — and therefore different legal *zihafat*:
> - **`فاعلاتن`** (`10|110|10`, *sabab + watad majmu' + sabab*) allows `Khaban`, `Kaff`, `Shakal`.
> - **`فاع لاتن`** (`101|10|10`, *watad mafruq + 2 sababs*, used in `mudhare`) allows ONLY `Kaff` (no `Khaban`!).
> - **`مستفعلن`** (`10|10|110`, *2 sababs + watad majmu'*) allows `Khaban`, `Tay`, `Khabal`.
> - **`مستفع لن`** (`10|101|10`, *sabab + watad mafruq + sabab*, used in `khafeef`, `mujtath`) allows `Khaban`, `Kaff`, `Shakal` (NEVER `Tay`!).

| Arabic | `pyarud` Key | Binary (`1`/`0`) | Classical (`/0`) | Constituents | Allowed Hashw Zihafs |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **فعولن** | `fawlon` | `11010` | `//0/0` | وتد مجموع + سبب خفيف | `Qabadh` (and `Thalm`/`Tharm` at verse start) |
| **فاعلن** | `faelon` | `10110` | `/0//0` | سبب خفيف + وتد مجموع | `Khaban` |
| **مفاعيلن** | `mafaeelon` | `1101010` | `//0/0/0` | وتد مجموع + سببان خفيفان | `Qabadh`, `Kaff` |
| **مستفعلن** | `mustafelon` | `1010110` | `/0/0//0` | سببان خفيفان + وتد مجموع | `Khaban`, `Tay`, `Khabal` |
| **فاعلاتن** | `faelaton` | `1011010` | `/0//0/0` | سبب خفيف + وتد مجموع + سبب خفيف | `Khaban`, `Kaff`, `Shakal` |
| **متفاعلن** | `mutafaelon` | `1110110` | `///0//0` | فاصلة صغرى + وتد مجموع | `Edmaar`, `Waqas`, `Khazal` |
| **مفاعلتن** | `mafaelaton` | `1101110` | `//0///0` | وتد مجموع + فاصلة صغرى | `Asab`, `Akal`, `Nakas` |
| **مفعولاتُ** | `mafoolato` | `1010101` | `/0/0/0/` | سببان خفيفان + وتد مفروق | `Khaban`, `Tay`, `Khabal` |
| **مستفع لن** | `mustafe_lon` | `1010110` | `/0/0//0` | سبب خفيف + وتد مفروق + سبب خفيف | `Khaban`, `Kaff`, `Shakal` |
| **فاع لاتن** | `fae_laton` | `1011010` | `/0//0/0` | وتد مفروق + سببان خفيفان | `Kaff` |

---

## 2. The 16 Classical Meters (29 Sub-Meters in `pyarud`)

Use the exact `meter_key` with `pyarud scan --meter <key>` or `pyarud meters --show <key>`.
In Arudh → Dharb pairings below, `Salim` denotes `NoZehafNorEllah`.

| `meter_key` | Variation (`bahr_type`) | Arabic Name | Hemistich Feet (per Shatr) | Valid Arudh → Dharb Pairings |
| :--- | :--- | :--- | :--- | :--- |
| `taweel` | `tam` | بحر الطويل | فعولن مفاعيلن فعولن مفاعيلن | `Qabadh` → `[Salim, Qabadh, Hadhf]` *(Tasri': Salim/Salim, Hadhf/Hadhf)* |
| `madeed` | `majzoo` | بحر المديد | فاعلاتن فاعلن فاعلاتن | `Salim/Khaban` → `[Salim, Khaban]`; `Hadhf` → `[Qasar, Hadhf, Batr]`; `HadhfAndKhaban` → `[HadhfAndKhaban, Batr]` |
| `baseet` | `tam` | بحر البسيط | مستفعلن فاعلن مستفعلن فاعلن | `Khaban` → `[Khaban, Qataa]` *(Tasri': Salim/Salim, Qataa/Qataa)* |
| `baseet` | `majzoo` | مجزوء البسيط | مستفعلن فاعلن مستفعلن | `Salim/Khaban/Tay` → `[Salim, Khaban, Tay, Tatheel(+Khaban/Tay), Qataa, KhabanAndQataa]`; `Qataa` → `[Qataa]` |
| `baseet` | `mukhalla` | مخلع البسيط | مستفعلن فاعلن مستفعلن | `KhabanAndQataa` → `[KhabanAndQataa]` *(فعولن `11010`)* |
| `wafer` | `tam` | بحر الوافر | مفاعلتن مفاعلتن مفاعلتن | `Qataf` → `[Qataf]` *(فعولن `11010`; `Akal` excluded from Hashw)* |
| `wafer` | `majzoo` | مجزوء الوافر | مفاعلتن مفاعلتن | `Salim/Asab` → `[Salim, Asab]` |
| `kamel` | `tam` | بحر الكامل | متفاعلن متفاعلن متفاعلن | `Salim/Edmaar` → `[Salim, Edmaar, Qataa(+Edmaar), HathathAndEdmaar]`; `Hathath(+Edmaar)` → `[Hathath, HathathAndEdmaar]` |
| `kamel` | `majzoo` | مجزوء الكامل | متفاعلن متفاعلن | `Salim/Edmaar` → `[Salim, Edmaar, Qataa(+Edmaar), Tatheel(+Edmaar), Tarfeel(+Edmaar)]` |
| `hazaj` | `majzoo` | بحر الهزج | مفاعيلن مفاعيلن | `Salim/Kaff` → `[Salim, Hadhf]` *(Tasri': Hadhf/Hadhf)* |
| `rajaz` | `tam` | بحر الرجز | مستفعلن مستفعلن مستفعلن | `Salim/Khaban/Tay/Khabal` → `[Salim, Khaban, Tay, Khabal, Qataa, KhabanAndQataa]` |
| `rajaz` | `majzoo` | مجزوء الرجز | مستفعلن مستفعلن | `Salim/Khaban/Tay/Khabal` → `[Salim, Khaban, Tay, Khabal]` |
| `rajaz` | `mashtoor` | مشطور الرجز | مستفعلن مستفعلن مستفعلن *(1 shatr)* | Single-shatr: `Salim, Khaban, Tay, Khabal, Qataa, KhabanAndQataa, Tatheel(+Khaban/Tay)` |
| `rajaz` | `manhook` | منهوك الرجز | مستفعلن مستفعلن *(1 shatr)* | Single-shatr: `Salim, Khaban, Tay, Khabal, Qataa, KhabanAndQataa, Tatheel(+Khaban/Tay)` |
| `ramal` | `tam` | بحر الرمل | فاعلاتن فاعلاتن فاعلاتن | `Hadhf(+Khaban)` → `[Salim, Khaban, Qasar, KhabanAndQasar, Hadhf, HadhfAndKhaban]` |
| `ramal` | `majzoo` | مجزوء الرمل | فاعلاتن فاعلاتن | `Salim/Khaban` → `[Salim, Khaban, Tasbeegh(+Khaban), Hadhf(+Khaban)]` |
| `saree` | `tam` | بحر السريع | مستفعلن مستفعلن مفعولاتُ | `TayAndKasf` → `[WaqfAndTay, TayAndKasf, Salam]`; `KhabalAndKasf` → `[KhabalAndKasf, Salam]` |
| `saree` | `mashtoor` | مشطور السريع | مستفعلن مستفعلن مفعولاتُ *(1 shatr)* | Single-shatr: `Kasf` (`مفعولن`), `Waqf` (`مفعولانْ`) |
| `munsareh` | `tam` | بحر المنسرح | مستفعلن مفعولاتُ مستفعلن | `Salim/Tay/Khaban` → `[Tay, Qataa]` *(Hashw slot 1 forbids `Kasf`)* |
| `munsareh` | `manhook` | منهوك المنسرح | مستفعلن مفعولاتُ *(1 shatr)* | Single-shatr: `Kasf`, `Waqf` |
| `khafeef` | `tam` | بحر الخفيف | فاعلاتن مستفع لن فاعلاتن | `Salim/Khaban` → `[Salim, Khaban, Tasheeth, Hadhf, HadhfAndKhaban]`; `Hadhf(+Khaban)` → `[Hadhf, HadhfAndKhaban]` |
| `khafeef` | `majzoo` | مجزوء الخفيف | فاعلاتن مستفع لن | `Salim/Khaban` → `[Salim, Khaban, KhabanAndQasar]` |
| `mudhare` | `majzoo` | بحر المضارع | مفاعيلن فاع لاتن | `Salim` → `[Salim]` *(slot 0 enforces Muraqabah: `Qabadh` XOR `Kaff`)* |
| `muqtadheb` | `majzoo` | بحر المقتضب | مفعولاتُ مستفعلن | `Tay` → `[Tay]` *(slot 0 enforces Muraqabah: `Khaban` XOR `Tay`)* |
| `mujtath` | `majzoo` | بحر المجتث | مستفع لن فاعلاتن | `Salim/Khaban` → `[Salim, Khaban, Tasheeth]` |
| `mutakareb` | `tam` | بحر المتقارب | فعولن فعولن فعولن فعولن | `Salim/Qabadh/Hadhf` → `[Salim, Qasar, Hadhf, Batr]` |
| `mutakareb` | `majzoo` | مجزوء المتقارب | فعولن فعولن فعولن | `Hadhf` → `[Hadhf, Batr]` |
| `mutadarak` | `tam` | بحر المتدارك | فاعلن فاعلن فاعلن فاعلن | `Salim/Khaban/Qataa` → `[Salim, Khaban, Qataa]` *(Khabab / الخبب uses `Khaban` `1110` & `Qataa` `1010`)* |
| `mutadarak` | `majzoo` | مجزوء المتدارك | فاعلن فاعلن فاعلن | `Salim/Khaban/Qataa` → `[Salim, Khaban, Qataa, Tatheel(+Khaban), Tarfeel(+Khaban)]` |

---

## 3. Zihafat (الزحافات المفردة والمزدوجة)

Zihafs affect only the **second letter of a *sabab*** (positions 2, 4, 5, or 7; 1-indexed) and are non-binding in *Hashw* (except where *Muraqabah* applies).

### Single Zihafs (الزحاف المفرد)

| Key | Arabic | Transformation (1-indexed) | Example Base → Modified (Binary) |
| :--- | :--- | :--- | :--- |
| `Khaban` | الخبن | Delete 2nd sakin | `فاعلن` `10110` → `فَعِلن` `1110`; `مستفعلن` `1010110` → `مفاعلن` `110110`; `فاعلاتن` `1011010` → `فعلاتن` `111010` |
| `Waqas` | الوقص | Delete 2nd mutaharrik | `متفاعلن` `1110110` → `مفاعلن` `110110` |
| `Edmaar` | الإضمار | Quiesce 2nd mutaharrik (`1→0`) | `متفاعلن` `1110110` → `متْفاعلن` `1010110` |
| `Tay` | الطي | Delete 4th sakin | `مستفعلن` `1010110` → `مفتعلن` `101110`; `مفعولاتُ` `1010101` → `فاعلاتُ` `101101` |
| `Qabadh` | القبض | Delete 5th sakin | `فعولن` `11010` → `فعولُ` `1101`; `مفاعيلن` `1101010` → `مفاعلن` `110110` |
| `Akal` | العقل | Delete 5th mutaharrik | `مفاعلتن` `1101110` → `مفاعلن` `110110` |
| `Asab` | العصب | Quiesce 5th mutaharrik (`1→0`) | `مفاعلتن` `1101110` → `مفاعلْتن` `1101010` |
| `Kaff` | الكف | Delete 7th sakin | `مفاعيلن` `1101010` → `مفاعيلُ` `110101`; `فاعلاتن` `1011010` → `فاعلاتُ` `101101`; `مستفع لن` `1010110` → `مستفع لُ` `101011` |

### Double Zihafs (الزحاف المزدوج) & Kharm (الخرم)

| Key | Arabic | Composition | Example Base → Modified (Binary) |
| :--- | :--- | :--- | :--- |
| `Khabal` | الخبل | `Khaban` + `Tay` | `مستفعلن` `1010110` → `فعلتن` `11110`; `مفعولاتُ` `1010101` → `فعلاتُ` `11101` |
| `Khazal` | الخزل | `Edmaar` + `Tay` | `متفاعلن` `1110110` → `مفتعلن` `101110` |
| `Shakal` | الشكل | `Khaban` + `Kaff` | `فاعلاتن` `1011010` → `فعلاتُ` `11101`; `مستفع لن` `1010110` → `مفاعلُ` `11011` |
| `Nakas` | النقص | `Asab` + `Kaff` | `مفاعلتن` `1101110` → `مفاعلْتُ` `110101` |
| `Thalm` | الثلم | Delete 1st `1` of opening `فعولن` | `فعولن` `11010` → `فعلن` `1010` *(verse-initial slot 0 only)* |
| `Tharm` | الثرم | `Thalm` + `Qabadh` at verse start | `فعولن` `11010` → `فعلُ` `101` *(verse-initial slot 0 only)* |

---

## 4. 'Ilal (علل الزيادة والنقص وما يجري مجرى العلة)

'Ilal occur in **Arudh** (end of Sadr) and **Dharb** (end of Ajuz) and are binding across the poem.

### 'Ilal of Addition (علل الزيادة — Majzoo meters only)

| Key | Arabic | Rule | Example Base → Modified (Binary) |
| :--- | :--- | :--- | :--- |
| `Tarfeel` | الترفيل | Append sabab khafif (`+10`) to ending *watad majmu'* | `متفاعلن` `1110110` → `متفاعلاتن` `111011010`; `فاعلن` `10110` → `فاعلاتن` `1011010` |
| `Tatheel` | التذييل | Append sakin (`+0`) to ending *watad majmu'* | `متفاعلن` `1110110` → `متفاعلانْ` `11101100`; `مستفعلن` `1010110` → `مستفعلانْ` `10101100`; `فاعلن` `10110` → `فاعلانْ` `101100` |
| `Tasbeegh` | التسبيغ | Append sakin (`+0`) to ending *sabab khafif* | `فاعلاتن` `1011010` → `فاعلاتانْ` `10110100` |

### 'Ilal of Subtraction (علل النقص) & Quasi-'Ilal

| Key | Arabic | Rule | Example Base → Modified (Binary) |
| :--- | :--- | :--- | :--- |
| `Hadhf` | الحذف | Drop final *sabab khafif* (`-10`) | `فعولن` `11010` → `فَعَلْ` `110`; `مفاعيلن` `1101010` → `فعولن` `11010`; `فاعلاتن` `1011010` → `فاعلن` `10110` |
| `Qataf` | القطف | `Hadhf` + `Asab` in `مفاعلتن` | `مفاعلتن` `1101110` → `فعولن` `11010` |
| `Qataa` | القطع | Drop sakin of ending *watad majmu'* & quiesce preceding (`110→10`) | `فاعلن` `10110` → `فعْلن` `1010`; `مستفعلن` `1010110` → `مفعولن` `101010`; `متفاعلن` `1110110` → `فعلاتن` `111010` |
| `Batr` | البتر | `Hadhf` + `Qataa` | `فعولن` `11010` → `فَعْ` `10`; `فاعلاتن` `1011010` → `فعْلن` `1010` |
| `Qasar` | القصر | Drop sakin of ending *sabab khafif* & quiesce preceding (`10→0`) | `فعولن` `11010` → `فعولْ` `1100`; `فاعلاتن` `1011010` → `فاعلانْ` `101100`; `مستفع لن` `1010110` → `مستفعلْ` `101010` |
| `Hathath` | الحذذ | Drop final *watad majmu'* (`-110`) | `متفاعلن` `1110110` → `فَعِلن` `1110` |
| `Salam` | الصلم | Drop final *watad mafruq* (`-101`) | `مفعولاتُ` `1010101` → `فعْلن` `1010` |
| `Kasf` | الكسف | Drop 7th mutaharrik of *watad mafruq* (`-1`) | `مفعولاتُ` `1010101` → `مفعولن` `101010` |
| `Waqf` | الوقف | Quiesce 7th mutaharrik of *watad mafruq* (`1→0`) | `مفعولاتُ` `1010101` → `مفعولانْ` `1010100` |
| `Tasheeth` | التشعيث | Drop 1st `1` of medial *watad majmu'* (quasi-'illah in `khafeef`/`mujtath`) | `فاعلاتن` `1011010` → `مفعولن` `101010` |

Common compound endings in `pyarud`: `HadhfAndKhaban` (`فاعلاتن` → `فَعِلن` `1110`), `KhabanAndQataa` (`مستفعلن` → `فعولن` `11010`), `KhabanAndQasar` (`فاعلاتن` → `فعلانْ` `11100`; `مستفع لن` → `فعولن` `11010`), `QataaAndEdmaar` (`متفاعلن` → `مفعولن` `101010`), `HathathAndEdmaar` (`متفاعلن` → `فعْلن` `1010`), `TayAndKasf` (`مفعولاتُ` → `فاعلن` `10110`), `WaqfAndTay` (`مفعولاتُ` → `فاعلانْ` `101100`), `KhabalAndKasf` (`مفعولاتُ` → `فَعِلن` `1110`).

---

## 5. Structural Prosodic Rules Enforced by `pyarud`

1. **Al-Muraqabah (المراقبة — Mandatory XOR)**:
   - `mudhare` slot 0 (`مفاعيلن`): MUST undergo either `Qabadh` (`110110`) OR `Kaff` (`110101`), never `Salim` (`1101010`).
   - `muqtadheb` slot 0 (`مفعولاتُ`): MUST undergo either `Khaban` (`110101`) OR `Tay` (`101101`), never `Salim` (`1010101`).
2. **Al-Mu'aqabah (المعاقبة — Adjacent Mutual Exclusion)**:
   - In `madeed`, `ramal`, `khafeef`, and `mujtath`: a foot ending in `Kaff` or `Shakal` cannot be immediately followed by a foot beginning with `Khaban` or `Shakal` (no 4+ consecutive *harakat* across the boundary).
3. **Al-I'timad (الاعتماد — Pre-Darb Cadence)**:
   - In `taweel` (before the `Hadhf` darb `فعولن` `11010`): applying **`Qabadh`** (`فعولُ` `1101`) to the penultimate `فعولن` (slot 2) is classically preferred/expected, while sound `فعولن` (`NoZehafNorEllah`) before `Hadhf` is penalized.
   - In `mutakareb` (before `Hadhf` `فَعَلْ` `110` or `Batr` `فَعْ` `10`): the reverse holds — keeping the penultimate `فعولن` **sound** (`11010`, avoiding `Qabadh` `1101`) is preferred, while `Qabadh` before `Hadhf`/`Batr` is penalized.
4. **Al-Tasri' (التصريع — Opening Rhyme Alignment)**:
   - On verse 1 (*المطلع*), the Arudh may adopt the Dharb's weight and rhyme (e.g., `taweel` `مفاعيلن`/`مفاعيلن` or `فعولن`/`فعولن`, `baseet` `فعْلن`/`فعْلن`). `pyarud` verifies Tasri' via both meter and `QafiyahAnalyzer` and sets `is_tasri: true`.

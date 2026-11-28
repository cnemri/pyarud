# The 16 Classical Meters (البحور الستة عشر)

Classical Arabic poetry is organized into **16 canonical meters (*Buhur* — البحور)** systematized by **Al-Khalil ibn Ahmad al-Farahidi** (15 meters) and his student **Al-Akhfash al-Awsat** (*Al-Mutadarak*) across **5 geometric rhythmic circles (*الدوائر العروضية الخمس*)**.

<figure class="circles-figure" markdown="1">

![Al-Khalil's Five Prosodic Circles — الدوائر العروضية الخمس](assets/al_khalil_circles.svg)

<figcaption>Al-Khalil's Five Prosodic Circles (الدوائر العروضية الخمس): rotating the cyclic sequence of Harakat (1) and Sakanat (0) generates all 16 classical meters plus the 6 opt-in Muhmal circle meters.</figcaption>
</figure>

!!! tip "Quick Legend for Scansion Strips"
    Throughout this reference, foot chips are color-coded by prosodic state: **Salim** (`سالمة`, unaltered), **Zihaf** (`زحاف`, non-binding *Sabab* variation), and **'Ilah** (`علة`, binding *Arudh*/*Dharb* cadence modification). Use the exact `meter_key` (e.g., `taweel`, `kamel`) with `forced_meter=...` or `pyarud scan --meter <key>`.

---

## 1. Da'irat al-Mukhtalif (دائرة المختلف)

*The Circle of the Differing* — alternates 5-letter and 7-letter feet (`فعولن / مفاعيلن` and `فاعلاتن / فاعلن` and `مستفعلن / فاعلن`).

=== "الطويل · Al-Taweel (`taweel`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر الطويل · Al-Taweel (Tam)</span>
        <span class="verse-poet">امرؤ القيس · Imru' al-Qays (المعلقة · التصريع)</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ</div>
      </div>
      <div class="verse-footer">Key (المفتاح): <span class="arabic-inline" dir="rtl">طَوِيلٌ لَهُ دُونَ الْبُحُورِ فَضَائِلُ ❖ فَعُولُنْ مَفَاعِيلُنْ فَعُولُنْ مَفَاعِيلُنْ</span></div>
    </div>

    <div class="foot-strip" dir="rtl">
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">فَعُولُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">قفا نب · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">مَفَاعِيلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ك من ذكرى · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">فَعُولُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">حبيبن · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--zihaf">
        <span class="foot-ar">مَفَاعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ومنزلي · القبض (العروض)</span>
      </div>
    </div>

    - **Form**: Always **Tam** (`فعولن مفاعيلن فعولن مفاعيلن` ×2; `11010 1101010 11010 1101010`). Never *Majzoo*.
    - **Arudh & Dharb (العروض والأضرب)**:
      - **1 classical Arudh (مقبوضة — `مَفَاعِلُنْ` `110110`)** paired with **3 Darbs**:
        1. **Salim** (`مَفَاعِيلُنْ` `1101010`)
        2. **Maqbudh** (`مَفَاعِلُنْ` `110110`)
        3. **Mahdhuf** (`فَعُولُنْ` `11010`) — classically accompanied by **Al-I'timad (`الاعتماد`)**: the preceding `فعولن` is preferred in its Maqbudh form (`فعولُ` `1101`).
      - *Tasri' (`التصريع`)*: A Salima Arudh (`مَفَاعِيلُنْ`) or Mahdhufa Arudh (`فَعُولُنْ`) appears only on verse 1 when the Arudh matches the Dharb's weight and rhyme.
    - **Hashw Zihafs**: `Qabadh` on `فعولن` (`1101`, very frequent) and `مفاعيلن` (`110110`); `Kaff` on `مفاعيلن` (`110101`, rare); `Thalm`/`Tharm` only on verse-initial `فعولن` (*Kharm*).

=== "المديد · Al-Madeed (`madeed`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر المديد · Al-Madeed (Majzoo)</span>
        <span class="verse-poet">مفتاح البحر · Classical Mnemonic</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">لِمَدِيدِ الشِّعْرِ عِنْدِي صِفَاتُ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">فَاعِلَاتُنْ فَاعِلُنْ فَاعِلَاتُنْ</div>
      </div>
    </div>

    - **Form**: Classically used only as 3 feet per shatr (`فاعلاتن فاعلن فاعلاتن` ×2; `1011010 10110 1011010`, traditionally termed *Majzoo* of the theoretical 4-foot circle).
    - **Arudh & Dharb**:
      1. **Salima** (`فاعلاتن` `1011010`, or Makhbuna) → **Salim** (`فاعلاتن`) or **Makhbun**.
      2. **Mahdhufa** (`فاعلن` `10110`) → **Maqsur** (`فاعلاتْ` `101100`), **Mahdhuf** (`فاعلن` `10110`), or **Abtar** (`فعلن` `1010`).
      3. **Mahdhufa Makhbuna** (`فَعِلُنْ` `1110`) → **Mahdhuf Makhbun** (`فَعِلُنْ` `1110`) or **Abtar** (`فعلن` `1010`).
    - **Hashw Zihafs**: `Khaban` on `فاعلاتن` (`111010`) and `فاعلن` (`1110`); `Kaff` (`101101`) and `Shakal` (`11101`) on `فاعلاتن` subject to *المعاقبة* (`Qabadh` never enters `فاعلن`).

=== "البسيط · Al-Baseet (`baseet`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر البسيط · Al-Baseet (Tam)</span>
        <span class="verse-poet">المتنبي · Al-Mutanabbi</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">أَنَامُ مِلْءَ جُفُونِي عَنْ شَوَارِدِهَا</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">وَيَسْهَرُ الْخَلْقُ جَرَّاهَا وَيَخْتَصِمُ</div>
      </div>
      <div class="verse-footer">Key (المفتاح): <span class="arabic-inline" dir="rtl">إِنَّ الْبَسِيطَ لَدَيْهِ يُبْسَطُ الْأَمَلُ ❖ مُسْتَفْعِلُنْ فَاعِلُنْ مُسْتَفْعِلُنْ فَاعِلُنْ</span></div>
    </div>

    <div class="foot-strip" dir="rtl">
      <div class="foot-chip foot-chip--zihaf">
        <span class="foot-ar">مَفَاعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">أنام مل · الخبن</span>
      </div>
      <div class="foot-chip foot-chip--zihaf">
        <span class="foot-ar">فَعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ء جفو · الخبن</span>
      </div>
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">مُسْتَفْعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ني عن شوا · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--zihaf">
        <span class="foot-ar">فَعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ردها · الخبن (العروض)</span>
      </div>
    </div>

    - **Forms**:
      - **Tam (`tam`)**: `مستفعلن فاعلن مستفعلن فاعلن` ×2 (`1010110 10110 1010110 10110`) — Arudh **Makhbuna** (`فَعِلُنْ` `1110`) → Darb **Makhbun** (`1110`) or **Maqtu'** (`فَعْلُنْ` `1010`).
      - **Majzoo (`majzoo`)**: `مستفعلن فاعلن مستفعلن` ×2 — Arudh **Salima** (allowing `Khaban`/`Tay`) → Darb **Salim**, **Mudhayyal** (`مستفعلان` `10101100` / `مُتَفْعِلَان` `1101100`), or **Maqtu'** (`مفعولن` `101010`); Arudh **Maqtu'a** (`101010`) → Darb **Maqtu'** (`101010`).
      - **Mukhalla' al-Baseet (`mukhalla`, مخلع البسيط)**: Majzoo with Arudh & Darb both **Maqtu' Makhbun** (`فَعُولُنْ` `11010`).
    - **Hashw Zihafs**: `Khaban`, `Tay`, `Khabal` on `مستفعلن`; `Khaban` on `فاعلن`.

---

## 2. Da'irat al-Mu'talif (دائرة المؤتلف)

*The Circle of the Agreeing* — built from 7-letter feet containing a *Fasila Sughra* (`1110`): `مفاعلتن` and `متفاعلن`.

=== "الوافر · Al-Wafer (`wafer`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر الوافر · Al-Wafer (Tam)</span>
        <span class="verse-poet">المتنبي · Al-Mutanabbi</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">إِذَا غَامَرْتَ فِي شَرَفٍ مَرُومِ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ</div>
      </div>
      <div class="verse-footer">Key (المفتاح): <span class="arabic-inline" dir="rtl">بُحُورُ الشِّعْرِ وَافِرُهَا جَمِيلُ ❖ مُفَاعَلَتُنْ مُفَاعَلَتُنْ فَعُولُنْ</span></div>
    </div>

    <div class="foot-strip" dir="rtl">
      <div class="foot-chip foot-chip--zihaf">
        <span class="foot-ar">مَفَاعِيلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">إذا غامر · العصب</span>
      </div>
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">مُفَاعَلَتُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ت في شرفن · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--illah">
        <span class="foot-ar">فَعُولُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">مرومي · القطف (علة)</span>
      </div>
    </div>

    - **Forms**:
      - **Tam (`tam`)**: `مفاعلتن مفاعلتن مفاعلتن` ×2 with obligatory **Qataf** (`القطف`) on both Arudh and Dharb → `فَعُولُنْ` (`11010`).
      - **Majzoo (`majzoo`)**: `مفاعلتن مفاعلتن` ×2 — Arudh **Salima** (`1101110`) or **Ma'suba** (`1101010`) → Darb **Salim** or **Ma'sub**.
    - **Hashw Zihafs**: `Asab` (`1101110 → 1101010`, very common), `Nakas` (`110101`, rare); `Akal` is classically rejected in canonical Wafer Hashw.

=== "الكامل · Al-Kamel (`kamel`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر الكامل · Al-Kamel (Tam)</span>
        <span class="verse-poet">عنترة بن شداد · Antarah ibn Shaddad</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">وَإِذَا صَحَوْتُ فَمَا أُقَصِّرُ عَنْ نَدًى</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">وَكَمَا عَلِمْتِ شَمَائِلِي وَتَكَرُّمِي</div>
      </div>
      <div class="verse-footer">Key (المفتاح): <span class="arabic-inline" dir="rtl">كَمُلَ الْجَمَالُ مِنَ الْبُحُورِ الْكَامِلُ ❖ مُتَفَاعِلُنْ مُتَفَاعِلُنْ مُتَفَاعِلُنْ</span></div>
    </div>

    <div class="foot-strip" dir="rtl">
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">مُتَفَاعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">وإذا صحو · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">مُتَفَاعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ت فما أقص · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">مُتَفَاعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">صر عن ندا · سالمة</span>
      </div>
    </div>

    - **Forms**:
      - **Tam (`tam`)**: `متفاعلن` ×3 per shatr (`1110110` ×3):
        1. Arudh **Salima** (or Mudmara) → Darb **Salim**, **Maqtu'** (`111010` / `101010`), or **Ahadd Mudmar** (`1010`).
        2. Arudh **Haddha'** (`فَعِلُنْ` `1110`) or **Haddha' Mudmara** (`1010`) → Darb **Ahadd** (`1110`) or **Ahadd Mudmar** (`1010`).
      - **Majzoo (`majzoo`)**: `متفاعلن` ×2 per shatr — Arudh **Salima** (or Mudmara) → Darb **Salim**, **Muraffal** (`متفاعلاتن` `111011010` / `101011010`), **Mudhayyal** (`متفاعلان` `11101100` / `10101100`), or **Maqtu'** (`111010` / `101010`).
    - **Hashw Zihafs**: `Edmaar` (`1110110 → 1010110`, very common), `Waqas` (`110110`), `Khazal` (`101110`).
    - **Kamel vs. Rajaz Rule**: If *any* foot exhibits unquiesced `متفاعلن` (`1110110`), the verse belongs to **Kamel**; if all feet are pure `1010110` (`مستفعلن`), it belongs to **Rajaz**.

---

## 3. Da'irat al-Mujtalab (دائرة المجتلب)

*The Circle of the Imported* — 7-letter feet composed of two *Sabab Khafif* + one *Watad Majmu'*: `مفاعيلن`, `مستفعلن`, `فاعلاتن`.

=== "الهزج · Al-Hazaj (`hazaj`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر الهزج · Al-Hazaj (Majzoo)</span>
        <span class="verse-poet">مفتاح البحر · Classical Mnemonic</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">عَلَى الْأَهْزَاجِ تَسْهِيلُ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">مَفَاعِيلُنْ مَفَاعِيلُنْ</div>
      </div>
    </div>

    - **Form**: Classically always **Majzoo** (`مفاعيلن مفاعيلن` ×2; `1101010 1101010`).
    - **Arudh & Dharb**: Arudh **Salima** (allowing `Kaff`) → Darb **Salim** (`1101010`) or **Mahdhuf** (`فعولن` `11010`).
    - **Hashw Zihafs**: `Kaff` (`110101`) allowed; `Qabadh` is classically disallowed in Hazaj Hashw.

=== "الرجز · Al-Rajaz (`rajaz`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر الرجز · Al-Rajaz (Tam / Majzoo / Mashtoor / Manhook)</span>
        <span class="verse-poet">مفتاح البحر · Classical Mnemonic</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">فِي أَبْحُرِ الْأَرْجَازِ بَحْرٌ يَسْهُلُ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ</div>
      </div>
    </div>

    - **Forms**:
      - **Tam (`tam`)**: `مستفعلن` ×3 per shatr — Arudh **Salima** (allowing `Khaban`/`Tay`/`Khabal`) → Darb **Salim** or **Maqtu'** (`101010` / `11010`).
      - **Majzoo (`majzoo`)**: `مستفعلن` ×2 per shatr.
      - **Mashtoor (`mashtoor`)**: Single shatr of 3 feet (`مستفعلن` ×3).
      - **Manhook (`manhook`)**: Single shatr of 2 feet (`مستفعلن` ×2).
    - **Hashw Zihafs**: `Khaban` (`110110`), `Tay` (`101110`), `Khabal` (`11110`).

=== "الرمل · Al-Ramal (`ramal`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر الرمل · Al-Ramal (Tam)</span>
        <span class="verse-poet">لسان الدين بن الخطيب · Ibn al-Khatib (موشح أندلسي)</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">جَادَكَ الْغَيْثُ إِذَا الْغَيْثُ هَمَى</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">يَا زَمَانَ الْوَصْلِ بِالْأَنْدَلُسِ</div>
      </div>
      <div class="verse-footer">Key (المفتاح): <span class="arabic-inline" dir="rtl">رَمَلُ الْأَبْحُرِ يَرْوِيهِ الثِّقَاتُ ❖ فَاعِلَاتُنْ فَاعِلَاتُنْ فَاعِلَاتُنْ</span></div>
    </div>

    <div class="foot-strip" dir="rtl">
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">فَاعِلَاتُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">جادكلغي · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--zihaf">
        <span class="foot-ar">فَعِلَاتُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ث إذلغي · الخبن</span>
      </div>
      <div class="foot-chip foot-chip--illah">
        <span class="foot-ar">فَعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ث همى · حذف + خبن</span>
      </div>
    </div>

    - **Forms**:
      - **Tam (`tam`)**: `فاعلاتن` ×3 per shatr (`1011010` ×3) — Arudh **Mahdhufa** (`فاعلن` `10110`, or Makhbuna `1110`) → Darb **Salim** (`1011010` / `111010`), **Maqsur** (`فاعلاتْ` `101100` / `11100`), or **Mahdhuf** (`10110` / `1110`).
      - **Majzoo (`majzoo`)**: `فاعلاتن` ×2 per shatr — Arudh **Salima** (or Makhbuna) → Darb **Salim**, **Musabbagh** (`فاعلاتان` `10110100` / `1110100`), or **Mahdhuf** (`10110` / `1110`).
    - **Hashw Zihafs**: `Khaban` (`فاعلاتن` `1011010 → 111010`), `Kaff` (`101101`), `Shakal` (`11101`), subject to *المعاقبة*.

---

## 4. Da'irat al-Mushtabah (دائرة المشتبه)

*The Circle of the Confused* — features `مفعولاتُ` (`1010101`) and the split-peg feet `مُسْتَفْعِ لُنْ` and `فَاعِ لَاتُنْ`.

=== "السريع · Al-Saree (`saree`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر السريع · Al-Saree (Tam & Mashtoor)</span>
        <span class="verse-poet">مفتاح البحر · Classical Mnemonic</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">بَحْرٌ سَرِيعٌ مَا لَهُ سَاحِلُ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">مُسْتَفْعِلُنْ مُسْتَفْعِلُنْ فَاعِلُنْ</div>
      </div>
    </div>

    - **Tam (`tam`)**: `مستفعلن مستفعلن مفعولاتُ` ×2:
      1. Arudh **Matwiyya Maksufa** (`فاعلن` `10110`) → Darb **Matwi Maksuf** (`10110`), **Matwi Mawquf** (`فاعلان` `101100`), or **Aslam** (`فَعْلُنْ` `1010`).
      2. Arudh **Makhbula Maksufa** (`فَعِلُنْ` `1110`) → Darb **Makhbul Maksuf** (`1110`) or **Aslam** (`1010`).
    - **Mashtoor (`mashtoor`)**: Single shatr (`مستفعلن مستفعلن مفعولاتُ`) ending in **Waqf** (`1010100`) or **Kasf** (`101010`).

=== "المنسرح · Al-Munsareh (`munsareh`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر المنسرح · Al-Munsareh (Tam & Manhook)</span>
        <span class="verse-poet">مفتاح البحر · Classical Mnemonic</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">مُنْسَرِحٌ فِيهِ يُضْرَبُ الْمَثَلُ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">مُسْتَفْعِلُنْ مَفْعُولَاتُ مُسْتَفْعِلُنْ</div>
      </div>
    </div>

    - **Tam (`tam`)**: `مستفعلن مفعولاتُ مستفعلن` ×2 — Arudh **Salima** (`مستفعلن`, allowing `Khaban`/`Tay`) → Darb **Matwi** (`مفتعلن` `101110`) or **Maqtu'** (`مفعولن` `101010`). *(In Hashw slot 2, `مفعولاتُ` allows `Khaban`, `Tay`, `Khabal` — never `Kasf`.)*
    - **Manhook (`manhook`)**: Single shatr (`مستفعلن مفعولاتُ`) ending in **Waqf** or **Kasf**.

=== "الخفيف · Al-Khafeef (`khafeef`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر الخفيف · Al-Khafeef (Tam & Majzoo)</span>
        <span class="verse-poet">مفتاح البحر · Classical Mnemonic</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">يَا خَفِيفًا خَفَّتْ بِهِ الْحَرَكَاتُ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">فَاعِلَاتُنْ مُسْتَفْعِ لُنْ فَاعِلَاتُنْ</div>
      </div>
    </div>

    <div class="foot-strip" dir="rtl">
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">فَاعِلَاتُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">يا خفيفن · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">مُسْتَفْعِ لُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">خففت بهل · وتد مفروق</span>
      </div>
      <div class="foot-chip foot-chip--zihaf">
        <span class="foot-ar">فَعِلَاتُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">حركاتو · الخبن</span>
      </div>
    </div>

    - **Tam (`tam`)**: `فاعلاتن مستفعِ لن فاعلاتن` ×2:
      1. Arudh **Salima** (or Makhbuna) → Darb **Salim** (`1011010` / `111010`), **Musha''ath** (`مفعولن` `101010`), or **Mahdhuf** (`10110` / `1110`).
      2. Arudh **Mahdhufa** (`10110`) or **Mahdhufa Makhbuna** (`1110`) → Darb **Mahdhuf** (`10110`) or **Mahdhuf Makhbun** (`1110`).
    - **Majzoo (`majzoo`)**: `فاعلاتن مستفعِ لن` ×2 — Arudh **Salima** (or Makhbuna) → Darb **Salim** (`1010110` / `110110`) or **Maqsur Makhbun** (`فعولن` `11010`).
    - **Hashw Rules**: `Tay` is **strictly forbidden** on `مستفعِ لن` (*Watad Mafruq*); subject to *المعاقبة*.

=== "المضارع · Al-Mudhare (`mudhare`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر المضارع · Al-Mudhare (Majzoo · المراقبة)</span>
        <span class="verse-poet">مفتاح البحر · Classical Mnemonic</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">تُعَدُّ الْمُضَارِعَاتُ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">مَفَاعِيلُ فَاعِ لَاتُنْ</div>
      </div>
    </div>

    - **Form**: Always **Majzoo** (`مفاعيلن فاعِ لاتن` ×2), Arudh & Dharb **Salim** (`فاعِ لاتن` `1011010`).
    - **Muraqabah (المراقبة)**: Slot 0 `مفاعيلن` **must** undergo *either* `Qabadh` (`مفاعلن` `110110`) *or* `Kaff` (`مفاعيلُ` `110101`) — never neither (Salim) and never both simultaneously.

=== "المقتضب · Al-Muqtadheb (`muqtadheb`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر المقتضب · Al-Muqtadheb (Majzoo · المراقبة)</span>
        <span class="verse-poet">مفتاح البحر · Classical Mnemonic</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">اِقْتَضِبْ كَمَا سَأَلُوا</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">مَفْعُولَاتُ مُفْتَعِلُنْ</div>
      </div>
    </div>

    - **Form**: Always **Majzoo** (`مفعولاتُ مستفعلن` ×2), Arudh & Dharb **Matwi** (`مُفْتَعِلُنْ` `101110`; no `Khabal` Arudh).
    - **Muraqabah (المراقبة)**: Slot 0 `مفعولاتُ` **must** undergo *either* `Khaban` (`مفاعيلُ` `110101`) *or* `Tay` (`فاعلاتُ` `101101`) — never Salim and never `Khabal`.

=== "المجتث · Al-Mujtath (`mujtath`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر المجتث · Al-Mujtath (Majzoo)</span>
        <span class="verse-poet">مفتاح البحر · Classical Mnemonic</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">إِنْ جُثَّتِ الْحَرَكَاتُ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">مُسْتَفْعِ لُنْ فَاعِلَاتُنْ</div>
      </div>
    </div>

    - **Form**: Always **Majzoo** (`مستفعِ لن فاعلاتن` ×2), Arudh **Salima** (or Makhbuna) → Darb **Salim**, **Makhbun**, or **Musha''ath** (`101010`).
    - **Hashw Rules**: `Tay` is forbidden on `مستفعِ لن`; subject to *المعاقبة*.

---

## 5. Da'irat al-Muttafiq (دائرة المتفق)

*The Circle of the Uniform* — repeats a single 5-letter foot (`فعولن` or `فاعلن`).

=== "المتقارب · Al-Mutakareb (`mutakareb`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر المتقارب · Al-Mutakareb (Tam)</span>
        <span class="verse-poet">محمود محمد طه · Classical Modern Exemplar</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">أَخِي جَاوَزَ الظَّالِمُونَ الْمَدَى</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">فَحَقَّ الْجِهَادُ وَحَقَّ الْفِدَا</div>
      </div>
      <div class="verse-footer">Key (المفتاح): <span class="arabic-inline" dir="rtl">عَنِ الْمُتَقَارِبِ قَالَ الْخَلِيلُ ❖ فَعُولُنْ فَعُولُنْ فَعُولُنْ فَعُولُنْ</span></div>
    </div>

    <div class="foot-strip" dir="rtl">
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">فَعُولُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">أخي جا · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">فَعُولُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">وزظظا · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--salim">
        <span class="foot-ar">فَعُولُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">لمونل · سالمة</span>
      </div>
      <div class="foot-chip foot-chip--illah">
        <span class="foot-ar">فَعَلْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">مدى · الحذف (علة)</span>
      </div>
    </div>

    - **Forms**:
      - **Tam (`tam`)**: `فعولن` ×4 per shatr (`11010` ×4):
        1. Arudh **Salima** (allowing `Qabadh` / `Hadhf`) → Darb **Salim** (`11010`), **Maqsur** (`فعولْ` `1100`), **Mahdhuf** (`فَعَلْ` `110`), or **Abtar** (`فَعْ` `10`).
        2. Arudh **Mahdhufa** (`110`) → Darb **Mahdhuf** (`110`) or **Abtar** (`10`).
      - **Majzoo (`majzoo`)**: `فعولن` ×3 per shatr — Arudh **Mahdhufa** (`110`) → Darb **Mahdhuf** (`110`) or **Abtar** (`10`).
    - **Hashw Zihafs**: `Qabadh` (`1101`, common); `Thalm`/`Tharm` only on verse-initial `فعولن`.

=== "المتدارك / الخبب · Al-Mutadarak (`mutadarak`)"

    <div class="verse-couplet">
      <div class="verse-header">
        <span class="verse-meter-badge">بحر المتدارك (الخبب) · Al-Mutadarak (Tam)</span>
        <span class="verse-poet">الحصري القيرواني · Al-Husri al-Qayrawani</span>
      </div>
      <div class="verse-body" dir="rtl">
        <div class="verse-sadr">يَا لَيْلُ الصَّبُّ مَتَى غَدُهُ</div>
        <div class="verse-divider" aria-hidden="true">❖</div>
        <div class="verse-ajuz">أَقِيَامُ السَّاعَةِ مَوْعِدُهُ</div>
      </div>
      <div class="verse-footer">Key (المفتاح): <span class="arabic-inline" dir="rtl">حَرَكَاتُ الْمُحْدَثِ تَنْتَقِلُ ❖ فَعِلُنْ فَعِلُنْ فَعِلُنْ فَعِلُنْ</span></div>
    </div>

    <div class="foot-strip" dir="rtl">
      <div class="foot-chip foot-chip--illah">
        <span class="foot-ar">فَعْلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">يا لي · القطع</span>
      </div>
      <div class="foot-chip foot-chip--illah">
        <span class="foot-ar">فَعْلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-0">0</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">لصصب · القطع</span>
      </div>
      <div class="foot-chip foot-chip--zihaf">
        <span class="foot-ar">فَعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">ب متى · الخبن</span>
      </div>
      <div class="foot-chip foot-chip--zihaf">
        <span class="foot-ar">فَعِلُنْ</span>
        <span class="foot-bits"><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-1">1</span><span class="bit-0">0</span></span>
        <span class="foot-meta">غدهو · الخبن</span>
      </div>
    </div>

    - **Forms**:
      - **Tam (`tam`)**: `فاعلن` ×4 per shatr (`10110` ×4) — Arudh & Dharb **Salim** (`10110`), **Makhbun** (`فَعِلُنْ` `1110`), or **Maqtu'** (`فَعْلُنْ` `1010`).
      - **Majzoo (`majzoo`)**: `فاعلن` ×3 per shatr — Arudh **Salima** (or Makhbuna / Maqtu'a) → Darb **Salim**, **Muraffal** (`فاعلاتن` `1011010` / `فعلاتن` `111010`), **Mudhayyal** (`فاعلان` `101100` / `فعلان` `11100`), or **Maqtu'** (`1010`). *(Classically has no Mashtoor form.)*
    - **The Khabab Rhythm (`الخبب`)**: Galloping alternation of **Khaban** (`فَعِلُنْ` `1110`) and **Qataa** (`فَعْلُنْ` `1010`).

---

## 6. Cross-Foot Constraints & Poetic Licenses

PyArud models four essential classical Farahidian constraints directly in `DeterministicProsodyEngine`:

!!! info "المراقبة — Al-Muraqabah (Mandatory XOR)"
    In **Al-Mudhare** (`مفاعيلن` slot 0: `Qabadh` XOR `Kaff`) and **Al-Muqtadheb** (`مفعولاتُ` slot 0: `Khaban` XOR `Tay`), one of two adjacent Sabab letters **must** be dropped — never both and never neither.

!!! info "المعاقبة — Al-Mu'aqabah (Adjacent Non-Coincidence)"
    In **Al-Madeed**, **Al-Ramal**, **Al-Khafeef**, and **Al-Mujtath**, dropping the final Sakin of one foot (`Kaff`, 7th letter) cannot coincide with dropping the initial Sakin of the immediately following foot (`Khaban`, 2nd letter).

!!! info "الاعتماد — Al-I'timad (Pre-Darb Cadence)"
    - In **Al-Taweel** (before the `Hadhf` darb `فعولن` `11010`), **`Qabadh`** (`فعولُ` `1101`) in slot 2 is classically preferred while sound `فعولن` (`NoZehafNorEllah`) before `Hadhf` is penalized.
    - In **Al-Mutakareb** (before `Hadhf` `فَعَلْ` `110` or `Batr` `فَعْ` `10`), the reverse holds: keeping the penultimate `فعولن` **sound** (`11010`) is preferred while `Qabadh` (`1101`) before `Hadhf`/`Batr` is penalized.

!!! tip "التصريع — Al-Tasri' (Opening Matla' Rhyme Alignment)"
    In the opening verse (*المطلع*) of a poem, the Arudh may adopt the rhyme and `'Ilah` of the Dharb (e.g., *Al-Taweel* opening with `مَفَاعِيلُنْ ... مَفَاعِيلُنْ` or `فَعُولُنْ ... فَعُولُنْ`). PyArud verifies *Tasri'* across both meter and `QafiyahAnalyzer`, exposing `VerseAnalysis.is_tasri` and `PoemAnalysis.has_tasri`.

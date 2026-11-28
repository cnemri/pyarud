# Introduction to Arabic Prosody (مقدمة في علم العروض)

**Ilm al-Arudh** (<span class="arabic-inline" dir="rtl">عِلْمُ الْعَرُوضِ</span>) is the classical science of Arabic poetry that codifies its rhythmic meters (*Buhur*), their lawful variations (*Zihafat* & *'Ilal*), and the boundary between metrically sound verse (*Sahih*) and broken verse (*Maksur*).

!!! quote "The Tent Metaphor — Why It Is Called *Al-Arudh*"
    In classical Arabic, **العَرُوض** (*al-arudh*) literally denotes the central pillar (*عمود*) of a Bedouin tent — and by analogy the **Bayt** (verse, literally "tent/house") stands on two symmetrical poles: the **Sadr** (first hemistich) ending in the **Arudh**, and the **Ajuz** (second hemistich) ending in the **Dharb**. Just as the tent rests on its central pillar, the rhythmic balance of the entire verse pivots on its Arudh.

---

## History & Discovery (النشأة والتاريخ)

The discipline was founded in the 8th century CE (2nd century AH) in Basra by the lexicographer, phonologist, and polymath **Al-Khalil ibn Ahmad al-Farahidi** (<span class="arabic-inline" dir="rtl">الْخَلِيلُ بْنُ أَحْمَدَ الْفَرَاهِيدِيُّ</span>).

### The Coppersmiths' Market (*Souq al-Saffarin*)

Walking through the coppersmiths' bazaar in Basra, Al-Khalil noticed the alternating heavy and light strikes of hammers on copper vessels — a recurring binary cadence of sounding (*Mutaharrik*, <span class="bits-mono"><span class="bit-1">1</span></span>) and still (*Sakin*, <span class="bits-mono"><span class="bit-0">0</span></span>) beats. Secluding himself to catalog the entire corpus of pre-Islamic and early Islamic poetry, he abstracted Arabic rhythm into **15 canonical meters** unified inside **5 geometric circles** (*الدوائر العروضية الخمس*). His student **Al-Akhfash al-Awsat** later identified the 16th meter, *Al-Mutadarak* (*المتدارك*), completing the classical canon.

<figure class="circles-figure" markdown="1">

![Al-Khalil's Five Prosodic Circles — الدوائر العروضية الخمس](../assets/al_khalil_circles.svg)

<figcaption>Al-Khalil's Five Prosodic Circles (الدوائر العروضية الخمس): rotating the cyclic bead-sequence of moving (1) and quiescent (0) beats derives every classical and Muhmal Arabic meter.</figcaption>
</figure>

---

## Why *Ilm al-Arudh* Matters

<div class="pyarud-cards">
  <div class="pyarud-card">
    <h3>Philological Authentication</h3>
    <p>Verifies textual transmission and attribution: if a manuscript reading violates classical meter, editors immediately detect scribal corruption or missing syllables.</p>
  </div>
  <div class="pyarud-card">
    <h3>Accurate Vocalization</h3>
    <p>Disambiguates grammatical case endings (<em>i'rab</em>) and rare morphology when multiple readings are syntactically possible but only one satisfies the meter.</p>
  </div>
  <div class="pyarud-card">
    <h3>Poetic Composition & Critique</h3>
    <p>Gives poets, scholars, and AI writing assistants an exact formal grammar for crafting, auditing, and repairing rhythmic Arabic verse.</p>
  </div>
</div>

---

## From Basra to Computational Prosody

**PyArud** (<span class="arabic-inline" dir="rtl">پَايْعَرُوضْ</span>) faithfully formalizes Al-Khalil's millennium-old phonological and metrical framework as a deterministic, zero-dependency Python engine. Continue to [Components & Feet](components.md) to learn how binary *Harakat* and *Sakanat* assemble into the 10 classical *Taf'ilat*, then [Arudi Writing](writing.md) for the phonetic transcription rules that bridge spelling and meter.

# Learning Blueprint: Fast English (B1→C2) – Demokurssi

## Yhteenveto

Tämä blueprint kuvaa Fast English (B1→C2) -demokurssin pedagogisen suunnittelun, CEFR-tasojen mukautumisen ja uusien lähdemateriaalien integraation. Kurssi on suunniteltu ohjelmistotuotannon ja ICT-alan ammattilaisille, jotka haluavat siirtyä B1-tasolta itsenäiseen C2-tasoon.

**Kurssitunnus:** fast-english-b1-c2  
**Tavoitetaso:** B1 → C2 (CEFR)  
**Opetuskieli:** Suomi (englanti oppiaineena)  
**Kohderyhmä:** ICT-alan ammattilaiset ja opiskelijat, joilla on B1-tason perusta  

---

## Nykyisen kurssin analyysi

### Nykyinen rakenteen katsaus

| Moduuli | ID | Nimi | Oppitunteja | CEFR-taso | Sisällön fokus |
|---------|-----|------|-------------|-----------|----------------|
| 0 | 00-perusteet | Kurssin periaatteet | 1 | B1 | Opiskelustrategia, palautesilmukka, sanasto-opiskelu |
| 1 | 01-a1-b1-kielioppi | A1–B1-kielioppi | 10 | A1–B1 | Peruskielioppi, aikamuodot, modaalit, artikkelit, prepositiot, ehtolauseet, sidosteisuus |
| 2 | 02-b1-vahvistaminen | B1-vahvistaminen | 4 | B1 | Aikamuodot, lauserakenne, artikkelit, modaalisuus, arki, kuuntelu/kirjoittaminen, työelämä |
| 3 | 03-b2-rakentaminen | B2-rakentaminen | 5 | B2 | Edistynyt kielioppi, sanasto, yhteiskunta/kuuntelu, kirjoittaminen/argumentointi, palaute/prosessit, tekninen tuote/asiakas |
| 4 | 04-c1-saavuttaminen | C1-saavuttaminen | 5 | C1 | Täsmällinen kieli, vaativa kuuntelu/synteesi, kirjoittaminen/johtaminen, tekninen strategia, johtotason viestintä |
| 5 | 05-aantaminen-ja-puhe | Ääntäminen ja puhe | 3 | B1–C2 | Äänteet, tekoälykeskustelu, esitystekniikka |
| 6 | 06-c2-jatko | C2-jatko | 3 | C2 | Rekisterin hallinta, vaikuttaminen, C2-näyttö |
| 7 | 07-cefr-ja-resurssit | CEFR ja resurssit | 1 | B1–C2 | CEFR-tasot, viralliset kokeet, opiskeluresurssit |

**Yhteensä:** 32 oppituntia (aiemmin 31, lisätty moduuli 7)

### Nykyiset vahvuudet

1. **Loginen CEFR-eteneminen**: B1 → B2 → C1 → C2 on looginen ja hyvin dokumentoitu
2. **ICT-kontekstin vahvuus**: Työelämän sovellukset ovat konkreettisia ja ammattikunnalle relevantteja (bugiraportit, stand-upit, sprint planning, architekkuuri)
3. **Kielioppi on systemaattinen**: Moduuli 1 antaa kattavan A1–B1-kieliopin perusteen, jota myöhempien moduulien voi viitata
4. **Epäsäännöllisten verbien taulukko**: Moduuli 1.10 on erinomainen viiteaineisto
5. **Ääntämismoduuli on kattava**: IPA-merkinnät, minimaaliparit, shadowing, esitystekniikka
6. **Tekoälykeskustelu**: Innovatiivinen lähestymistapa puheharjoitteluun
7. **C2-moduuli on luotu**: Vaikka pieni (3 oppituntia), kattaa rekisterin hallinnan, vaikuttamisen ja C2-näytön

### Nykyiset heikkoudet

| Alue | Ongelma | Vakavuus |
|------|---------|----------|
| **Front matter -puutteet** | 9 kielioppioppitunnin (01-01...01-09) front matter puuttuu: `id`, `module`, `language`, `sources`, `estimated_minutes` | Kriittinen |
| **C2-lähteet** | Lähderekisterissä vain SRC-0001 (englannin_kurssi_B1-C1_yhdistetty.pdf), C2-lähteet (C2_ICT_*.pdf, C2 English*.pdf) eivät ole rekisteröity | Korkea |
| **C2-suomen kieli** | Moduulien 06-01...06-03 suomen kieli on epäselvää/rikkinäistä ("valita vivahteikas tyylin valintansa") | Korkea |
| **Puuttuvat kielioppi-aiheet** | Puuttuvat: reported speech, past perfect continuous, tag questions, used to/would, conditionals 3. kattavuus, future perfect continuous, mixed conditionals | Korkea |
| **Front matter -ristiriidat** | 00-01-opiskelumenetelma.md: `id: 01-01-opiskelumenetelma` vs tiedostonimi `00-01-kurssin-periaatteet.md` | Keskitaso |
| **Tag questions & used to** | Puuttuvat kokonaan B1/B2-tasolta | Keskitaso |
| **Reported speech** | Mainitaan B2-moduulissa (03-01) mutta harjoitukset puuttuvat | Keskitaso |
| **Present perfect continuous** | Vain mainittu, ei harjoitettu | Keskitaso |
| **Future perfect / future perfect continuous** | Puuttuvat | Vähäinen |
| **Mixed conditionals** | Puuttuvat | Vähäinen |
| **Ellipsis & substitution** | Puuttuvat C1/C2-tasolta | Vähäinen |

---

## Uuden materiaalin analyysi

### Uudet lähdetiedostot (lisätty 9.12.2024)

| Tiedosto | CEFR-taso | Tyyppi | Koko | Kuvaus |
|----------|-----------|--------|------|--------|
| B2 English – Kokonaisvaltainen opetusmateriaali.pdf | B2 | Opetusmateriaali | 464 KB | Kattava B2-opetusmateriaali |
| B2 English – Arkielämän harjoitukset ja loppukoe.pdf | B2 | Harjoitukset | 159 KB | Arkielämän konteksti, loppukoe |
| B2 English – Arkielämän mallivastaukset.pdf | B2 | Mallivastaukset | 207 KB | Mallivastaukset harjoituksiin |
| B2 English for ICT – Opetusmateriaali.md | B2 | Opetusmateriaali | 31 KB | ICT-konteksti, Markdown |
| B2 English for ICT – Harjoitukset ja loppukoe.pdf | B2 | Harjoitukset | 170 KB | ICT-harjoitukset, loppukoe |
| B2 English for ICT – Mallivastaukset...pdf | B2 | Mallivastaukset | 224 KB | Mallivastaukset ICT-harjoituksiin |
| C1 English – Opetusmateriaali.pdf | C1 | Opetusmateriaali | 101 KB | C1 ICT-opetusmateriaali |
| C1 English – Opetusmateriaali.pdf (C1_ICT_englannin_opetusmateriaali.pdf) | C1 | Opetusmateriaali | 101 KB | C1 ICT-opetusmateriaali |
| C1 English – Arkielämän harjoitukset ja loppukoe.pdf | C1 | Harjoitukset | 163 KB | C1 arkielämä, loppukoe |
| C1 English – Arkielämän mallivastaukset.pdf | C1 | Mallivastaukset | 214 KB | Mallivastaukset |
| C1 ICT englannin harjoitukset.pdf | C1 | Harjoitukset | 85 KB | C1 ICT-harjoitukset |
| C1 ICT englannin mallivastaukset.pdf | C1 | Mallivastaukset | 94 KB | Mallivastaukset |
| C1 English – Arkielämän harjoitukset ja loppukoe.pdf | C1 | Harjoitukset | 163 KB | C1 arkielämä |
| C2 English – Arkielämän harjoitukset ja loppukoe.pdf | C2 | Harjoitukset | 165 KB | C2 arkielämä, loppukoe |
| C2 ICT englannin harjoitukset.pdf | C2 | Harjoitukset | 85 KB | C2 ICT-harjoitukset |
| C2 ICT englannin opetusmateriaali.pdf | C2 | Opetusmateriaali | 92 KB | C2 ICT-opetusmateriaali |
| C2 ICT esimerkkivastaukset.pdf | C2 | Mallivastaukset | 88 KB | Mallivastaukset |

**Yhteensä:** 17 uutta lähdetiedostoa (B2: 5, C1: 6, C2: 5 + 1 markdown)

### Uuden materiaalin keskeiset piirteet

1. **Tasomukainen jakautuminen**: Jokaisella tasolla (B2, C1, C2) on opetusmateriaali, harjoitukset ja mallivastaukset
2. **ICT-keskittyminen**: Kaikissa tasoissa on erillinen ICT-opetusmateriaali ja -harjoitukset
3. **Loppukoeet**: Jokaisessa tasossa on loppukoe mallivastauksineen
3. **Arkielämä + ICT**: Jokaisessa tasossa on sekä arkielämän että ICT-kontekstin materiaali
4. **Mallivastaukset**: Kaikki harjoituksille on mallivastaukset → itsenäinen opiskelu mahdollista

---

## CEFR-analyysi

### Nykyinen vs. Vaadittu kattavuus

| CEFR-taso | Nykyinen kurssi | Vaadittu (CEFR) | Tila |
|-----------|-----------------|-----------------|------|
| **B1** | Moduulit 0–2 (15 oppituntia) | ✅ Kattava | Hyvä |
| **B2** | Moduuli 3 (5 oppituntia) + uudet lähteet | ✅ Kattava (uudet lähteet täydentävät) | Hyvä |
| **C1** | Moduuli 4 (5 oppituntia) + uudet lähteet | ✅ Kattava (uudet lähteet täydentävät) | Hyvä |
| **C2** | Moduuli 6 (3 oppituntia) + uudet lähteet | ⚠️ Alikattava | **Tarvitsee laajennusta** |

### C2-tason puutteet (KRIITTINEN)

| CEFR C2 -vaatimus | Nykyinen kattavuus | Puuttuu |
|-------------------|---------------------|---------|
| **Lukeminen**: Ymmärtää melkein kaikki tekstit, mukaan lukien abstraktit, rakenteellisesti monimutkaiset tai erikoistuneet teokset | Moduuli 6.1 (synteesi) kattava, mutta lukuaineistoa vähän | Lisää C2-lukukokeita, abstraktien lukemista |
| **Kirjoittaminen**: Tuottaa selkeät, hyvin rajatut tekstit monimutkaisista aiheista, osaa valita tyyli | Moduuli 6.2 (vaikuttaminen) osittain, harjoitukset minimit | Lisää kirjoitusharjoituksia (eseet, raportit, esitykset) |
| **Kuuntelu**: Ymmärtää ilman vaivaa millainen puhe tahansa, myős nopealla nopeudella | Puuttuu | Lisää C2-kuunteluharjoituksia (nopea puhe, erilaiset aksentit) |
| **Puhuminen**: Ilmaisee itsensä sujuvasti, täsmällisesti, hienovaraista | Moduuli 5 (ääntäminen) osittain, C2-puheharjoitukset puuttuvat | Lisää C2-puheharjoituksia (esimerkiksi valmiiden aiheiden esittely, väittely) |
| **Kielioppi**: Hallitsee kieliopin rakenteet täysin, harvoin virheitä | Moduuli 1 (A1-B1) + moduuli 4 (C1), mutta C2-tason erikoisrakenteet puuttuvat | Lisää C2-kielioppi: elliptical constructions, inversion for emphasis, cleft sentences (laajennettu), mixed conditionals |
| **Sanasto**: Laaja sanasto, idiomit, kollokaatiot, tyylinuanssit | Moduuli 1.10 (verbitaulukko) + C1/C2-lähteet, mutte systemaattista C2-sanastoa | Systemaattinen C2-sanasto: idiomit, metaforat, rekisterinvaihdot |

---

## Osaamisaukot (Gap Analysis)

| Osa-alue | Nykyinen tila | Vaadittava tila | Prioriteetti |
|----------|---------------|-----------------|--------------|
| **Tag questions** | Puuttuu kokonaan | B1/B2 standardi | Korkea |
| **Used to / would (habitual past)** | Puuttuu | B1/B2 standardi | Korkea |
| **Reported speech** | Mainittu, harjoitukset puuttuvat | B2 standardi | Korkea |
| **Present perfect continuous** | Vain mainittu | B2 standardi | Korkea |
| **Past perfect continuous** | Puuttuu | C1 standardi | Korkea |
| **Future perfect / future perfect continuous** | Puuttuu | C1 standardi | Keskitaso |
| **Mixed conditionals** | Puuttuu | C1/C2 standardi | Keskitaso |
| **Third conditional (harjoittelu)** | Taulukossa, harjoituksessa puuttuu | B2 standardi | Korkea |
| **Tag questions harjoittelu** | Puuttuu | B1/B2 | Korkea |
| **Used to/would harjoittelu** | Puuttuu | B1/B2 | Korkea |
| **C2-lukeminen** | Minimaalista | C2 vaatimus | Kriittinen |
| **C2-kuuntelu** | Puuttuu | C2 vaatimus | Kriittinen |
| **C2-puhuminen** | Moduuli 5 osittain, C2-specifiset puuttuvat | C2 vaatimus | Kriittinen |
| **C2-kirjoittaminen** | Minimaalista | C2 vaatimus | Kriittinen |
| **C2-kielioppi (advanced)** | Puuttuu | C2 vaatimus | Kriittinen |

---

## Oppimistavoitteet (päivitetyt)

### Kurssitaso (B1→C2)

| Koodi | Oppimistavoite | CEFR | Mitattavuus |
|-------|----------------|------|-------------|
| **LO-01** | Osallistuu sujuvasti ammattikeskusteluihin, käyttäen oikeaa rekisteriä | B2 | Roolipelihallinta, itsearviointi |
| **LO-02** | Selittää teknisiä ongelmia selkeästi ja täsmällisesti eri kohderyhmille | B2/C1 | Kirjoitusharjoitus + suullinen esitys |
| **LO-03** | Tuottaa selkeää, jäsenneltyä teknistä dokumentaatiota (bugiraportit, specs, raportit) | B2/C1 | Kirjoitustehtävä + rubriikki |
| **LO-04** | Osaa raportoida puheen (reported speech) ja käyttää epäsuoria kysymyksiä | B2 | Kielioppitehtävä + suullinen harjoitus |
| **LO-05** | Osaa käyttää raportoitun puheen ja tag-kysymysten rakenteita | B2 | Kielioppitehtävä + suullinen harjoitus |
| **LO-06** | Hallitsee used to / would -rakenteet menneiden tottumusten ilmaisussa | B1/B2 | Kielioppitehtävä |
| **LO-07** | Osaa raportoida tutkimuksia ja lähteitä synteettisesti (C1) | C1 | Kirjoitusharjoitus (synteesi) |
| **LO-08** | Osaa kirjoittaa täsmällisiä, hyvin rajatettuja tekstejä monimutkaisista aiheista (C2) | C2 | Kirjoitustehtävä (esee/raportti) |
| **LO-09** | Ymmärtää nopeaa, monimuotoista puhetta (erilaiset aksentit, nopea tempo) | C2 | Kuuntelutehtävä + ymmärtävyyskysymykset |
| **LO-10** | Osaa esittää monimutkaista asiaa selkeästi ja vaikuttavasti (C2) | C2 | Esitysharjoitus + rubriikki |
| **LO-11** | Hallitsee C2-tason kieliopin (mixed conditionals, inversion, ellipsis, cleft sentences laajennettu) | C2 | Kielioppitehtävä |
| **LO-12** | Osaa neuvotella ja vaikuttaa vaativissa tilanteissa (C2) | C2 | Roolipeli + rubriikki |
| **LO-13** | Hallitsee laajan C2-sanastoon (idiomit, metaforat, rekisterinvaihdot) | C2 | Sanastotehtävä + käyttöharjoitus |

---

## Moduulit (päivitetyt)

| Moduuli | ID | Nimi | Oppituntia | CEFR | Uudet/Fokus |
|---------|-----|------|------------|------|-------------|
| **0** | 00-perusteet | Kurssin periaatteet | 1 | B1 | Opiskelustrategia, palautesilmukka, sanasto-opiskelu, itsearviointi |
| **1** | 01-a1-b1-kielioppi | A1–B1-kielioppi | 10 | A1–B1 | Peruskielioppi, epäsäännölliset verbit (1.10), pikakertaukset, kertausharjoitukset |
| **2** | 02-b1-vahvistaminen | B1-vahvistaminen | 4 | B1 | Aikamuodot, modaalisuus, arki/keskustelu, kuuntelu/kirjoittaminen, työelämä/B1-näyttö |
| **3** | 03-b2-rakentaminen | B2-rakentaminen | 5+2=7 | B2 | Edistynyt kielioppi/sanasto, yhteiskunta/kuuntelu/lähteet, kirjoittaminen/argumentointi, palaute/prosessit, tekninen tuote/asiakas/B2-näyttö + **lisäty 2 oppituntia uudista B2-lähteistä** |
| **4** | 04-c1-saavuttaminen | C1-saavuttaminen | 5+2=7 | C1 | Täsmällinen kieli, vaativa kuuntelu/synteesi, kirjoittaminen/johtaminen, tekninen strategia, johtotason viestintä + **lisäty 2 oppituntia uudesta C1-materiaalista** |
| **5** | 05-aantaminen-ja-puhe | Ääntäminen ja puhe | 3+2=5 | B1–C2 | Äänteet, tekoälykeskustelu, esitystekniikka + **lisäty 2 oppituntia C2-puhe/kuuntelu** |
| **6** | 06-c2-jatko | C2-jatko | 3+5=8 | C2 | **LAAJENNETTU**: Rekisterin hallinta, vaikuttaminen, C2-näyttö + **lisätty 5 oppituntia: C2-lukeminen, C2-kuuntelu, C2-puhuminen, C2-kielioppi, C2-sanasto** |
| **7** | 07-cefr-ja-resurssit | CEFR ja resurssit | 1 | B1–C2 | CEFR-tasot, viralliset kokeet, opiskeluresurssit |

**Uusi yhteismäärä:** 32 → **41 oppituntia** (+9 oppituntia uusista lähteistä ja C2-laajennuksista)

---

## Oppimisjärjestys (scaffolding)

```
0. Perusteet (1 h)           ← Aloitus, strategia
    ↓
1. A1-B1 Kielioppi (10 h)    ← Perusta, kaikki perusrakenteet
    ↓
2. B1 Vahvistaminen (4 h)    ← Soveltaminen, työelämäkonteksti
    ↓
3. B2 Rakentaminen (7 h)     ← Uudet rakenteet, sanasto, argumentointi
    ↓
4. C1 Saavuttaminen (7 h)    ← Täsmällisyys, synteesi, johtaminen
    ↓
5. Ääntäminen ja Puhe (5 h)  ← Fonetiikka, sujuvuus, esitykset (B1-C2)
    ↓
6. C2 Jatko (8 h)            ← C2-lukeminen, kuuntelu, puhuminen, kirjoittaminen, kielioppi, sanasto
    ↓
7. CEFR & Resurssit (1 h)    ← Itsearviointi, viralliset kokeet, jatko-opiskelu
```

---

## Uudet moduulit (lisätyt)

### Moduuli 6 Laajennus: C2-jatko (5 uutta oppituntia)

| Oppitunti | ID | Nimi | CEFR | Kuvaus |
|-----------|-----|------|------|--------|
| 6.4 | 06-04-c2-lukeminen | C2-lukeminen ja analyysi | C2 | Abstraktien lukeminen, kriittinen lukeminen, erilaiset tekstityypit, nopea lukeminen |
| 6.5 | 06-05-c2-kuuntelu | C2-kuuntelu ja ymmärtäminen | C2 | Nopea puhe, erilaiset aksentit, implisiittiset viestit, ironia, vihjaukset |
| 6.6 | 06-06-c2-puhuminen | C2-puhuminen ja esittäminen | C2 | Esitykset, väittely, neuvottelu, spontaani puhe, monimutkaiset aiheet |
| 6.7 | 06-07-c2-kielioppi | C2-kielioppi (advanced) | C2 | Mixed conditionals, inversion, ellipsis, substitution, cleft sentences laajennettu, inversion for emphasis |
| 6.8 | 06-08-c2-sanasto | C2-sanasto ja rekisterit | C2 | Idiomit, metaforat, kollokaatiot, rekisterinvaihdot, tyylinuanssit |

### Moduuli 3 Laajennus: B2-rakentaminen (2 uutta oppituntia)

| Oppitunti | ID | Nimi | CEFR | Kuvaus |
|-----------|-----|------|------|--------|
| 3.6 | 03-06-b2-ict-harjoitukset | B2 ICT-harjoitukset | B2 | Uudesta B2 ICT-materiaalista: harjoitukset, loppukoe, mallivastaukset |
| 3.7 | 03-07-b2-arkielama-harjoitukset | B2 Arkielämä harjoitukset | B2 | Uudesta B2 arkielämä-materiaalista: harjoitukset, loppukoe |

### Moduuli 4 Laajennus: C1-saavuttaminen (2 uutta oppituntia)

| Oppitunti | ID | Nimi | CEFR | Kuvaus |
|-----------|-----|------|------|--------|
| 4.6 | 04-06-c1-ict-harjoitukset | C1 ICT-harjoitukset | C1 | Uudesta C1 ICT-materiaalista: harjoitukset, loppukoe |
| 4.7 | 04-07-c1-arkielama-harjoitukset | C1 Arkielämä harjoitukset | C1 | Uudesta C1 arkielämä-materiaalista: harjoitukset, loppukoe |

### Moduuli 5 Laajennus: Ääntäminen ja puhe (2 uutta oppituntia)

| Oppitunti | ID | Nimi | CEFR | Kuvaus |
|-----------|-----|------|------|--------|
| 5.4 | 05-04-c2-kuuntelu | C2-kuunteluharjoitukset | C2 | Nopea puhe, erilaiset aksentit, implisiittiset viestit |
| 5.5 | 05-05-c2-puhuminen | C2-puheharjoittelu | C2 | Spontaani puhe, väittely, neuvottelu, esitykset C2-tasolla |

---

## Korvattavat moduulit / Korjattavat osat

| Moduuli/Osa | Ongelma | Toimenpide |
|-------------|---------|------------|
| **01-01...01-09 front matter** | Puuttuvat kentät | Lisää `id`, `module`, `language`, `sources`, `estimated_minutes` |
| **00-01-opiskelumenetelma.md** | `id` vs tiedostonimi ristiriita | Korjaa `id: 00-01-kurssin-periaatteet` |
| **06-01...06-03 suomi** | Epäselvää/rikkinäistä suomea | Kirjoita uudelleen C2-tason mukaisesti |
| **C2-lähteet** | Ei rekisteröity | Lisää `lahderekisteri.json`:een uudet C2-lähteet (SRC-0002...) |
| **Front matter 05-01/05-02** | ID-ristiriita (05-01 vs 05-02) | Korjaa ID:t |
| **05-02 fenced code block** | MVP:ssä ei sallittu | Muuta blockquoteksi |
| **05-03 listat** | Luettelot (MVP:ssä kielletty) | Muuta kappaleiksi/taulukoiksi |
| **06-01/06-02/06-03 listat** | Luettelot (MVP:ssä kielletty) | Muuta kappaleiksi/taulukoiksi |
| **07-01 listat** | Linkkilistat | Muuta taulukoiksi/kappaleiksi |

---

## Laajennettavat moduulit

| Moduuli | Laajennus | Uudet oppitunnit | Peruste |
|---------|-----------|------------------|---------|
| **Moduuli 3 (B2)** | +2 oppituntia | 3.6, 3.7 | Uudet B2-lähteet (ICT + arkielämä) kattavat loppukoeet ja mallivastaukset |
| **Moduuli 4 (C1)** | +2 oppituntia | 4.6, 4.7 | Uudet C1-lähteet (ICT + arkielämä) kattavat harjoitukset ja loppukoeet |
| **Moduuli 5 (Ääntäminen)** | +2 oppituntia | 5.4, 5.5 | C2-kuuntelu ja -puhuminen integroitu ääntämismoduuliin |
| **Moduuli 6 (C2)** | +5 oppituntia | 6.4–6.8 | C2-tason vaatimukset täyttyvät vasta nyt (lukeminen, kuuntelu, puhuminen, kielioppi, sanasto) |

---

## Harjoitusehdotukset (uudet)

### Per modality

| Taito | Nykyinen | Ehdotettu lisäys | Tyyppi |
|-------|----------|------------------|--------|
| **Lukeminen** | B2: 5 tekstiä, C1: 5 tekstiä, C2: 1 teksti | +5 C2-lukutekstiä (abstrakti, tekninen, akateeminen) | Lukeminen + ymmärtävyyskysymykset + synteesi |
| **Kirjoittaminen** | B2: 3 tehtävää, C1: 3, C2: 1 | +4 C2-kirjoitustehtävää (esee, raportti, esitysmateriaali, sähköposti) | Kirjoittaminen + rubriikki |
| **Kuuntelu** | B2: 3, C1: 3, C2: 0 | +5 C2-kuuntelutehtävää (nopea puhe, aksentit, implisiittiset viestit) | Kuuntelu + ymmärtävyyskysymykset + muistiinpanot |
| **Puhuminen** | B2: 3, C1: 3, C2: 1 (moduuli 5) | +4 C2-puhetehtävä (esitys, väittely, neuvottelu, spontaani keskustelu) | Puhuminen + tallennus + itsearviointi + rubriikki |

### Harjoitustyypit (uudet)

| Tyyppi | Kuvaus | Moduulit |
|--------|--------|----------|
| **Lukeminen + synteesi** | Lue 2-3 tekstiä samasta aiheesta → kirjoita 200 sanaa synteesi | C1, C2 |
| **Eseerakenne** | Kirjoita 400-500 sanaa esee: esittely, 3 argumenttia, vastaväite, johtopäätös | C2 |
| **Tekninen raportti** | Kirjoita tekninen raportti: ongelma → analyysi → ratkaisu → seuranta | C1, C2 |
| **Sähköposti-ketju** | Kirjoita 3-5 viestin sähköpostiketju: ongelma → ehdotus → neuvottelu → päätös | B2, C1 |
| **Kuuntelu + muistiinpanot** | Kuuntele 5-8 min puhetta → tee muistiinpanot → kirjoita yhteenveto | C2 |
| **Shadowing + tallennus** | Kuuntele 60 s → toista samanaikaisesti → tallenna → vertaa | 5.4, 5.5 |
| **Väittely / Roolipeli** | Ota osaa roolipeliin: esitä kannanotto, vastaa vastaväitteisiin | C2 |
| **Neuvottelu-simulaatio** | Neuvottele sopimusehdot: anna myönnytyksiä, pyydä selvityksiä | C2 |

---

## Arviointiehdotukset

### Rubriikit per taito

| Taito | Kriteerit (B2) | Kriteerit (C1) | Kriteerit (C2) |
|-------|----------------|----------------|----------------|
| **Lukeminen** | Pääajatus, yksityiskohdat, kirjaston käyttö | Implisiittiset merkitykset, lähteiden arviointi | Abstraktit tekstit, ironia, hienovaraiset nuanssit |
| **Kirjoittaminen** | Selkeys, rakenne, sanasto, kielioppi | Täsmällisyys, rekisteri, kohderyhmä | Tyylinhallinta, nuanssit, retoriikka, vaikuttavuus |
| **Kuuntelu** | Pääajatus, yksityiskohdat, Aksentit | Implisiittiset viestit, vihjaukset, nopea puhe | Implisiittiset nuanssit, ironia, metaforat, nopein tempo |
| **Puhuminen** | Sujuvuus, selkeys, rekisteri | Täsmällisyys, argumentointi, nuanssit | Sujuvuus, vaikuttavuus, retoriikka, spontaanius |

### Itsarviointi (per moduuli)

| Moduuli | Itsearviointilomake | Kysymykset |
|---------|---------------------|------------|
| 0 | Strategia + tavoitteet | "Mitä haluan oppia?" "Miten mittaan edistymistä?" |
| 1 | Kielioppi-testit | "Osaanko muodostaa kaikki aikamuodot?" "Tunnistan epäsäännölliset verbit?" |
| 2 | B1-näyttö | "Pystynkö kirjoittamaan bugiraportin?" "Selviänkö stand-upissa?" |
| 3 | B2-näyttö | "Pystynkö kirjoittamaan teknisen raportin?" "Selviänkö kokouksessa?" |
| 4 | C1-näyttö | "Pystynkö kirjoittamaan päätösmuistion?" "Osaankö neuvotella?" |
| 5 | Puhe-näyttö | "Onko ääntämiseni ymmärrettävää?" "Osaankö pitää esityksen?" |
| 6 | C2-näyttö | "Pystynkö lukemaan C2-tekstejä?" "Osaankö neuvotella C2-tasolla?" |

---

## Suositeltu oppimispolku

### Vaihe 1: Perusta (viikot 1–2)
- Moduuli 0: Strategia, palautesilmukka, sanasto-opiskelu
- Moduuli 1.1–1.7: Peruskielioppi (A1→B1)
- **Tavoite**: Hallita perusrakenteet, pystyä muodostamaan lauseita

### Vaihe 2: Soveltaminen (viikot 3–5)
- Moduuli 1.8–1.10: Pikakertaukset, kertaus, epäsäännölliset verbit
- Moduuli 2: B1-vahvistaminen (työelämäkonteksti)
- **Tavoite**: Pystyä toimimaan B1-tasolla työelämässä

### Vaihe 3: B2-rakentaminen (viikot 6–9)
- Moduuli 3: B2-rakentaminen (sis. uudet 3.6, 3.7)
- **Tavoite**: Pystyä toimimaan B2-tasolla (kirjoittaminen, kokoukset, argumentointi)

### Vaihe 4: C1-saavuttaminen (viikot 10–13)
- Moduuli 4: C1-saavuttaminen (sis. uudet 4.6, 4.7)
- **Tavoite**: Pystyä toimimaan C1-tasolla (johtaminen, synteesi, täsmällisyys)

### Vaihe 5: Ääntäminen ja puhe (viikot 14–16)
- Moduuli 5: Ääntäminen + C2-kuuntelu/puhuminen (sis. uudet 5.4, 5.5)
- **Tavoite**: Ymmärrettävä ääntämisen, C2-tason kuuntelu/puhuminen

### Vaihe 6: C2-maailma (viikot 17–22)
- Moduuli 6: C2-jatko (8 oppituntia, sis. uudet 6.4–6.8)
- **Tavoite**: C2-tason itsenäinen toimijuus

### Vaihe 7: Arviointi ja jatko (viikko 23)
- Moduuli 7: CEFR-selvitys, viralliset kokeet, resurssit
- **Tavoite**: Itsearviointi, viralliseen kokeeseen valmius, jatkosuunnitelma

---

## Riskit

| Riski | Todennäköisyys | Vaikutus | Lieventävä toimenpide |
|-------|----------------|----------|------------------------|
| **C2-materiaalin laadun varmistaminen** | Korkea | C2-moduuli epäkattava | Rekrytoi C2-tason kieliasiantuntija tarkistamaan |
| **Front matter -korjausten laajuus** | Korkea | Validointi epäonnistuu | Automatisoi front matter -tarkistus, korjaa batchilla |
| **C2-suomen kielen laatu** | Korkea | Luottavuus | Rekrytoi kieliasiantuntija kirjoittamaan C2-tekstit |
| **Uusien lähteiden lisenssi** | Keskitaso | Julkaisu estetty | Varmista lisenssit ennen integrointia |
| **Front matter -korjausten laajuus (11 tiedostoa)** | Korkea | Aikaa vie | Automatisoi scriptillä |
| **Validointi MVP-lohkojen suhteen** | Korkea | Lista/koodiblokit hylätään | Muuta listat kappaleiksi/taulukoiksi ennen validointia |
| **Uusien lähteiden integrointi** | Keskitaso | Aikaa vie | Suunnittele integraatio vaiheittain |

---

## Työmääräarvio

| Tehtävä | Aika (h) | Huomio |
|---------|----------|--------|
| Front matter -korjaukset (11 tiedostoa) | 4 | Scriptilla automatisoitavissa |
| C2-tiedostojen suomen kielen kirjoittaminen uudelleen (3 tiedostoa) | 6 | Kieliasiantuntija |
| Uusien C2-lähteiden rekisteröinti (SRC-0002–SRC-0007) | 2 | Manuaalinen |
| Uusien oppituntien kirjoittaminen (9 uutta) | 27 | 3 h / oppitunti |
| Listojen/koodilohkojen muuntaminen kappaleiksi/taulukoiksi | 8 | 7 tiedostoa |
| C2-uusien oppituntien kirjoittaminen (5 kpl moduuli 6) | 15 | 3 h / oppitunti |
| Validointi & testaus | 4 | Iteratiivinen |
| MkDocs build & deploy | 1 | |
| **Yhteensä** | **~57 h** | ~1.5 viikkoa yksi kehittäjä + kieliasiantuntija |

---

## Hyväksyntä vaaditaan

Ennen toteutuksen aloittamista tarvitaan hyväksyntä seuraavista:

1. [ ] **Sisällön laajuus**: 41 oppituntia (aiemmin 32) hyväksytään
2. [ ] **C2-laajennus**: 5 uutta C2-oppituntia moduuliin 6 hyväksytään
3. [ ] **Lähteiden lisenssit**: Uudet lähteet (17 kpl) lisenssit tarkistettu ja hyväksytty
3. [ ] **Front matter -korjausmenetelmä**: Automatisoitu vs. manuaalinen
4. [ ] **Tekninen validointi**: MVP-lohkorajoitukset noudatetaan (listat → kappaleet/taulukot)
5. [ ] **Resurssit**: Kieliasiantuntija (C2-suomi) ja tekninen kirjoittaja varattavissa

---

*Tämä blueprint on valmis hyväksyntään. Seuraava vaihe: implementation-report.md toteutuksen jälkeen.*

---

**Luotu:** 9.12.2024  
**Versio:** 1.0  
**Tekijä:** Language Curriculum Architect (skill)
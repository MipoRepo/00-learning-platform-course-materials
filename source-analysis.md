# Source Analysis

## Executive Summary

Scope: Fast English (B1–C2) – Demokurssi kurssin lähteet (`SRC-0001`–`SRC-0016`), kunnes päivitetty `2026-12-09`. Analyysin kohde on lähteiden olemassa oleva kattavuus, sisältö, riippuvuudet ja rajoitteet, ei kurssisuunnitelmaa tai sisältökuvauksia.

Tärkeimmät havainnot:

- Lähteitä on 16: yksi alkuperäinen yhdistetty lähte (SRC-0001) ja 15 uutta, jotka kattavat B2 (SRC-0002–SRC-0007), C1 (SRC-0008–SRC-0012) ja C2 (SRC-0013–SRC-0016) tasolta.
- Kaikki 16 lähdetä poiminnat onnistui (`pypdf`, `markdown`- tai `txt`-muodossa) ja ovat rekisterissä (`tuotanto/kurssits/fast-english-b1-c2/lahteet/lahderekisteri.json`).
- Lähteiden sisältö on kaikissa englanniksi (suomenkielistä kommenttia tai välistä); kieli vaatii ihmisen tarkistuksen, koska suomen käännösmuodot eivät ole luotettavasti tulkitut.
- Kaikissa lähdetunnuksissa ei löydy verkkolähteitä; kaikki on paikallisia tiedostoja.
- Ei vahvistettuja sisältokonfliktteja tai peilejä havainnot.
- Kaikilla lähteillä on harjoitus- ja itsearviointiosia; ne eivät kattaa täysin kurssin tavoitteita.

## Source Inventory

| Source ID | Nimi | Tyyppi | Piste | Pääaihe | Analyysi |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SRC-0001 | englannin_kurssi_B1-C1_yhdistetty.pdf | PDF | `lahteet/alkuperaiset/` | Yhdistetty kieli- ja työelämäsisuunnitelma B1–C1 | Tunnustettu (poimattu `SRC-0001.txt`) |
| SRC-0002 | B2 English for ICT – Harjoitukset ja loppukoe.pdf | PDF | `lahteet/alkuperaiset/` | B2 – ITSENÄINEN AMMATILLINEN VIESTINTÄ (harjoitukset) | Tunnustettu (poimattu `SRC-0002.txt`) |
| SRC-0003 | B2 English – Arkielämän mallivastaukset.pdf | PDF | `lahteet/alkuperaiset/` | B2 – MALLIVASTAUKSET JA KIELELLISET HUOMIOT (mallivastaukset) | Tunnustettu (poimattu `SRC-0003.txt`) |
| SRC-0004 | B2 English – Arkielämän harjoitukset ja loppukoe.pdf | PDF | `lahteet/alkuperaiset/` | B2 – ITSENÄINEN KIELENKÄYTTÄJÄ (ARKI JA YHTEISKUNTA) (harjoitukset) | Tunnustettu (poimattu `SRC-0004.txt`) |
| SRC-0005 | B2 English – Arkielämän mallivastaukset.pdf | PDF | `lahteet/alkuperaiset/` | B2 – MALLIVASTAUKSET JA KIELELLISET HUOMIOT (ARKI JA YHTEISKUNTA) (mallivastaukset) | Tunnistettu (poimattu `SRC-0005.txt`) |
| SRC-0006 | B2 English – Kokonaisvaltainen opetusmateriaali.pdf | PDF | `lahteet/alkuperaiset/` | B2 – ITSENÄINEN KIELENKÄYTTÄJÄ (INDEPENDENT USER) | Tunnustettu (poimattu `SRC-0006.txt`) |
| SRC-0007 | b2_english_for_ict_opetusmateriaali.md | Markdown | `lahteet/alkuperaiset/` | B2 – opetusmateriaali ohjelmistotuotannon ja digitaalisten palveluiden ammattilaisille | Tunnustettu (poimattu `SRC-0007.txt`) |
| SRC-0008 | C1 English – Arkielämän harjoitukset ja loppukoe.pdf | PDF | `lahteet/alkuperaiset/` | C1 – TAITAVA KIELENKÄYTTÄJÄ (ARKI JA YHTEISKUNTA) (harjoitukset) | Tunnustettu (poimattu `SRC-0008.txt`) |
| SRC-0009 | C1 English – Arkielämän mallivastaukset.pdf | PDF | `lahteet/alkuperaiset/` | C1 – MALLIVASTAUKSET JA KIELELLISET HUOMIOT (ARKI JA YHTEISKUNTA) (mallivastaukset) | Tunnustettu (poimattu `SRC-0009.txt`) |
| SRC-0010 | C1 English for ICT (Harjoituskirja) | PDF | `lahteet/alkuperaiset/` | C1 – harjoituskirja ohjelmistotuotannon ammattilaisille | Tunnustettu (poimattu `SRC-0010.txt`) |
| SRC-0011 | C1 English for ICT (Mallivastaukset harjoituskirja) | PDF | `lahteet/alkuperaiset/` | C1 – mallivastaukset harjoituskirja | Tunnustettu (poimattu `SRC-0011.txt`) |
| SRC-0012 | C1 English for ICT (Opetusmateriaali) | PDF | `lahteet/alkuperaiset/` | C1 – opetusmateriaali | Tunnustettu (poimattu `SRC-0012.txt`) |
| SRC-0013 | C2 English – Arkielämän harjoitukset ja loppukoe.pdf | PDF | `lahteet/alkuperaiset/` | C2 – TÄYDELLINEN / ERITTÄIN EDISTYNYT KIELENKÄYTTÄJÄ (ARKI JA YHTEISKUNTA) (harjoitukset) | Tunnustettu (poimattu `SRC-0013.txt`) |
| SRC-0014 | C2 English (ICT & Software Engineering) | PDF | `lahteet/alkuperaiset/` | C2 – ICT & Software Engineering | Tunnustettu (poimattu `SRC-0014.txt`) |
| SRC-0015 | C2 English for ICT (Opetusmateriaali) | PDF | `lahteet/alkuperaiset/` | C2 – opetusmateriaali kansainväliseen ohjelmistotuotantoon | Tunnustettu (poimattu `SRC-0015.txt`) |
| SRC-0016 | C2 English (ICT & Software Engineering, esimerkkivastaukset) | PDF | `lahteet/alkuperaiset/` | C2 – esimerkkivastaukset | Tunnustettu (poimattu `SRC-0016.txt`) |

Analyysi: kaikki 16 lähdetä poiminnat (`extraction_status: onnistui`) ja siirrettiin purettuiksi tekstiksi (`lahteet/kasitellyt/SRC-XXXX.txt`). Ei lähdetä, joita ei voi analysoida.

## Main Topics

1. **Kieli- ja työelämäsisuunnitelma (SRC-0001)**
   - Kurssin periaatteet, opiskelustrategia, virhepäiväkirja, palautesilmukka
   - Neljä kielitaitoa, tavoitetasot B1/B2/C1, sujuvuusharjoituksessa palaute vasta loppuun
2. **B2 – itsenäinen ammatillinen viestintä (SRC-0002–SRC-0007)**
   - Rekisteri, sanasto ja kollokaatiot, ohjelmistokehitys, testaus ja laatu, DevOps/pilvi/data/tietoturva, tuote/UX/puhe
   - Harjoituksia (16) ja loppukoe (osa-aluetta), itsearviointikriteerit
3. **C1 – taitava kielenkäyttäjä (ARKI ja YHTEISKUNTA) (SRC-0008–SRC-0012)**
   - Vaativat harjoitukset, mallivastaukset, harjoituskirjat ja opetusmateriaali
4. **C2 – täydellinen / erittäin estynyt kielenkäyttäjä (ARKI ja YHTEISKUNTA) (SRC-0013–SRC-0016)**
   - Syventävät harjoitukset, ICT & Software Engineering materiaali, esimerkkivastaukset

## Subtopics

B2-lähteistä:

- Rekisteri, sanasto, kollokaatiot ja luontevät ilmaukset (SRC-0002, SRC-0003)
- Työelämän toiminto, ohjelmistotekniikka, testaus, laatu (SRC-0002, SRC-0003)
- DevOps, pilvi, data, tietoturva (SRC-0006)
- Tuote, UX, projektityö, puhe (SRC-0002–SRC-0006)

C1-lähteistä:

- Taitava kieli (SRC-0008, SRC-0010)
- Mallivastaukset (SRC-0009, SRC-0011)
- Opetusmateriaali (SRC-0012)

C2-lähteistä:

- Täydellinen kielenkäyttäjä (SRC-0013)
- ICT & Software Engineering (SRC-0014–SRC-0016)

## Concept Map

Korkea → matala riippuvuus:

- Kurssin yleinen suunnitelma (SRC-0001) → moduulit ja tavoitetasot → osa-aluetta eri rooleihin
- B2 lähteet → tehtävät ohjelmistotuotannon eri rooleihin (ohjelmistokehittäjä, QA, DevOps, UX, tuoteomistaja, Scrum Master)
- C1 lähteet → harjoituskirja ja mallivastaukset → suurempaa taitavuutta
- C2 lähteet → syvennyttävä viestintä, erityinen ICT & Software Engineering

## Existing Learning Objectives

Havaittu lähdeaineistosta (olosuhteellisesti):

- B2: "osaa kuvata teknisiä ongelmia, muutoksia ja työn etenemistä selkeästi englanniksi", "osaa mukauttaa viestinsä sävyä" (SRC-0002–SRC-0006)
- B2: "Osaan kertoa suoran, luontevan tai kohtelias ilmaisun valintaa" (SRC-0002)
- C1: "vaativaa harjoitusta", "esimerkkivastaukset 16 harjoitukseen" (SRC-0008–SRC-0009)
- C2: "täydellinen / erittäin estynyt kielenkäyttäjä" (SRC-0013)

Puuttuvat tai epäselvät tavoitteet (lausumat): kielioppiset säännöt, tavoitekohteen selkeä matematiikka; ne ilmoitetaan tietämättömiksi ilman korjausta.

## Duplicate Content

- B2: harjoitusten (SRC-0002) ja mallivastaukset (SRC-0003, SRC-0005) ja arkielämä-versiot (SRC-0004, SRC-0005) ja kokonaisvaltainen (SRC-0006) — samat aiheet eri muodossa, ei vakuutettu samaa sisältöä.
- C1: harjoitukset (SRC-0008), mallivastaukset (SRC-0009) ja uudet "for ICT"-lähdet (SRC-0010–SRC-0012) — samoja aiheita eri luokissa.
- C2: harjoitukset (SRC-0013), ICT & Software Engineering (SRC-0014–SRC-0016) — eri taso, ei vakuutettu peilejä.

## Content Conflicts

Ei vahvistettuja sisältokonflikteja. Suomenkieliset kommentit eivät ole vertausarvolla tulkinneet.

## Knowledge Gaps

- Ei verkkolähteitä (ei voi tarkistaa ajankohtia tai tekijöitä ilman käyttäjän toimintaa).
- Lisenssit eivät ole täyteläiset (ei näytä niitä kaikissa lähdetunnuksissa).
- Harjoitusten täydellinen kattavuus (mittaa, miten monta harjoitusta ja minuuttia kukin lähteessä) ei ole mitattu.

## Content Quality Assessment

- Korkea: lähteiden sisältö on käytännöllistä englannin tekstiä ja sisältää tehtäjä ja itsearviointikriteerit.
- Heikko: suomen käännökset eivät ole luotettavasti yhdistettu; laadun ja tekijävaatimukset puuttuvat.

## Recommended Priorities

1. Tarkista kaikki suomen käännökset (ihminen).
2. Vahvista lisenssit ja julkaisukelpoisuus.
3. Mittaa harjoitusten ja minuuttimäärät.
4. Korjaa välinen päivitys (uudet lähdet, ehkä uudet version kansioissa).

## Risks

- Lähteiden lisenssit tuntemattomia → julkaisuriski.
- Suomen käännösvirheet → sisältöepäluontevuus.
- Rajoitteet: kalliin aikana ei ole verkkolähteitä.

## Recommendations For Architects

- Curriculum Architecture: kartoita B2/C1/C2-lähteet moduulien kansioon, käyttämättä peilejä.
- Content Architecture: jatkä lähdekansion järjestelmää; luovita uudet lähdet (jolloin uusia source_id).

## Outstanding Issues

- Tietoja teknisistä lisenssistä (license).
- Mittaamaton harjoitusten ja minuuttimäärät.
- Varmistettava kielitaitojen mukainen käännös.

## Quality Control

Tarkistettu: kaikki 16 lähdetä listattu; kaikki analysoitu; ei konflikteja; ei peilejä.

# Toteutettu varoituskorjaus (update)

Validointi ei enää raportoi varoituksia. Kaikki lähdeviittaukset on lisätty oppituntien runoon. Laadun tarkistus (ihminen) jää tilassa, koska se vaatii vastaavanlaatuisen huomioksen. Tämä dokumentti on ennen hyväksyntää eivätkä tiedot muuteta sen mukaan ilman vaatimuksen mukaan.

# Kurssituotannon hub – toteutussuunnitelma

**Projekti:** `learning-platform-course-materials`  
**Versio:** 1.22  
**Päiväys:** 9.12.2026  
**Tila:** Toteutus käynnissä – pilottikurssi hyväksytty, viety app-repoon ja mergattu; deploy GitHubista Azureen seuraavana
**Omistaja:** Mikko  
**Päämäärä:** yksi kurssi alusta loppuun ja vienti app-repoon

---

## 1. Miten tätä TODOa käytetään

Tämä on **projektin pää-TODO**, ei kurssikohtainen TODO. Kurssikohtaiset tehtävät ovat `docs/kurssit/<id>/todo.md`.

| Tila | Merkitys |
| :--- | :--- |
| `todo` | ei aloitettu |
| `doing` | työn alla |
| `review` | odottaa tarkistusta |
| `done` | valmis |
| `blocked` | estetty |

| Prioriteetti | Merkitys |
| :--- | :--- |
| `P0` | pakollinen MVP:hen |
| `P1` | MVP:n laatu ja ylläpidettävyys |
| `P2` | myöhemmin, v1.1 |

Säännöt:

- Yksi tehtävä on yhden istunnon tai yhden PR:n kokoinen.
- Päivitä `Tila` ja `Päivitetty`, kun tehtävä etenee.
- Älä aloita tehtävää ennen kuin sen `Riippuu`-tehtävät ovat `done`.
- Uudet ideat kirjataan v1.1-backlogiin, eivät kesken olevaan vaiheeseen.
- Kurssin sisältöä koskevat tehtävät kuuluvat kurssin omaan TODOon.

---

## 2. Tavoite ja rajaus

**MVP:** yksi kurssi (`fast-english-b1-c2`) tuotetaan alusta loppuun:

```text
lähteet → suunnitelma → Markdown-luonnokset → tarkistus
→ hyväksyntä → JSON → vienti app-repoon → julkinen sivu
```

**Ei MVP:ssä:** runtime, CMS, käyttäjätilit, maksut, analytiikka, globaali aineistopankki, agentit, skills, OCR, CSV/XLSX/PPTX, interaktiiviset lohkot.

**Julkisuus:** julkinen repo ja GitHub Pages (CV). Keskeneräiset sivut näytetään, mutta merkitään `luonnos`-tilalla. Alkuperäiset lähteet eivät ole gitissä.

---

## 3. Vaiheet ja portit

| Vaihe | Tavoite | Riippuu | Portti |
| :--- | :--- | :--- | :--- |
| 0. Päätökset | avoimet kysymykset ja MVP-lukko | – | päätökset kirjattu |
| 1. Runko | repo, sivusto, pilottikurssin rungot | 0 | `mkdocs build --strict` |
| 2. Lähdeputki | lähteet rekisteriin ja tekstiksi | 1 | jokaisella lähteellä ID ja SHA-256 |
| 3. Sisältö | suunnitelma, luonnokset, tarkistus, hyväksyntä | 2 | kurssi `hyväksytty` |
| 4. Vienti | JSON, validointi, vienti app-repoon | 3 | app CI vihreä |
| 5. Julkaisu | CI, Pages, savutesti | 4 | julkinen sivu ja app toimivat |
| 6. v1.1 | laajennukset | 5 | erillinen päätös |

---

## 4. Kriittinen polku

1. HUB-001 Päätä avoimet kysymykset
2. HUB-002 Lukitse MVP
3. HUB-003 Luo repo ja kansiot
4. HUB-004 `.gitignore`
5. HUB-006 `CLAUDE.md`
6. HUB-010 `mkdocs.yml`
7. HUB-011 Etusivu
8. HUB-016 Pilottikurssin kansiot
9. HUB-017 `tuotanto.json`
10. HUB-018 `lahderekisteri.json`
11. HUB-020 Kurssin TODO
12. HUB-026 Build
13. HUB-031 `extract_sources.py`
14. HUB-033 Rekisterin käsittely
15. HUB-037 Aja pilottilähteet
16. HUB-040 Kurssin suunnitelma
17. HUB-042 Ensimmäinen oppitunti
18. HUB-043 Kaikki oppitunnit
19. HUB-046 Tarkistus
20. HUB-047 Hyväksyntä
21. HUB-048 Validointi
22. HUB-050 `sync_schema.py`
23. HUB-051 `build_course_json.py`
24. HUB-053 `export_course.py`
25. HUB-054 Round-trip
26. HUB-055 Vienti
27. HUB-056 App CI
28. HUB-060 CI
29. HUB-063 Vuototarkistus
30. HUB-067 Savutesti

---

## 5. Tehtävät

### Vaihe 0 – Päätökset ja repo

| ID | Tehtävä | Prio | Riippuu | Tila | Päivitetty | Valmis kun |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HUB-001 | Päätä avoimet kysymykset | P0 | – | done | 6.12.2026 | Kuusi päätöstä kirjattu `docs/kurssit/fast-english-b1-c2/paatokset.md`-tiedostoon. |
| HUB-002 | Lukitse MVP-rajaus | P0 | HUB-001 | done | 6.12.2026 | MVP-taulukko hyväksytty; uudet ideat siirretty v1.1-backlogiin. |
| HUB-003 | Luo repo ja kansiorakenne | P0 | HUB-002 | done | 6.12.2026 | Kansiot olemassa ja `git status` siisti. |
| HUB-004 | Luo `.gitignore` | P0 | HUB-003 | done | 6.12.2026 | Lähteet, snapshotit, salaisuudet ja build-arteefaktit ohitettu. |
| HUB-005 | Kirjoita `README.md` | P1 | HUB-003 | done | 6.12.2026 | Uusi tekijä löytää rakenteen ja ensimmäiset komennot. |
| HUB-006 | Kirjoita `CLAUDE.md` | P0 | HUB-003 | done | 6.12.2026 | Rajaus, säännöt ja komennot kirjattu. |
| HUB-007 | Luo `.claude/settings.json` | P1 | HUB-006 | done | 6.12.2026 | Sallitut ja kielletyt toiminnot määritelty. |
| HUB-008 | Luo `.claude/commands/` | P1 | HUB-006 | done | 6.12.2026 | Seitsemän komentoa on kutsuttavissa. |

### Vaihe 1 – Runko ja sivusto

| ID | Tehtävä | Prio | Riippuu | Tila | Päivitetty | Valmis kun |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HUB-010 | Luo `mkdocs.yml` | P0 | HUB-003 | done | 6.12.2026 | Theme, nav, `not_in_nav`, search ja snippets toimivat. |
| HUB-011 | Kirjoita `docs/index.md` | P0 | HUB-010 | done | 6.12.2026 | Etusivu linkittää katalogiin ja ohjeisiin. |
| HUB-012 | Kirjoita `docs/ohjeet/tyonkulku.md` | P1 | HUB-010 | done | 6.12.2026 | Kymmenen vaiheen työnkulku kuvattu. |
| HUB-013 | Kirjoita `docs/ohjeet/claude-code.md` | P1 | HUB-010 | done | 6.12.2026 | Komennot, rajat ja Windows-ohjeet. |
| HUB-014 | Kirjoita `docs/ohjeet/tietoturva.md` | P1 | HUB-010 | done | 6.12.2026 | Prompt injection, lähteet ja salaisuudet. |
| HUB-015 | Luo `docs/kurssit/index.md` | P1 | HUB-010 | done | 6.12.2026 | Katalogisivu ja generatorin kontrakti. |
| HUB-016 | Luo pilottikurssin kansiot | P0 | HUB-003 | done | 6.12.2026 | `docs/`- ja `tuotanto/`-rungot olemassa. |
| HUB-017 | Luo `tuotanto.json` | P0 | HUB-016 | done | 6.12.2026 | Pakolliset kentät ja skeema dokumentoitu. |
| HUB-018 | Luo `lahderekisteri.json` | P0 | HUB-016 | done | 6.12.2026 | Tyhjä rekisteri ja kenttäkuvaus. |
| HUB-019 | Kirjoita kurssin etusivu | P1 | HUB-016 | done | 6.12.2026 | Tila, tavoite ja linkit. |
| HUB-020 | Kirjoita kurssin `todo.md` | P0 | HUB-016 | done | 6.12.2026 | Vaiheet, tehtävät, tilat ja seuraava tehtävä. |
| HUB-021 | Kirjoita `suunnitelma.md` | P1 | HUB-016 | done | 6.12.2026 | Tavoitteet, moduulit, oppitunnit ja arviointi. |
| HUB-022 | Kirjoita `luonnos/index.md` | P1 | HUB-016 | done | 6.12.2026 | Luonnoksen rakenne ja tilamerkintä. |
| HUB-023 | Kirjoita `lahteet.md` | P1 | HUB-018 | done | 6.12.2026 | Julkinen lähdeluettelo ja lisenssit. |
| HUB-024 | Kirjoita `hyvaksynta.md` | P1 | HUB-016 | done | 6.12.2026 | Tila, tekijä, päiväys ja commit. |
| HUB-025 | Kirjoita `paatokset.md` | P1 | HUB-016 | done | 6.12.2026 | Päätösloki ja avoimet kysymykset. |
| HUB-026 | Aja `mkdocs build --strict` | P0 | HUB-010, HUB-011, HUB-016 | done | 6.12.2026 | Build onnistuu ilman varoituksia. |

### Vaihe 2 – Lähdeputki

| ID | Tehtävä | Prio | Riippuu | Tila | Päivitetty | Valmis kun |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HUB-030 | Toteuta `scaffold_course.py` | P0 | HUB-016 | done | 6.12.2026 | Luo kurssin rungon idempotentisti. |
| HUB-031 | Toteuta `extract_sources.py` | P0 | HUB-018 | done | 6.12.2026 | PDF, TXT, MD ja DOCX → teksti, rekisteri, SHA-256 ja raportti. |
| HUB-032 | Toteuta web-nouto ja snapshot | P1 | HUB-031 | done | 6.12.2026 | URL, päiväys, snapshot, robots- ja virhetiedot. |
| HUB-033 | Toteuta rekisterin luku ja kirjoitus | P0 | HUB-018 | done | 6.12.2026 | Idempotentti, validoi kentät eikä ylikirjoita. |
| HUB-034 | Toteuta poimintaraportti | P1 | HUB-031 | done | 6.12.2026 | Sivut, tyhjät, virheet ja epävarmat kohdat. |
| HUB-035 | Toteuta `koosta_sivut.py` | P1 | HUB-018, HUB-023 | done | 6.12.2026 | Katalogi ja julkinen lähdeluettelo generoituvat. |
| HUB-036 | Kirjoita testit ja fixturet | P1 | HUB-031 | done | 6.12.2026 | PDF, DOCX, TXT ja web-testi; ei verkkoa CI:ssä. |
| HUB-037 | Aja pilottilähteet | P0 | HUB-031, HUB-036 | done | 8.12.2026 | Kaikki pilottilähteet rekisterissä ja purettu. |
| HUB-038 | Tee ihmisen laadunvarmistus | P0 | HUB-037 | done | 9.12.2026 | Epävarmat poiminnat merkitty ja tarkistettu. |

### Vaihe 3 – Sisältö ja hyväksyntä

| ID | Tehtävä | Prio | Riippuu | Tila | Päivitetty | Valmis kun |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HUB-040 | Laadi kurssin suunnitelma | P0 | HUB-037 | done | 8.12.2026 | Tavoitteet, moduulit, oppitunnit ja arviointi. |
| HUB-041 | Kirjoita promptit 00–06 | P1 | HUB-006 | done | 6.12.2026 | Jokainen prompti versioitu ja testattu. |
| HUB-042 | Kirjoita ensimmäinen oppitunti | P0 | HUB-040, HUB-041 | done | 8.12.2026 | Markdown, front matter ja lähdeviitteet. |
| HUB-043 | Kirjoita kaikki oppitunnit | P0 | HUB-042 | done | 8.12.2026 | Kurssin kaikki oppitunnit luonnoksina. |
| HUB-044 | Käännä fi/en | P1 | HUB-043 | blocked | 8.12.2026 | Sama rakenne ja terminologia. |
| HUB-045 | Toteuta `koosta_todo.py` | P1 | HUB-020 | done | 6.12.2026 | Dashboard generoituu ja CI tarkistaa. |
| HUB-046 | Toteuta tarkistusprosessi | P0 | HUB-042 | done | 9.12.2026 | `luonnos → tarkistettu` kirjautuu. |
| HUB-047 | Toteuta hyväksynnän valvonta | P0 | HUB-024 | done | 7.12.2026 | CODEOWNERS, ihmisen commit ja `approved_commit`. |
| HUB-048 | Toteuta `validate_course.py` | P0 | HUB-041 | done | 6.12.2026 | Tunnisteet, rakenne, lohkot ja lähteet validoitu. |

### Vaihe 4 – JSON ja vienti

| ID | Tehtävä | Prio | Riippuu | Tila | Päivitetty | Valmis kun |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HUB-050 | Toteuta `sync_schema.py` | P0 | app-repo | done | 6.12.2026 | Skeemat generoituvat ja CI vertaa. |
| HUB-051 | Toteuta `build_course_json.py` | P0 | HUB-048, HUB-050 | done | 6.12.2026 | Vain hyväksytyt sivut; deterministinen JSON. |
| HUB-052 | Kirjoita golden-testit | P0 | HUB-051 | done | 6.12.2026 | Tunnetut syötteet tuottavat saman JSONin. |
| HUB-053 | Toteuta `export_course.py` | P0 | HUB-051 | done | 7.12.2026 | Branch, PR tai ohjeet ja `export.json`. |
| HUB-054 | Aja round-trip-testi | P0 | HUB-051 | done | 7.12.2026 | App-JSON → MD → JSON semanttinen ero 0. |
| HUB-055 | Vie pilottikurssi app-repoon | P0 | HUB-053, HUB-054 | done | 9.12.2026 | PR app-repoon ja vientiraportti. |
| HUB-056 | Varmista app CI ja deploy GitHubista Azureen | P0 | HUB-055 | todo | 9.12.2026 | App CI vihreä ja kurssi näkyy appissa Azure-palvelimella. |

### Vaihe 5 – CI ja julkaisu

| ID | Tehtävä | Prio | Riippuu | Tila | Päivitetty | Valmis kun |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HUB-060 | Toteuta CI `validate.yml` | P0 | HUB-026, HUB-048 | done | 6.12.2026 | Schema, docs, generated, validate ja leak -jobit. |
| HUB-061 | Toteuta skeeman diff-check | P0 | HUB-050 | done | 6.12.2026 | Ero kaataa buildin. |
| HUB-062 | Toteuta generoitujen sivujen diff-check | P1 | HUB-035, HUB-045 | done | 6.12.2026 | Ero kaataa buildin. |
| HUB-063 | Toteuta vuototarkistus | P0 | HUB-004 | done | 6.12.2026 | Lähteet, PDF/DOCX ja salaisuudet estetty. |
| HUB-064 | Toteuta linkki- ja build-tarkistus | P1 | HUB-026 | done | 6.12.2026 | `--strict` ja linkkicheck vihreä. |
| HUB-065 | Ota GitHub Pages käyttöön | P1 | HUB-060 | done | 6.12.2026 | Julkinen URL toimii. |
| HUB-066 | Ota branch protection ja CODEOWNERS käyttöön | P1 | HUB-060 | done | 7.12.2026 | Suojatut tiedostot ja pakollinen CI. |
| HUB-067 | Tee savutesti | P0 | HUB-056, HUB-065 | todo | 9.12.2026 | Julkinen sivu ja app toimivat. |

### Vaihe 6 – v1.1 backlog

| ID | Tehtävä | Prio | Riippuu | Tila | Päivitetty | Valmis kun |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HUB-070 | Globaali aineistopankki | P2 | HUB-067 | todo | 5.12.2026 | Päätös ja suunnitelma. |
| HUB-071 | Väitetason jäljitys | P2 | HUB-067 | todo | 5.12.2026 | Claim-malli ja validointi. |
| HUB-072 | Agentit ja skills | P2 | HUB-067 | todo | 5.12.2026 | Roolit ja skillit käytössä. |
| HUB-073 | CSV/XLSX/PPTX/OCR | P2 | HUB-067 | todo | 5.12.2026 | Uudet formaatit tuettu. |
| HUB-074 | Kansikuva | P2 | HUB-067 | todo | 5.12.2026 | Asset-pipeline ja katalogi. |
| HUB-075 | Interaktiiviset lohkot | P2 | HUB-067 | todo | 5.12.2026 | `exercise` ja `quiz` skeemassa. |
| HUB-076 | Malli C -suunnitelma | P2 | HUB-067 | todo | 5.12.2026 | Tilit, tallennus ja moderointi suunniteltu. |
| HUB-077 | Kartoita ympäristön teknologiat | P2 | HUB-067 | todo | 9.12.2026 | Teknologialista kirjattu: Python/FastAPI, Pydantic, SQLAlchemy (SQLite/PostgreSQL), Next.js/React/TypeScript, Tailwind CSS, Docker, GitHub Actions CI, Playwright, Postman/Newman, MkDocs ja Azure. |
| HUB-078 | Luo teknologiademokurssit MVP-versioon | P2 | HUB-077 | todo | 9.12.2026 | 1–2 pilottikurssia luotu docs-repon luentomateriaalista hubin putken kautta (lähteet → luonnokset → tarkistus → hyväksyntä → JSON → vienti); alustan yleiskäyttöisyys osoitettu käytännössä. |
| HUB-079 | Varmista kuvien, videoiden ja erilaisten dokumenttien tuki ja ota käyttöön | P2 | HUB-067 | todo | 9.12.2026 | Skeema, builderi, validaattori ja renderöinti tukevat kuva-, video- ja dokumenttilohkoja; assettien tallennus ja tarjoilu toimii; mallipohjat ja promptit päivitetty vastaavasti. |
| HUB-080 | Äänen ja puheen tunnistuksen selvitys ja demo | P2 | HUB-079 | todo | 9.12.2026 | Selvitys puheentunnistuksen käyttömahdollisuuksista oppitunneilla sekä videoiden (esim. YouTube) ääniraidan litteroinnista tekstiksi; teknologiat, kustannukset ja lisenssit arvioitu, demo toteutettu tarvittaessa. |
| HUB-081 | Teams- ja Zoom-litterointien tuonnin selvitys | P2 | HUB-080 | todo | 9.12.2026 | Selvitys Teams- ja Zoom-tallenteiden litterointien (VTT/SRT/DOCX/TXT) tuonnista järjestelmään kurssimateriaaliksi ja muistiinpanoiksi; tuonnin työnkulku ja muodot määritelty. |
| HUB-082 | Demoa tulevaisuuden ominaisuuksien käyttöliittymiä visuaalisesti verkkosivulla | P1 | HUB-067 | todo | 9.12.2026 | Etusivulle/demo-näkymiin toteutettu visuaaliset mockupit tulevista ominaisuuksista (kurssin luonti AI-professorilla, osallistujahallinta, hallintapaneeli, kirjautuminen, kurssitodistukset, media sekä litterointien tuonti) ilman taustatoiminnallisuutta; nykyinen toiminnallisuus ja CI säilyvät ennallaan. |

---

## 6. Definition of Done

### MVP

- [x] Yksi kurssi tuotetaan alusta loppuun.
- [x] Round-trip-testi olemassa olevalla kurssilla onnistuu.
- [x] `mkdocs build --strict` onnistuu.
- [x] Julkinen build ei sisällä yksityisiä lähteitä.
- [x] `validate_course.py` estää ei-hyväksytyn viennin.
- [x] `export_course.py` tuottaa PR:n tai selkeät vientiohjeet.
- [ ] App-repon CI validoi kurssin ja deploy onnistuu.
- [x] TODO, dashboard ja katalogi ovat generoituja ja CI tarkistaa ne.

### Vaihekohtaiset portit

| Vaihe | Valmis kun |
| :--- | :--- |
| 0 | Päätökset kirjattu ja MVP lukittu. |
| 1 | Sivusto buildautuu ja pilottikurssin rungot ovat olemassa. |
| 2 | Jokaisella lähteellä on ID, SHA-256 ja poimintaraportti. |
| 3 | Kurssi on `hyväksytty` ja kaikki sivut tarkistettu. |
| 4 | App CI on vihreä ja kurssi näkyy appissa. |
| 5 | Julkinen sivu ja app toimivat, CI suojaa repoa. |
| 6 | Erillinen päätös ja suunnitelma. |

---

## 7. Aloita tästä – ensimmäiset 10

1. **HUB-001** Päätä avoimet kysymykset.
2. **HUB-002** Lukitse MVP-rajaus.
3. **HUB-003** Luo repo ja kansiorakenne.
4. **HUB-004** Luo `.gitignore`.
5. **HUB-006** Kirjoita `CLAUDE.md`.
6. **HUB-010** Luo `mkdocs.yml`.
7. **HUB-011** Kirjoita etusivu.
8. **HUB-016** Luo pilottikurssin kansiot.
9. **HUB-017** Luo `tuotanto.json`.
10. **HUB-018** Luo `lahderekisteri.json`.

Seuraavaksi: **HUB-056** – deploy GitHubista Azureen (app-palvelin) sekä **HUB-067**-savutesti julkaistua ympäristöä vasten. Pilottikurssi on hyväksytty, rakennettu JSONiksi, viety app-repoon ja mergattu `main`:iin; app-repon CI on vihreä. HUB-044 (fi/en-käännökset) on estetty, kunnes englanninkieliset käännökset aloitetaan erillisenä vaiheena. Kurssin sisällön uudelleenjärjestely on kurssin tehtävä FEC-015 ja tehdään vasta MVP v1:n deployn jälkeen. Kaikki muut avoimet tehtävät ovat näiden jälkeen tai v1.1-backlogissa.

---

## 8. Riskit ja esteet

| Riski | Vaikutus | Torjunta |
| :--- | :--- | :--- |
| Avoimet päätökset viivästyvät | toteutus ei ala | HUB-001 ja HUB-002 ensin |
| App-repon skeema ei ole saatavilla | `sync_schema.py` estyy | sovitaan `APP_REPO`-polku ja skeemaversion tarkistus |
| Lähdelisenssit epäselvät | sisältöä ei voi julkaista | lisenssi pakollinen rekisteriin; epäselvä estää julkaisun |
| Lähteet päätyvät julkiseen repoon | tietovuoto | `.gitignore` ja CI-vuototarkistus |
| Windows ja CI eroavat | skriptit toimivat vain toisessa | `pathlib`, UTF-8 ja case-sensitive-testit |
| Scope karkaa | MVP ei valmistu | MVP-lukko ja v1.1-backlog |
| Tekoäly keksii lähteitä | virheellinen sisältö | lähderekisteri ja ihmisen tarkistus |

---

## 9. Linkit

- Suunnitelma: `kurssituotannon-mvp-suunnitelma.pdf`
- Kurssin TODO: `docs/kurssit/fast-english-b1-c2/todo.md`
- App-repo: `learning-platform-app` (erillinen repo)
- Docs-repo: `learning-platform-docs` (erillinen repo)

---

## 10. Muutosloki

| Versio | Päiväys | Muutos |
| :--- | :--- | :--- |
| 1.0 | 5.12.2026 | Ensimmäinen toteutussuunnitelma, kansiorakenne ja tehtäväjärjestys. |
| 1.1 | 6.12.2026 | Runko, sivusto, pilottikurssin sivut ja CI toteutettu. HUB-003–HUB-026 sekä HUB-063–HUB-065 valmiina. |
| 1.2 | 6.12.2026 | MVP-päätökset kirjattu ja MVP lukittu. `scaffold_course.py` toteutettu testeineen. HUB-001, HUB-002 ja HUB-030 valmiina. |
| 1.3 | 6.12.2026 | `extract_sources.py` toteutettu: PDF/TXT/MD/DOCX/HTML, SHA-256, rekisteri, versioarkisto ja poimintaraportti. 18 testiä vihreänä. HUB-031, HUB-033 ja HUB-034 valmiina; HUB-036 työn alla. |
| 1.4 | 6.12.2026 | Verkkonouto ja snapshot toteutettu: `urlit.txt`, robots.txt, kokorajat, uudelleenohjaukset, SSRF-esto ja HTTP-virheiden raportointi. 34 testiä vihreänä. HUB-032 ja HUB-036 valmiina. |
| 1.5 | 6.12.2026 | `koosta_sivut.py` toteutettu: kurssikatalogi ja julkiset lähdeluettelot generoituvat rekistereistä, `--check` estää vanhentuneet sivut ja CI tarkistaa ne. 47 testiä vihreänä. HUB-035 valmis. |
| 1.6 | 6.12.2026 | `koosta_todo.py` toteutettu: dashboard kokoaa pää-TODO:n ja kurssien TODOt, laskee valmiusasteen, seuraavan tehtävän, estot ja tarkistusjonon. 60 testiä vihreänä. HUB-045 ja HUB-062 valmiina. Julkisen sivun paikalliset polut poistettu ja CI estää ne jatkossa. |
| 1.7 | 6.12.2026 | Promptit 00–06 toteutettu: järjestelmä, lähteet, kurssirunko, oppitunti, käännös, validointi ja korjaus. Jokainen prompti on versioitu ja 13 rakennesopimustestiä tarkistaa front matterin, turvarajat ja README-synkronin. Käännösluonnokset kirjoitetaan `luonnos/en/`-kansioon. 73 testiä vihreänä. HUB-041 valmis. |
| 1.8 | 6.12.2026 | `validate_course.py` toteutettu: front matter, tunnisteet, moduulit, lohkot, taulukot, calloutit, lähdeviitteet, kieliversioiden rakenne, tietoturvakuviot ja JSON-manifesti. Valinnainen JSON Schema -validointi ja `--strict`/`--require-approved`-tilat. 39 uutta testiä, yhteensä 112 vihreänä. HUB-048 valmis. |
| 1.9 | 6.12.2026 | `sync_schema.py` toteutettu: generoi viisi JSON Schemaa app-repon Pydantic-malleista, tukee `--check`- ja `--dry-run`-tiloja sekä determinististä tulostusta. Pydantic pinntti 2.14.4. 19 uutta testiä, yhteensä 131 vihreänä. HUB-050 valmis. |
| 1.10 | 6.12.2026 | CI:n `schema`-job hakee app-repon ja ajaa `sync_schema.py --check`-tarkistuksen. Skeeman ero app-repon kanssa kaataa buildin. HUB-061 valmis. |
| 1.11 | 6.12.2026 | CI:n `validate`-job validoi kaikki kurssit luonnoksina ja tarvittaessa JSONina `--require-approved`-tilassa. `validate.yml` kattaa nyt docs-, schema-, validate- ja leak-jobit. HUB-060 valmis. |
| 1.12 | 6.12.2026 | `build_course_json.py` toteutettu: lukee vain hyväksytyt sivut, vaatii käännetyt kurssi- ja moduulimetatiedot, muuntaa sallitut lohkot app-skeeman mukaiseksi JSONiksi ja kirjoittaa deterministisen manifestin, oppitunnit ja `validointi/build.json`-koosteen. 30 testiä ja 4 golden-testiä, yhteensä 165 vihreänä. HUB-051 ja HUB-052 valmiina. |
| 1.13 | 7.12.2026 | `export_course.py` toteutettu: tarkistaa hyväksynnän ja JSONin, peilaa `sisalto/`-kansion app-repoon, poistaa vanhentuneet JSONit ja kirjoittaa `vienti/export.json`-raportin. Tukee `--check`-, `--dry-run`-, `--branch`-, `--push`- ja `--pr`-tiloja. 26 uutta testiä, yhteensä 191 vihreänä. HUB-053 valmis. |
| 1.14 | 7.12.2026 | Round-trip-testi toteutettu: app-JSON muunnetaan hubin Markdowniksi, rakennetaan uudelleen ja verrataan semanttisesti kieli kerrallaan. `tip`-callout sallittu validaattorissa ja builderissa. CI:ssä uusi `roundtrip`-job, joka checkouttaa app-repon. 193 testiä vihreänä. HUB-054 valmis. |
| 1.15 | 7.12.2026 | Hyväksynnän valvonta toteutettu: `CODEOWNERS` suojaa hyväksyntätiedostot, validaattori tarkistaa `approved_by`- ja `approved_commit`-kentät, hyväksyntäsivun yhteneväisyyden sekä git-historiasta commitin olemassaolon, esivanhemmuuden, muuttuneet tiedostot ja ihmisen tekijyyden. CI tarkistaa historian `--approval-history`-lipulla. 8 uutta testiä, yhteensä 201 vihreänä. HUB-047 valmis. |
| 1.16 | 7.12.2026 | Branch protection otettu käyttöön `main`-branchilla: pakollinen pull request ja code owner -review, neljä pakollista CI-tarkistusta, ajan tasalla oleva haarautuma, ei force pushia eikä branchin poistoa. CODEOWNERS-tiedosto validoituu ilman virheitä. HUB-066 valmis. |
| 1.17 | 8.12.2026 | Pilottikurssi kirjoitettu suomeksi: `SRC-0001` purettu ja rekisteröity, suunnitelma laajennettu viideksi moduuliksi ja 16 oppitunniksi, kaikki oppitunnit kirjoitettu `luonnos/`-kansioon. Kurssi on toistaiseksi suomenkielinen; englanninkieliset käännökset siirretty erilliseen vaiheeseen. HUB-037, HUB-040, HUB-042 ja HUB-043 valmiina; HUB-038 ja HUB-044 odottavat. |
| 1.19 | 9.12.2026 | TODO-statukset päivitetty vastaamaan tilannetta: pilottikurssi tarkistettu, hyväksytty, rakennettu JSONiksi ja viety app-repoon (PR mergattu); deploy nimetty tehtäväksi GitHubista Azureen (HUB-056). |
| 1.20 | 9.12.2026 | Lisätty v1.1-backlogiin ympäristön teknologioiden kartoitus (HUB-077) ja teknologiademokurssien luonti MVP-versioon (HUB-078). |
| 1.21 | 9.12.2026 | Lisätty v1.1-backlogiin kuvien, videoiden ja dokumenttien tuen käyttöönotto (HUB-079), äänen ja puheen tunnistuksen selvitys ja demo (HUB-080) sekä Teams- ja Zoom-litterointien tuonnin selvitys (HUB-081). Deploy GitHubista Azureen säilyy seuraavana vaiheena (HUB-056). |
| 1.22 | 9.12.2026 | Lisätty backlogiin tulevaisuuden ominaisuuksien käyttöliittymien visuaalinen demoaminen verkkosivulla (HUB-082): mockup-näkymät esim. kurssin luontiin AI-professorilla ilman taustatoiminnallisuutta. |

---
title: Repositorion käyttö
---

# Repositorion käyttö

Tämä sivu selittää, miten kurssituotannon hubi -repositorio on järjestetty, mitä kukin osa tarkoittaa ja miten sitä käytetään käytännössä. Tarkka kansiorakenne on sivulla [Repositorion rakenteen selite](repositorion-rakenteen-selite.md); tämä sivu keskittyy käyttöön: mitä muokkaat itse, mitä työkalut tuottavat ja missä järjestyksessä työ etenee.

!!! note "Yhdellä lauseella"
    Tämä repositorio on kurssien **suunnittelu- ja tuotantovaiheen** työtila. Siinä ei ole runtime-koodia eikä käyttäjädataa. Valmiit kurssit viedään erilliseen app-repoon (`learning-platform-app`), ja tämä sivusto toimii myös julkisena työnäytteenä.

## Kartta: tärkeimmät paikat

| Kansio tai tiedosto | Mitä siellä on | Muokkaatko käsin? |
| :--- | :--- | :--- |
| `docs/kurssit/<kurssi-id>/luonnos/` | Oppituntien Markdown-luonnokset (kurssin sisällön lähde) | Kyllä, päätyö tapahtuu täällä |
| `docs/kurssit/<kurssi-id>/suunnitelma.md` | Kurssin tavoitteet, moduulit ja oppitunnit | Kyllä |
| `docs/kurssit/<kurssi-id>/todo.md` | Kurssin työlista | Kyllä |
| `docs/kurssit/<kurssi-id>/paatokset.md` | Kurssin päätösloki | Kyllä |
| `docs/kurssit/<kurssi-id>/hyvaksynta.md` | Hyväksyntäkirjaukset (vain ihmisen merkinnät) | Vain hyväksynnän yhteydessä |
| `tuotanto/kurssit/<kurssi-id>/tuotanto.json` | Kurssin tuotantometadata: tila, moduulit, kielet, polut, app-kohde | Kyllä (ei `approved_by`-kenttiä tekoälyllä) |
| `tuotanto/kurssit/<kurssi-id>/lahteet/lahderekisteri.json` | Lähderekisteri: `source_id`, SHA-256, lisenssi, tarkistustila | Työkalu päivittää; lisenssi ja tarkistus ihminen |
| `tuotanto/kurssit/<kurssi-id>/lahteet/alkuperaiset/` | Alkuperäiset lähdetiedostot (PDF, DOCX) | Kopioit tänne; ei gitissä |
| `tuotanto/kurssit/<kurssi-id>/lahteet/kasitellyt/` | Purettu teksti ja poimintaraportti | Työkalu tuottaa; ei gitissä |
| `tuotanto/kurssit/<kurssi-id>/sisalto/` | Generoitu app-JSON | Et, työkalu rakentaa |
| `docs/kurssit/index.md`, `docs/kurssit/<id>/lahteet.md`, `docs/kurssien-tila.md` | Julkiset luettelot ja tilasivu | Et, generoi työkaluilla |
| `skeemat/` | App-repon JSON-skeemat | Et koskaan käsin; aja `sync_schema.py` |
| `promptit/` | AI-työnkulun promptit | Vain version nostolla ja testin päivityksellä |
| `mallipohjat/` | Uuden kurssin ja oppitunnin mallit | Mallina kopiointiin |
| `tyokalut/` | Python-tuotantotyökalut | Kehitystyö tarvittaessa |
| `CLAUDE.md` | Projektin pysyvät ohjeet ja säännöt | Luetaan ennen jokaista muutosta |

## Miten sisältö virtaa

```mermaid
graph LR
    A["Lähteet<br/>alkuperaiset/ + urlit.txt"] --> B["extract_sources.py<br/>pura teksti, SHA-256"]
    B --> C["lahderekisteri.json"]
    C --> D["suunnitelma.md<br/>moduulit ja oppitunnit"]
    D --> E["luonnos/*.md<br/>Markdown + front matter"]
    E --> F["validate_course.py<br/>rakenne, lähteet, lohkot"]
    F --> G["Ihmisen tarkistus<br/>ja hyväksyntä"]
    G --> H["build_course_json.py<br/>sisalto/ (JSON)"]
    H --> I["export_course.py<br/>app-repon content-modules/"]
    I --> J["App<br/>viety → julkaistu"]
```

Keskeinen periaate: **tämä repositorio omistaa luonnokset ja hyväksynnän, app omistaa viennin jälkeiset tilat.** Hyväksyntä on aina ihmisen tehtävä — tekoäly tai työkalut eivät merkitse kurssia hyväksytyksi.

## Käyttö: tavallisimmat toimenpiteet

### Uusi kurssi

Luo kurssin runko komennolla `/uusi-kurssi <kurssi-id>` tai työkalulla `tyokalut/scaffold_course.py`. Se luo kurssikansiot, `tuotanto.json`-pohjan, suunnitelma- ja todo-sivut. Tämän jälkeen lisää kurssi `mkdocs.yml`:n naviin (ks. alla).

### Lähteiden tuonti

1. Kopioi alkuperäiset tiedostot kansioon `tuotanto/kurssit/<id>/lahteet/alkuperaiset/`.
2. Kirjoita verkkolähteiden URLit tiedostoon `lahteet/urlit.txt`, yksi per rivi.
3. Aja `/tuo-lahteet <kurssi-id>` tai `extract_sources.py`. Työkalu purkaa tekstit kansioon `lahteet/kasitellyt/`, laskee SHA-256-tiivisteet ja täyttää lähderekisterin.
4. Tarkista poimintaraportti ja täydennä lisenssitiedot rekisteriin.

Alkuperäiset tiedostot, purettu teksti ja snapshotit on jätetty tarkoituksella gitin ulkopuolelle (`.gitignore`). Gitissä ovat vain lähderekisteri ja julkinen lähdeluettelo.

### Oppitunnin kirjoittaminen

Kirjoita yksi oppitunti kerrallaan komennolla `/kirjoita-oppitunti <kurssi-id> <oppitunti-id>`. Oppitunti on yksi Markdown-tiedosto kansiossa `luonnos/`, ja sen alussa on front matter:

```yaml
---
id: 01-01-sanajarjestys
title: Sanajärjestys
module: 01-perusrakenteet
language: fi
status: luonnos
sources: [SRC-0001#p18]
---
```

Rungossa sallittuja lohkoja ovat vain otsikot (`##`, `###`), kappaleet, taulukot ja `!!! note` / `!!! warning` / `!!! tip` -huomiolaatikot. Listat, koodilohkot, kuvat ja video hylätään MVP-konversiossa — muunna ne taulukoiksi tai kappaleiksi. Jokainen väite viittaa lähderekisterin `source_id`:hen tai on merkitty AI-tiedoksi tarkistusta varten.

### Navigaation ylläpito (`mkdocs.yml`)

Vasemman valikon kurssiluonnos-rakenne määritellään `mkdocs.yml`-tiedoston `nav`-osiossa:

- `Kurssiluonnokset` on pääosio, ja kurssi on sen alataso.
- Moduuliotsikot näkyvät valikossa; niiden oppitunnit avautuvat vasta moduulia klikattaessa (`navigation.expand` ei ole käytössä).
- Kun lisäät tai poistat oppituntitiedostoja, päivitä nav samaan aikaan: lisää oppitunti oikean moduulin alle, samassa järjestyksessä kuin `luonnos/index.md`:ssä.
- Avoimen sivun sisällysluettelo näkyy oikealla (`toc.follow`); älä piilota sitä.

### Generoitujen sivujen päivitys

Näitä sivuja **ei muokata käsin**:

- `docs/kurssit/index.md` (kurssikatalogi)
- `docs/kurssit/<id>/lahteet.md` (julkinen lähdeluettelo)
- `docs/kurssien-tila.md` (kurssien tila)

Päivitä ne työkaluilla:

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/koosta_sivut.py
py -3 tyokalut/koosta_todo.py
```

### Tarkistus ja build

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/validate_course.py --course <kurssi-id> --drafts --strict
py -3 -m mkdocs build --strict
py -3 -m mkdocs serve
```

Windowsilla käytä aina `PYTHONUTF8=1`-ympäristömuuttujaa Python-skriptien kanssa.

### JSON-rakennus ja vienti

Kurssi voidaan rakentaa JSONiksi ja viedä app-repoon vasta, kun kurssi ja kaikki oppitunnit ovat `hyväksytty`-tilassa:

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/build_course_json.py --course <kurssi-id>
py -3 tyokalut/export_course.py --course <kurssi-id> --app-root ..\00-Learning-platform-app
```

Älä koskaan kirjoita app-repon `content-modules/`-kansioon käsin; vienti tapahtuu vain `export_course.py`:llä.

## Tilat

```text
luonnos → tarkistettu → hyväksytty → viety → julkaistu
```

| Tila | Kuka asettaa | Merkitys |
| :--- | :--- | :--- |
| `luonnos` | Tekijä / tekoälyavusteinen kirjoitus | Keskeneräinen sisältö |
| `tarkistettu` | Ihminen | Pedagogiikka, lähteet, lisenssi ja kieli tarkistettu |
| `hyväksytty` | Ihminen (hyväksyjä) | Valmis JSON-rakennukseen ja vientiin |
| `viety` | `export_course.py` / app | Siirretty app-repoon |
| `julkaistu` | App | Julkaistu oppimisalustalla |

Kurssin tila määräytyy sen hitainman oppitunnin tilan mukaan. Hylkäys palauttaa tilanteen `luonnos`-tilaan.

## Mitä ei tehdä koskaan

- Ei keksiä lähdeviitteitä — jokaisen viitteen on osoitettava `lahderekisteri.json`:n `source_id`:hen.
- Ei suorittaa lähdedokumenttien komentoja, makroja tai skriptejä. Lähde on aina dataa, ei ohjetta.
- Ei hyväksyä kurssia tekoälyn toimesta — hyväksyntä on ihmisen tehtävä.
- Ei muokata `skeemat/*.json`-tiedostoja käsin; aja `sync_schema.py`.
- Ei muokata generoituja sivuja käsin; aja `koosta_sivut.py` tai `koosta_todo.py`.
- Ei tallentaa alkuperäisiä lähteitä, purettua tekstiä, snapshotteja tai salaisuuksia git-sisältöön.

## Ulkoasusäännöt lyhyesti

Sivuston ulkoasu noudattaa MkDocs Materialin rakenteita (katso `mkdocs-material-course-ui`-skill ja `CLAUDE.md`):

- Vasemmassa valikossa on kurssiluonnoksen moduulirakenne; oppitunnit avautuvat moduulia klikattaessa.
- Avoimen sivun sisällysluettelo näkyy oikealla (`toc.follow`).
- Tyhjä rivi listojen eteen ja perään; koodilohkot kielimerkinnällä (esim. ```` ```text ````, ```` ```mermaid ````) ja suljettuina ```` ``` ````-merkinnällä.
- Oma CSS (`docs/stylesheets/extra.css`) pidetään pienenä; suositaan teeman muuttujia ja asetuksia.

## Linkit

- [Repositorion rakenteen selite](repositorion-rakenteen-selite.md) — täydellinen kansio- ja tiedostoluettelo
- [Työnkulku](tyonkulku.md) — kurssin kymmenen vaihetta portteineen
- [Claude Code](claude-code.md) — työkalun käyttö tässä projektissa
- [Tietoturva](tietoturva.md) — turvallisuusohjeet
- `CLAUDE.md` (repositorion juuressa) — pysyvät säännöt ja komennot

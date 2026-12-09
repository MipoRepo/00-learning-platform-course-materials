---
title: Repositorion rakenteen selite
---

# Repositorion rakenteen selite

Tämä sivu kuvaa `00-learning-platform-course-materials` -repositorion (kurssituotannon hubi) tiedostorakennetta, kansion tarkoituksia ja toiminnallisuuksia.

## Yleiskatsaus

Repo on **kurssien suunnittelu- ja tuotantovaiheen** (hubi) repositorio. Se ei ole runtime-ympäristö, eikä siinä ole käyttäjädataa, tilejä, maksuja tai analytiikkaa. Valmiit kurssit viedään erilliseen app-repoon (`learning-platform-app`).

## Juurikansion rakenne

```
00-learning-platform-course-materials/
├── .claude/              # Claude Code -asetukset ja -komennot
├── .github/              # GitHub Actions -työnkulut ja CODEOWNERS
├── docs/                 # Julkinen MkDocs-sivusto
├── mallipohjat/          # Kurssi- ja oppituntimallipohjat
├── promptit/             # AI-työnkulun promptit (versioitu)
├── skeemat/              # App-repon skeemasta generoidut JSON-skeemat
├── tuotanto/             # Tuotantometadata, lähteet, ajot, JSON ja vienti
├── tyokalut/             # Tuotantotyökalut (Python-skriptit)
├── CLAUDE.md             # Projektin pysyvät ohjeet (muisti)
├── mkdocs.yml            # MkDocs-konfiguraatio
├── requirements.txt      # Python-riippuvuudet
├── todo.md               # Pää-TODO
└── README.md             # Repositorion yleiskatsaus
```

---

## Kansioiden tarkemmat kuvaukset

### `.claude/`
Sisältää Claude Code -työkalun asetukset, komennot (slash commands) ja projektikohtaiset säännöt.

| Tiedosto/kansio | Tarkoitus |
|---|---|
| `settings.json` | Työkalun oikeudet ja hookit |
| `commands/` | Slash-komennot (`/uusi-kurssi`, `/tuo-lahteet`, `/kirjoita-oppitunti`, `/tarkista-kurssi`, `/rakenna-json`, `/vie-appiin`, `/tila`) |

### `.github/`
GitHub Actions -työnkulut ja projektin hallintatiedostot.

| Tiedosto/kansio | Tarkoitus |
|---|---|
| `workflows/validate.yml` | Markdown-lintaus, linkkien tarkistus, skeemavalidointi |
| `workflows/pages.yml` | MkDocs-sivuston build ja deploy GitHub Pagesille |
| `CODEOWNERS` | Hyväksyntävastuut (suojaa `tuotanto.json` ja `hyvaksynta.md`) |

### `docs/`
Julkinen MkDocs-dokumentaatio, joka renderöityy GitHub Pages -sivustoksi.

| Polku | Sisältö |
|---|---|
| `index.md` | Etusivu |
| `kurssit/index.md` | Kurssikatalogi (generoitu `koosta_sivut.py`:llä) |
| `kurssit/<kurssi-id>/index.md` | Kurssin etusivu (luonnos) |
| `kurssit/<kurssi-id>/suunnitelma.md` | Kurssin suunnitelma |
| `kurssit/<kurssi-id>/luonnos/` | Oppituntien Markdown-luonnokset |
| `kurssit/<kurssi-id>/lahteet.md` | Julkinen lähdeluettelo (generoitu) |
| `kurssit/luonnokset.md` | Kurssiluonnokset-valikko (staattinen sivu) |
| `kurssien-tila.md` | Dashboard (generoitu) |
| `ohjeet/` | Ohjeet-kansio (tämä sivu) |
| `ohjeet/tyonkulku.md` | Työnkulkuohjeet |
| `ohjeet/claude-code.md` | Claude Code -ohjeet |
| `ohjeet/tietoturva.md` | Tietoturvaohjeet |
| `ohjeet/repositorion-rakenteen-selite.md` | Tämä sivu |

> **Huomio:** `docs/kurssit/index.md`, `docs/kurssit/<id>/lahteet.md` ja `docs/kurssien-tila.md` ovat **generoituja sivuja**. Niitä ei muokata käsin — ne päivittyvät ajamalla `tyokalut/koosta_sivut.py`.

### `mallipohjat/`
Mallipohjat uusien kurssien ja oppituntien luomiseen.

| Polku | Tarkoitus |
|---|---|
| `kurssi/README.md` | Kurssimallin rakenne ja kansioiden luonti |
| `oppitunti/README.md` | Oppituntimalli: front matter, sallitut lohkot (heading, paragraph, table, callout), kirjoitusohjeet |

### `promptit/`
AI-työnkulun promptit. **Versioituja** — muutosten jälkeen on nostettava versio ja päivitettävä `tyokalut/test_promptit.py`.

| Tiedosto | Tarkoitus |
|---|---|
| `00-jarjestelma.md` | Järjestelmäprompti: yleiset säännöt, lähdevaatimukset |
| `01-lahteet.md` | Lähteiden keruu ja poiminta |
| `02-kurssirunko.md` | Kurssirungon laadi (moduulit, oppitunnit, tunnisteet) |
| `03-oppitunti.md` | Yksittäisen oppitunnin kirjoitus (rakenne, pituus, lohkot) |
| `04-kaannos.md` | Käännös fi→en (säilyttää id, module, sources) |
| `05-validointi.md` | Validointisääntöt (rakenteen, lähteiden, kieliversioiden vastaavuus) |
| `06-korjaus.md` | Korjausohjeet (minimikorjaus, ei uusia otsikoita/taulukoita) |

### `skeemat/`
App-repon skeemasta (`F:\00-Learning-platform-app\backend\schemas.py`) generoidut JSON-skeemat. **Ei muokata käsin** — aja `tyokalut/sync_schema.py`.

| Tiedosto | Sisältö |
|---|---|
| `course-manifest.json` | CourseManifest-skeema (kurssin metatiedot) |
| `module-info.json` | ModuleInfo-skeema (moduulin tiedot) |
| `lesson-reference.json` | LessonReference-skeema (oppitunnin viite) |
| `lesson-detail.json` | LessonDetail-skeema (kielikohtainen oppitunti) |
| `content-block.json` | ContentBlock-skeema (sisältölohko: heading, paragraph, table, callout) |
| `VERSION` | Skeemaversio (esim. `0.1.0`) |

### `tuotanto/`
Tuotantometadata, lähteet, suoritusajot, generoitu JSON ja vientiraportit. **Yksityinen kansio**, ei julkisella sivustolla.

```
tuotanto/
└── kurssit/
    └── <kurssi-id>/
        ├── tuotanto.json          # Kurssin metadata (status, moduulit, kielet, polut)
        ├── lahteet/
        │   ├── lahderekisteri.json  # Lähderekisteri (source_id, SHA-256, lisenssi, status)
        │   ├── alkuperaiset/        # Alkuperäiset lähdetiedostot (PDF, jne.) — gitignore
        │   ├── kasitellyt/          # Purettu teksti ja poimintaraportti
        │   └── urlit.txt            # Verkkolähteiden URL-lista
        ├── ajot/                  # Suoritusajon lokit ja välitulokset
        ├── sisalto/               # Generoitu app-JSON (fi/, en/, course.json)
        ├── validointi/            # Validointiraportit
        └── vienti/                # Vientiraportit (export.json)
```

#### `tuotanto.json` -keskeiset kentät
| Kenttä | Kuvaus |
|---|---|
| `course_id` | Kurssin tunnus (esim. `fast-english-b1-c2`) |
| `status` | `luonnos` / `tarkistettu` / `hyväksytty` / `viety` / `julkaistu` |
| `level` | CEFR-tasoilmaus (esim. `B1-C2`) |
| `modules` | Moduulilista: `module_id`, `order`, `titles` |
| `paths` | Polut eri kansioihin |
| `app.repo` | App-repon GitHub-repo (`MipoRepo/learning-platform-app`) |
| `app.content_path` | App-repon sisältöpolku (`content-modules/<course_id>`) |

#### `lahderekisteri.json` -keskeiset kentät
Jokainen lähde on objekti, jossa:
| Kenttä | Kuvaus |
|---|---|
| `source_id` | Yksilöllinen tunnus (esim. `SRC-0001`) |
| `type`, `format` | Lähteen tyyppi ja muoto |
| `title` | Lähteen nimi |
| `license` | Lisenssi (pakollinen julkaisuun) |
| `review_status` | `tarkistamatta` / `ihminen_tarkistanut` |
| `public_citation` | `true` / `false` (näytetäänkö julkisella lähdeluettelolla) |

### `tyokalut/`
Python-skriptit tuotantotyönkulkuun. Kaikki suoritettava `PYTHONUTF8=1 py -3`-prefiksillä Windowsilla.

| Skripti | Tarkoitus |
|---|---|
| `scaffold_course.py` | Luo uuden kurssin rungon (kansiot, `tuotanto.json`, `suunnitelma.md`, `todo.md`) |
| `extract_sources.py` | Puree lähteet tekstiksi, laskee SHA-256 |
| `koosta_sivut.py` | Generoi `docs/kurssit/index.md` ja `docs/kurssit/<id>/lahteet.md` |
| `koosta_todo.py` | Päivittää `docs/kurssien-tila.md` ja kurssikohtaiset TODO:t |
| `sync_schema.py` | Generoi `skeemat/*.json` app-repon `schemas.py`:stä |
| `build_course_json.py` | Rakentaa `sisalto/course.json` ja kielikohtaiset oppituntitiedostot hyväksytyistä luonnoista |
| `validate_course.py` | Validoi luonnokset tai app-JJSON skeemoja vastaan |
| `export_course.py` | Vie `sisalto/`-kansion app-repoon (`content-modules/<id>/`), luo branchin ja PR:n |
| `test_promptit.py` | Testaa promptit (`promptit/0*.md`) vastaavuutta malleihin |

#### Komentorivikäyttö (esimerkit)
```powershell
# Luo uusi kurssi
PYTHONUTF8=1 py -3 tyokalut/scaffold_course.py --id uusi-kurssi --title "Uusi kurssi" --level B1-C1

# Generoi kurssikatalogi
PYTHONUTF8=1 py -3 tyokalut/koosta_sivut.py

# Validoi luonnokset
PYTHONUTF8=1 py -3 tyokalut/validate_course.py --course fast-english-b1-c2 --drafts

# Vie kurssi app-repoon (vaatii status: hyväksytty)
PYTHONUTF8=1 py -3 tyokalut/export_course.py --course fast-english-b1-c2 --app-root ..\00-Learning-platform-app --branch vie/fast-english-b1-c2
```

### CLAUDE.md
Projektin **pysyvät ohjeet** (muisti). Luetaan ennen jokaista repoon tehtävää muokkausta. Sisältää:

- Rajauksen (mitä repo on ja ei ole)
- Kansiorakenteen
- Säännöt (esim. "Älä muokkaa generoituja sivuja käsin", "Älä keksi lähdeviitteitä")
- Komennot-taulukon
- Työnkulun vaiheet
- Tilojen määritelmät
- Windows-ohjeet (`PYTHONUTF8=1`, `py -3`, `pathlib`)

### mkdocs.yml
MkDocs-konfiguraatio: teema (Material), navigointi (`nav`), kieli (`fi`), laajennukset (admonition, tables, tabs, tasklist), `not_in_nav` (piilottaa `kurssit/**` sivupalkista), `extra_css`.

### requirements.txt
Python-riippuvuudet: `pyyaml`, `jsonschema`, `markdown`, `mkdocs`, `mkdocs-material`, `pymdown-extensions` jne.

### todo.md
**Pää-TODO**: projektin yleiset tehtävät (HUB-001 → HUB-076). Vaiheittainen: 0 = perustus, 1 = MVP runko, 2 = lähdeputki, 3 = sisältö/hyväksyntä, 4 = JSON/vienti, 5 = CI/julkaisu, 6 = v1.1 backlog.

---

## Tiedostovirrat (työnkulku)

```mermaid
graph LR
    A[Lähteet<br/>PDF, URLit] --> B[extract_sources.py<br/>Puretaan teksti<br/>SHA-256]
    B --> C[lahderekisteri.json<br/>source_id, lisenssi, status]
    C --> D[suunnitelma.md<br/>Moduulit, oppitunnit]
    D --> E[Luonnokset<br/>Markdown + front matter]
    E --> F[validate_course.py<br/>Front matter, rakenne, lähteet]
    F --> G[build_course_json.py<br/>sisalto/course.json + fi/en/]
    G --> H[validate_course.py<br/>App-skeema]
    H --> I[export_course.py<br/>→ app-repo content-modules/]
    I --> J[App-repo CI/deploy]
```

---

## Sallitut sisältölohkot (MVP)

Vain nämä lohkot sallitaan luonnoksissa — muut hylätään konversiossa:

| Markdown | JSON-lohko | Huomio |
|---|---|---|
| `## Otsikko` (H2), `### Otsikko` (H3) | `heading` | `level: 2` tai `3` |
| Kappale | `paragraph` | |
| Taulukko (`| a | b |`) | `table` | `headers`, `rows` |
| `!!! note/warning/tip` | `callout` | `variant`, `title` |
| Lista, koodi, kuva, video | **Hylätään** | MVP:ssä ei tuettu |

---

## Tilakone (kurssin tila)

```text
luonnos → tarkistettu → hyväksytty → viety → julkaistu
```

| Tila | Merkitys | Omistaja |
|---|---|---|
| `luonnos` | Keskeneräinen sisältö | Tekijä |
| `tarkistettu` | Pedagogiikka, lähteet, lisenssi, kieli tarkistettu | Tarkistaja |
| `hyväksytty` | Valmis konversioon ja vientiin | Hyväksyjä (ihminen) |
| `viety` | Vienti tehty app-repoon | `export_course.py` |
| `julkaistu` | App deployattu ja savutesti tehty | App-repon deploy |

**Hubi** omistaa tilat `luonnos`, `tarkistettu`, `hyväksytty`. **App** omistaa `viety`, `julkaistu`. Hylkäys palauttaa `luonnos`-tilaan.

---

## App-repoon vienti

1. **Ei missään tapauksessa** kirjoiteta app-repon `content-modules/`-kansioihin käsin.
2. Ainoa sallittu tapa: `tyokalut/export_course.py` (synkronoi `sisalto/` ↔ `content-modules/<course_id>/`).
3. Vienti vaatii:
   - `tuotanto.json`: `status: "hyväksytty"`, `approved_by`, `approved_commit`
   - Kaikki oppitunnit `status: "hyväksytty"`
   - `build_course_json.py` on ajettu (luonut `sisalto/`)
4. `export_course.py` luo branchin, commitin ja PR:n app-repoon, sekä `vienti/export.json`-raportin.

---

## Windows-ohjeet

- Aina `PYTHONUTF8=1 py -3` Python-skriptien suorittamiseen
- Käytä `pathlib.Path` tiedostopolkuissa (ei kiinteitä polkuja)
- Älä luota tiedostojärjestelmän kirjainkoon (CI on case-sensitive)

---

## Linkit

- [Työnkulkuohjeet](tyonkulku.md)
- [Claude Code -ohjeet](claude-code.md)
- [Tietoturvaohjeet](tietoturva.md)
- [Pää-TODO](../todo.md)
- CLAUDE.md (projektin juuressa)
- [App-repo](https://github.com/MipoRepo/learning-platform-app)
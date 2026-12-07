# Työkalut

Tämä kansio sisältää kurssituotannon kahdeksan kanonista työkalua. Työkalut ovat Python-skriptejä, jotka toimivat Windowsilla ja CI:ssä.

## Työkalut

| Työkalu | Tehtävä | Tehtävä-ID | Tila |
| :--- | :--- | :--- | :--- |
| `scaffold_course.py` | Luo kurssin rungon idempotentisti | HUB-030 | valmis |
| `extract_sources.py` | Purkaa PDF/TXT/MD/DOCX/web-lähteet ja täyttää rekisterin | HUB-031 | valmis |
| `build_course_json.py` | Muodostaa app-JSONin hyväksytyistä sivuista | HUB-051 | valmis |
| `validate_course.py` | Validoi luonnokset ja JSONin rakenteen | HUB-048 | valmis |
| `export_course.py` | Vie hyväksytyn kurssin app-repoon | HUB-053 | valmis |
| `sync_schema.py` | Generoi JSON Schemat app-repon skeemasta | HUB-050 | valmis |
| `koosta_todo.py` | Generoi dashboardin ja TODO-yhteenvedon | HUB-045 | valmis |
| `koosta_sivut.py` | Generoi katalogin ja julkiset lähdeluettelot | HUB-035 | valmis |

## Yhteiset periaatteet

- Käytä `pathlib`-kirjastoa, ei merkkijonopolkuja.
- Kirjoita UTF-8 ja käytä `PYTHONUTF8=1`-ympäristömuuttujaa.
- Älä kirjoita tiedostoa, jos sisältö ei muutu.
- Älä ohita validointia `--force`-lipulla ilman erillistä syytä.
- Tulosta selkeä virhe ja palauta ei-nolla-vientikoodi.
- Älä lue salaisuuksia.

## Ajo

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/validate_course.py --course fast-english-b1-c2 --drafts
py -3 tyokalut/validate_course.py --course fast-english-b1-c2 --drafts --approval-history
py -3 tyokalut/build_course_json.py --course fast-english-b1-c2
py -3 tyokalut/build_course_json.py --course fast-english-b1-c2 --check
py -3 tyokalut/export_course.py --course fast-english-b1-c2 --app-root ..\00-Learning-platform-app
py -3 tyokalut/export_course.py --course fast-english-b1-c2 --app-root ..\00-Learning-platform-app --check
py -3 tyokalut/sync_schema.py --app-root ..\00-Learning-platform-app
py -3 tyokalut/sync_schema.py --check
```

## JSON-rakentamisen metadata

`build_course_json.py` vaatii, että `tuotanto.json` sisältää:

- `status: hyväksytty`, `approved_by` ja `approved_commit`
- `titles` ja `descriptions` jokaiselle kurssin kielelle
- `modules`-listan, jossa jokaisella moduulilla on `module_id`, `order` ja `titles` jokaiselle kielelle

Lisäksi jokaisen luonnoksen front matterissa pitää olla `status: hyväksytty`, `sources` ja tuettu rakenne. Valinnainen `estimated_minutes` asettaa oppitunnin keston; ilman sitä käytetään 30 minuuttia. Kurssin `estimated_hours` lasketaan oppituntien yhteenlasketuista minuuteista.

Työkalu kirjoittaa `sisalto/course.json`-manifestin, kielikohtaiset oppituntitiedostot ja `validointi/build.json`-koosteen. Se ei kirjoita mitään, jos kurssi, sivu tai rakenne ei ole hyväksytty. Sallitut lohkot ovat `heading`, `paragraph`, `table` ja `callout`; calloutin variantit ovat `note`, `warning` ja `tip`.

## Hyväksynnän valvonta

Kun kurssi väittää olevansa `hyväksytty`, `validate_course.py` tarkistaa, että `approved_by` ja `approved_commit` on täytetty, että commit on 7–40 merkin pieni hex-tiiviste ja että `hyvaksynta.md` mainitsee saman hyväksyjän ja commitin. Hyväksyjä ei saa näyttää automaatiolta.

`--approval-history` tarkistaa lisäksi git-historiasta, että commit on olemassa, on nykyisen HEADin esivanhempi ja muuttaa `hyvaksynta.md`- tai `tuotanto.json`-tiedostoa. Commit hylätään, jos tekijän tai commitoijan nimi tai sähköposti viittaa automaatioon tai jos commitissa on tekoälyn `Co-authored-by`-rivi. Tarkistus vaatii koko git-historian (`fetch-depth: 0`).

`.github/CODEOWNERS` vaatii repositorion omistajan review'n hyväksyntätiedostoille. Näin hyväksyntää ei voi ohittaa tavallisella pull requestilla.

## Viennin raportti

`export_course.py` vaatii hyväksytyn kurssin ja validin `sisalto/`-kansion. Se peilaa JSONit app-repon `content-modules/<kurssi>/`-kansioon, poistaa kohdekansiosta vanhentuneet `.json`-tiedostot ja kirjoittaa `vienti/export.json`-raportin. Muut kuin `.json`-tiedostot jätetään koskematta.

Raportti sisältää kentät `course_id`, `version`, `schema_version`, `source_commit`, `exported_at`, `approved_by`, `app_repo_commit`, `app_content_path`, `languages`, `module_count`, `lesson_count` ja `files`. Polut ovat repo-suhteisia, eikä raporttiin kirjoiteta absoluuttisia polkuja.

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/export_course.py --course <kurssi> --app-root ..\00-Learning-platform-app --dry-run
py -3 tyokalut/export_course.py --course <kurssi> --app-root ..\00-Learning-platform-app --branch vie/<kurssi>
py -3 tyokalut/export_course.py --course <kurssi> --app-root ..\00-Learning-platform-app --check
```

`--branch` luo app-repoon vientibranchin ja committoi muutokset. `--push` pushaa branchin ja `--pr` avaa pull requestin `gh`-työkalulla; ilman `gh`-kirjautumista työkalu tulostaa valmiin komennon. `--check` epäonnistuu, jos app-repo tai vientiraportti on vanhentunut.

## Testit

Jokaisella työkalulla on testit `tyokalut/tests/`-kansiossa. Testit eivät käytä verkkoa CI:ssä; web-nouto testataan fixtureilla.

```powershell
$env:PYTHONUTF8 = "1"
py -3 -m unittest discover -s tyokalut/tests -v
```

`scaffold_course.py`-työkalun testit kattavat rungon luonnin, idempotenssin, `--force`-ylikirjoituksen, virheellisen tunnuksen, tehtäväetuliitteen ja `--dry-run`-tilan.

`extract_sources.py`-työkalun testit kattavat TXT-, MD-, PDF-, DOCX- ja HTML-lähteet, tukemattoman formaatin, puuttuvan tiedoston, idempotenssin, `--force`-tilan, `--dry-run`-tilan sekä ihmisen lisäämien metatietojen säilymisen ja vanhan version arkistoinnin. PDF-fixture rakennetaan testissä, joten testit eivät käytä verkkoa.

Verkkonoudon testit käynnistävät paikallisen fixture-palvelimen localhost-osoitteeseen ja kattavat robots.txt-tarkistuksen (sallittu, estetty, puuttuva ja palvelinvirhe), HTTP-virheet, uudelleenohjauksen, sisältötyypit, snapshotin, idempotenssin, `--force`-tilan sekä yksityisverkon ja virheellisen skeeman eston. Ulkoista verkkoa ei käytetä.

`koosta_sivut.py`-työkalun testit kattavat katalogin ja julkisen lähdeluettelon, `public_citation`-suodatuksen, tyhjän rekisterin, idempotenssin, `--check`-tilan, usean kurssin järjestyksen, Markdown-escauksen sekä virheellisen metadatan ja puuttuvan rekisterin. Testit eivät näytä tiedostopolkuja, tiivisteitä tai snapshotteja julkisella sivulla.

`koosta_todo.py`-työkalun testit kattavat yhteenvedon luvut, vaihetaulukon, seuraavan tehtävän, kurssien tilan, estot, tarkistusjonon, idempotenssin, `--check`-tilan, usean kurssin järjestyksen, Markdown-escauksen sekä virheellisen tilan, duplicate-tunnuksen, puuttuvan riippuvuuden ja puuttuvan kurssin TODO:n.

`test_promptit.py` tarkistaa promptien rakennesopimuksen: seitsemän promptia, front matterin version ja päiväyksen, pakolliset osiot, turvarajat, kielletyt polut ja salaisuudet, promptikohtaiset vaatimukset sekä README:n ja tiedostojen synkronin. Testi ei kutsu tekoälyä; toiminnallinen testi ajetaan oikealla lähteellä ja kirjataan `ajot/`-lokkiin.

`validate_course.py`-työkalun testit kattavat kelvolliset luonnokset ja JSONin, puuttuvan ja puutteellisen front matterin, tunnisteiden yksilöllisyyden, tuntemattoman moduulin ja lähteen, kielletyt lohkot, taulukon ja calloutin rakennevirheet, kieliversioiden vastaavuuden, polkujen kielisäännöt, tietoturvakuviot, `--strict`- ja `--require-approved`-tilat, hyväksyntäsivun ja commit-tiivisteen, automaattisen hyväksyjän hylkäämisen, git-historiasta tarkistetun ihmisen commitin sekä JSON-manifestin, oppituntitiedostojen ja valinnaisen JSON Scheman validoinnin.

`sync_schema.py`-työkalun testit kattavat viiden skeeman generoinnin, sisäkkäiset `$defs`-viittaukset, determinismin, `--check`- ja `--dry-run`-tilat, puuttuvan app-repon ja mallin, rikkinäisen skeemamoduulin, versionmuodon sekä generoitujen skeemojen käytettävyyden `jsonschema`-validoinnissa.

`build_course_json.py`-työkalun testit kattavat hyväksytyn kurssin manifestin ja oppitunnit, lohkomuunnoksen, johdetut kentät, oletuskeston, determinismin, hyväksymättömän kurssin ja sivun, puuttuvan käännöksen, rakenne-eron, metadatapuutteet, skeemaversion, tuntemattoman moduulin ja lähteen, kielletyt lohkot sekä `--check`- ja `--dry-run`-tilat. Golden-testi vertaa tunnetun fixture-kurssin tulosteen committed odotusarvoon ja validoi sen oikeita skeemoja vasten.

`export_course.py`-työkalun testit kattavat tiedostojen peilauksen tavu tarkkuudella, vientiraportin kentät, determinismin, toistuvan viennin, vanhentuneiden JSONien poiston, `--check`- ja `--dry-run`-tilat, hyväksymättömän kurssin, puuttuvan ja virheellisen lähde-JSONin, turvattoman kohdepolun, puuttuvan app-repon, branchin ja commitin sekä `--push`/`--pr`-parametrien validoinnin. Testit eivät käytä verkkoa eivätkä oikeaa `gh`-työkalua.

`test_roundtrip.py` ottaa app-repon nykyisen `fast-english-b1-c2`-JSONin, muuntaa sen hubin Markdowniksi, rakentaa JSONin uudelleen ja vertaa tulosta semanttisesti kieli kerrallaan. Vertailu jättää pois johdetut kentät (`estimated_hours`, `files`-polut ja lohkojen `id`-tunnukset). Testi ohitetaan, jos app-repoa ei ole saatavilla; CI checkouttaa app-repon ja asettaa `LEARNING_PLATFORM_APP_ROOT`-muuttujan.

## Riippuvuudet

- `pypdf` PDF-tekstin poistoon (lisätty)
- `python-docx` DOCX-tiedostoihin (lisätty)
- `PyYAML` front matterin lukemiseen (lisätty)
- Verkkonouto käyttää Pythonin `urllib`-kirjastoa, joten erillistä HTTP-kirjastoa ei tarvita
- `jsonschema` JSON Schema -validointiin (lisätty)

Kaikki riippuvuudet on lisätty `requirements.txt`-tiedostoon. `jsonschema`-validointi ajetaan vain, jos `skeemat/*.schema.json`-tiedostot ovat olemassa; muuten työkalu tekee rakenteellisen tarkistuksen.

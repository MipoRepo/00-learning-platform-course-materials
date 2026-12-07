# Työnkulku

Kurssi etenee kymmenen vaiheen läpi. Jokainen vaihe tuottaa näkyvän tuloksen ja jokaisella vaiheella on portti, joka pitää läpäistä ennen seuraavaa.

```text
0 idea → 1 lähteet → 2 suunnittelu → 3 luonnos → 4 tarkistus
→ 5 hyväksyntä → 6 käännös → 7 validointi → 8 vienti → 9 julkaisu
```

## Vaiheet

| Vaihe | Tekee | Tulos | Portti |
| :--- | :--- | :--- | :--- |
| 0 Idea | Määritä kurssi ja tunnus | Kurssin runko | Tunnus ja tavoite kirjattu |
| 1 Lähteet | Kokoa ja pura lähteet | Lähderekisteri ja poimintaraportti | Jokaisella lähteellä `source_id` ja SHA-256 |
| 2 Suunnittelu | Laadi tavoitteet ja rakenne | `suunnitelma.md` | Moduulit ja oppitunnit päätetty |
| 3 Luonnos | Kirjoita Markdown | `luonnos/*.md` | Jokainen sivu on `luonnos`-tilassa |
| 4 Tarkistus | Tarkista pedagogiikka, kieli ja lisenssi | `tarkistettu`-tila | Ihminen on tarkistanut |
| 5 Hyväksyntä | Hyväksy kurssi | `hyväksytty`-tila | Nimi, päiväys ja commit kirjattu |
| 6 Käännös | Käännä fi ↔ en | Kieliversiot | Sama rakenne ja lohkojärjestys |
| 7 Validointi | Rakenna ja validoi JSON | `sisalto/` ja validointiraportti | Skeema ja sisältösäännöt vihreä |
| 8 Vienti | Vie app-repoon | PR ja `export.json` | App-repon CI vihreä |
| 9 Julkaisu | Deploy ja savutesti | Julkinen kurssi | Kurssi näkyy appissa |

Kun kurssi on luotu tai sen metadata muuttuu, aja `koosta_sivut.py`. Se päivittää kurssikatalogin ja julkiset lähdeluettelot. Kun TODO muuttuu, aja `koosta_todo.py`. Se päivittää dashboardin. Älä muokkaa generoituja sivuja käsin.

## Vaihe 1 – Lähteet

1. Kopioi alkuperäiset tiedostot kansioon `tuotanto/kurssit/<id>/lahteet/alkuperaiset/`.
2. Lisää verkkolähteet tiedostoon `tuotanto/kurssit/<id>/lahteet/urlit.txt`, yksi URL per rivi.
3. Aja `extract_sources.py`.
4. Tarkista poimintaraportti: sivut, tyhjät sivut, HTTP- ja robots-virheet sekä epävarmat kohdat.
5. Täydennä lisenssi ja `public_citation`.
6. Merkitse ihmisen tarkistus.

Alkuperäiset tiedostot eivät ole gitissä. Vain rekisteri ja julkinen `lahteet.md` ovat. Verkkolähteistä tallennetaan raaka snapshot ja SHA-256. Noudossa kunnioitetaan `robots.txt`-tiedostoa, rajoitetaan vastauksen kokoa ja estetään sisäverkkoon osoittavat URLit. Myös snapshotit ja purettu teksti pysyvät gitin ulkopuolella.

## Vaihe 3 – Luonnos

Kirjoita yksi oppitunti kerrallaan. Käytä front matteria ja merkitse lähteet. Älä käytä listoja, koodia, kuvia tai videoita, koska ne hylätään MVP:n konversiossa.

## Vaihe 4 – Tarkistus

Aja koneellinen validointi ennen ihmisen tarkistusta:

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/validate_course.py --course <kurssi-id> --drafts
```

Työkalu tarkistaa front matterin, tunnisteet, moduuliviittaukset, sallitut lohkot, taulukot, calloutit, lähdeviitteet, kieliversioiden rakenteen ja tietoturvakuviot. Varoitukset eivät kaada ajoa, mutta `--strict` käsittelee ne virheinä. `--require-approved` vaatii, että kurssi ja sivut ovat `hyväksytty`-tilassa.

Tarkista tämän jälkeen ihmisenä:

- pedagoginen eteneminen ja esitiedot
- väitteiden totuudenmukaisuus ja lähdeviitteet
- lisenssi ja lainausten pituus
- kielen oikeellisuus ja terminologia
- kieliversioiden vastaavuus

## Vaihe 5 – Hyväksyntä

Hyväksyjä on ihminen. Hyväksyntä kirjataan `hyvaksynta.md`-sivulle ja `tuotanto.json`-tiedostoon. Tekoäly ei voi hyväksyä.

1. Hyväksyjä asettaa `tuotanto.json`-tiedostoon `status: hyväksytty`, `approved_by`-nimensä ja `approved_commit`-tiivisteen.
2. Sama hyväksyjä, päiväys ja commit kirjataan `hyvaksynta.md`-sivulle.
3. `approved_commit` on 7–40 merkin pieni hex-tiiviste. Commit muuttaa hyväksyntäsivua tai `tuotanto.json`-tiedostoa.
4. Commit on ihmisen tekemä. Automaation nimi, sähköposti tai tekoälyn `Co-authored-by`-rivi estää hyväksynnän.
5. `CODEOWNERS` vaatii omistajan review'n hyväksyntätiedostoihin.
6. CI tarkistaa hyväksynnän git-historiasta:

   ```powershell
   $env:PYTHONUTF8 = "1"
   py -3 tyokalut/validate_course.py --course <kurssi-id> --drafts --approval-history
   ```

   CI checkouttaa repon koko historialla (`fetch-depth: 0`), jotta commit löytyy.
7. `main`-branch vaatii pull requestin, code owner -review'n ja neljä CI-tarkistusta. Force push ja branchin poisto on estetty.

## Vaiheet 7–9 – JSON ja vienti

1. `build_course_json.py` lukee vain `hyväksytty`-sivut ja vaatii, että `tuotanto.json` sisältää käännetyt `titles`- ja `descriptions`-kartat sekä `modules`-listan. Työkalu kirjoittaa `sisalto/course.json`-manifestin, kielikohtaiset oppitunnit ja `validointi/build.json`-koosteen.

   ```powershell
   $env:PYTHONUTF8 = "1"
   py -3 tyokalut/build_course_json.py --course <kurssi-id>
   py -3 tyokalut/build_course_json.py --course <kurssi-id> --check
   ```

2. `validate_course.py` tarkistaa JSON-manifestin, oppituntitiedostot, lohkot ja kieliversioiden rakenteen. Jos `skeemat/*.schema.json` on olemassa, työkalu validoi myös JSON Schemaa vasten.
3. `export_course.py` tarkistaa hyväksynnän ja JSONin, peilaa `sisalto/`-kansion app-repon `content-modules/<kurssi-id>/`-kansioon ja kirjoittaa `vienti/export.json`-raportin. Työkalu poistaa kohdekansiosta vanhentuneet `.json`-tiedostot. `--branch` luo vientibranchin ja commitin; `--push` ja `--pr` hoitavat pushauksen ja pull requestin, tai työkalu tulostaa valmiit komennot.

   ```powershell
   $env:PYTHONUTF8 = "1"
   py -3 tyokalut/export_course.py --course <kurssi-id> --app-root ..\00-Learning-platform-app
   py -3 tyokalut/export_course.py --course <kurssi-id> --app-root ..\00-Learning-platform-app --check
   ```

   Raportti sisältää muun muassa kentät `course_id`, `version`, `schema_version`, `source_commit`, `exported_at`, `approved_by` ja `app_repo_commit`. Polut ovat repo-suhteisia.

4. App-repon CI validoi kurssin uudelleen.
5. App merkitsee kurssin `julkaistu`-tilaan vasta onnistuneen deployn jälkeen.

## Pysäytyskohdat

| Tilanne | Toimenpide |
| :--- | :--- |
| Lähde puuttuu tai on epävarma | Merkitse `vaatii_tarkistuksen`, älä kirjoita väitettä |
| Lisenssi epäselvä | Pysäytä julkaisu, pyydä lupa |
| Skeema ja app-repo eroavat | Aja `sync_schema.py`, älä muokkaa skeemaa käsin |
| Validointi epäonnistuu | Korjaa lähde tai Markdown, älä ohita validointia |
| App-repon CI epäonnistuu | Korjaa hubissa ja vie uudelleen |

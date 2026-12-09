---
title: Fast English – hyväksyntä
---

# Hyväksynnän tila

Tämä sivu kirjaa kurssin hyväksynnän. Hyväksyntä on aina **ihmisen** tekemä. Tekoäly voi valmistella ja tarkistaa, mutta ei hyväksyä.

## Nykyinen tila

| Kenttä | Arvo |
| :--- | :--- |
| Kurssin tila | `hyväksytty` |
| Hyväksyjä | Mikko Pohjola |
| Hyväksytty | 9.12.2026 |
| Hyväksytty commit | `700bf02` |
| Seuraava portti | JSON-rakennus ja vienti |

## Tilat

```text
luonnos → tarkistettu → hyväksytty → viety → julkaistu
```

| Tila | Merkitys | Omistaja |
| :--- | :--- | :--- |
| `luonnos` | Keskeneräinen sisältö | Tekijä |
| `tarkistettu` | Pedagogiikka, lähteet, lisenssi ja kieli tarkistettu | Tarkistaja |
| `hyväksytty` | Valmis konversioon ja vientiin | Hyväksyjä (ihminen) |
| `viety` | Vienti tehty app-repoon | `export_course.py` |
| `julkaistu` | App deployattu ja savutesti tehty | App-repon deploy |

## Historia

| Päiväys | Tila | Tekijä | Huomio | Commit |
| :--- | :--- | :--- | :--- | :--- |
| 5.12.2026 | `luonnos` | Mikko | Kurssin runko luotu | – |
| 9.12.2026 | `tarkistettu` | Mikko Pohjola | Pedagoginen tarkistus, lähteet ja lisenssit tarkistettu | – |
| 9.12.2026 | `hyväksytty` | Mikko Pohjola | Kurssi hyväksytty, valmis JSON-rakennukseen ja vientiin | `700bf02` |

## Säännöt

- Vain `hyväksytty`-tila sallii JSON-konversion ja viennin.
- Hyväksynnästä kirjataan nimi, päiväys ja commit.
- Hylkäys palauttaa tilan `luonnos`-tilaan ja syy kirjataan.
- Erillistä `hylatty`-tilaa ei ole.
- Kurssin tila on hitain yksittäinen tila: jos yksi oppitunti on `luonnos`, koko kurssi ei ole `hyväksytty`.
- `hyvaksynta.md` ja `tuotanto.json` ovat `CODEOWNERS`-suojattuja.
- `validate_course.py` vaatii `approved_commit`-kentän ennen vientiä.

## Hyväksynnän kirjaaminen

Hyväksyntä on ihmisen tekemä commit. Tekoäly voi valmistella muutoksen, mutta ei hyväksyä sitä.

1. Tarkistaja merkitsee kurssin tilaan `tarkistettu` ja kirjaa tarkistuksen.
2. Hyväksyjä tarkistaa sisällön, pedagogiikan, lähteet, lisenssit ja kielen.
3. Hyväksyjä kirjaa samat tiedot kahteen paikkaan:
   - `tuotanto.json`: `status: hyväksytty`, `approved_by` ja `approved_commit`.
   - `hyvaksynta.md`: hyväksyjä, päiväys, tila ja sama commit.
4. `approved_commit` on 7–40 merkin pieni hex-tiiviste, esimerkiksi `a1b2c3d`.
5. Commit, johon `approved_commit` viittaa, muuttaa `hyvaksynta.md`- tai `tuotanto.json`-tiedostoa.
6. Commit on ihmisen tekemä: tekijän ja commitoijan nimi tai sähköposti ei saa viitata automaatioon, eikä commitissa saa olla tekoälyn `Co-authored-by`-riviä.

CI tarkistaa hyväksynnän git-historiasta:

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/validate_course.py --course fast-english-b1-c2 --drafts --approval-history
```

Tarkistus vaatii, että repo on checkoutattu koko historialla (`fetch-depth: 0`). Jos `approved_commit` puuttuu historiasta, ei ole nykyisen HEADin esivanhempi tai näyttää automaation tekemältä, validointi epäonnistuu.

## Hyväksynnän esto

`CODEOWNERS` vaatii repositorion omistajan hyväksynnän muutoksille, jotka koskevat `hyvaksynta.md`- tai `tuotanto.json`-tiedostoa. Näin hyväksyntää ei voi ohittaa tavallisella pull requestilla ilman omistajan review'ta.

`main`-branch on suojattu:

- pull request ja vähintään yksi hyväksyvä review
- code owner -review hyväksyntätiedostoille
- pakolliset CI-tarkistukset: `Docs, rakenne ja vuodot`, `Skeeman diff-check`, `Round-trip app-JSON` ja `Kurssien validointi`
- haarautuman pitää olla ajan tasalla ennen mergeä
- force push ja branchin poisto on estetty
- keskustelun ratkaiseminen vaaditaan ennen mergeä

Repositorion omistaja voi hätätilanteessa ohittaa suojauksen admin-oikeuksilla. Normaalisti hyväksyntä tehdään kuitenkin aina review'n ja CI:n kautta.

# Claude Code -komennot

Tämä kansio sisältää projektin käyttäjän käynnistämät komennot. Komennot on toteutettu (HUB-008) ja ne ohjaavat kanonisten työkalujen käyttöön. Työkaluskriptit valmistuvat vaiheessa 2.

| Komento | Tiedosto | Tila |
| :--- | :--- | :--- |
| `/uusi-kurssi <id>` | `uusi-kurssi.md` | käytössä |
| `/tuo-lahteet <id>` | `tuo-lahteet.md` | käytössä |
| `/kirjoita-oppitunti <id> <oppitunti>` | `kirjoita-oppitunti.md` | käytössä |
| `/tarkista-kurssi <id>` | `tarkista-kurssi.md` | käytössä |
| `/rakenna-json <id>` | `rakenna-json.md` | käytössä |
| `/vie-appiin <id>` | `vie-appiin.md` | käytössä |
| `/tila` | `tila.md` | käytössä |

## Toimintaperiaate

Jokainen komento:

1. tarkistaa lähtötiedot ja tilan
2. kutsuu kanonista työkalua, jos se on toteutettu
3. pysähtyy ja kertoo puuttuvan työkalun, jos sitä ei vielä ole
4. ei ohita hyväksyntää eikä kirjoita app-repoon käsin

## Säännöt

- Komento ei saa ohittaa hyväksyntää.
- Komento ei saa kirjoittaa app-repon `content-modules/`-kansioon ilman `export_course.py`-työkalua.
- Komento ei saa lukea salaisuuksia eikä lähettää lähteitä ulkopuolisille palveluille ilman erillistä päätöstä.
- Pitkä validointi ajetaan erillisenä komentona, ei hookissa.

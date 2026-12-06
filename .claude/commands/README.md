# Claude Code -komennot

Tämä kansio sisältää projektin käyttäjän käynnistämät komennot. Komennot ovat MVP:n runkoja ja ne toteutetaan vaiheessa 0–2 (HUB-008).

| Komento | Tiedosto | Tila |
| :--- | :--- | :--- |
| `/uusi-kurssi <id>` | `uusi-kurssi.md` | tulossa |
| `/tuo-lahteet <id>` | `tuo-lahteet.md` | tulossa |
| `/kirjoita-oppitunti <id> <oppitunti>` | `kirjoita-oppitunti.md` | tulossa |
| `/tarkista-kurssi <id>` | `tarkista-kurssi.md` | tulossa |
| `/rakenna-json <id>` | `rakenna-json.md` | tulossa |
| `/vie-appiin <id>` | `vie-appiin.md` | tulossa |
| `/tila` | `tila.md` | tulossa |

## Säännöt

- Komento ei saa ohittaa hyväksyntää.
- Komento ei saa kirjoittaa app-repon `content-modules/`-kansioon ilman `export_course.py`-työkalua.
- Komento ei saa lukea salaisuuksia eikä lähettää lähteitä ulkopuolisille palveluille ilman erillistä päätöstä.
- Pitkä validointi ajetaan erillisenä komentona, ei hookissa.

Kun komennot toteutetaan, jokainen tiedosto alkaa otsikolla ja kuvaa:

1. mitä komento tekee
2. mitä tiedostoja se lukee ja kirjoittaa
3. mitkä ovat turvarajat
4. miten epäonnistuminen käsitellään
